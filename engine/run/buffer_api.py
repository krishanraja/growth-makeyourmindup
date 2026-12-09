"""A tiny Buffer GraphQL client for the release lane (L0). Standard library only.

It reads posts and turns one signed draft into a post scheduled at an exact
time. It has no immediate-publish path and no removal path: the only mutation
it can send is editPost with mode customScheduled and an exact dueAt, on a
post that is still a draft, carrying the draft's whole payload forward (an
edit is revalidated as a whole post, lesson F01). The maker's one draft save
lives apart, in engine/run/buffer_drafts.py.

It never logs or raises with post text, URLs or the key: errors carry a
lower_snake code only.

Schema facts relied on, read with the read-only introspect_schema on
27 October 2026 (recheck after a provider change):
- POST a JSON body {query, variables, operationName} to the endpoint with
  `Authorization: Bearer <key>` (developers.buffer.com, getting started).
- Query.account { id organizations { id } }; Query.post(input: PostInput!)
  where PostInput is {id}; Query.posts(after, first, input: PostsInput!) with
  {organizationId, filter: {channelIds, status, dueAt: {start, end}}}.
- Mutation.editPost(input: EditPostInput!) returns PostActionPayload, the union
  PostActionSuccess {post} | NotFoundError | UnauthorizedError |
  UnexpectedError | RestProxyError | LimitReachedError | InvalidInputError.
  EditPostInput has no channelId: the post id pins its channel.
- Post: id status text dueAt channelId channelService schedulingType via
  assets metadata (a union per service) and channel: Channel! (id name
  service isDisconnected isLocked), read again on 27 October 2026 for the
  account pin. PostStatus: draft, needs_approval, scheduled, sending, sent,
  error.
- AssetInput is exactly one of image {url, metadata {altText, userTags}},
  video {url, metadata {title, thumbnailOffset}} or document.
"""
import hashlib
import http.client
import json
import re
import socket
import urllib.error
import urllib.request

ENDPOINT = 'https://api.buffer.com'  # developers.buffer.com getting-started; verify against live schema
TIMEOUT = 20
ASSET_TIMEOUT = 60
MAX_RESPONSE = 5000000
ASSET_CAP = 50 * 1024 * 1024
PAGE = 50
MAX_PAGES = 20
BUFFER_ID = re.compile(r'^[a-f0-9]{24}$')
LOOPBACK = re.compile(r'^http://127\.0\.0\.1:[0-9]{1,5}(/|$)')
# GraphQL error extension codes that mean the key was refused; verify against live schema.
AUTH_CODES = ('UNAUTHENTICATED', 'UNAUTHORIZED', 'FORBIDDEN')
CODE = re.compile(r'^[a-z][a-z0-9_]{0,63}$')
SCHEDULE_MODE = 'customScheduled'

# The selection every read and the mutation use: everything carried forward.
METADATA_FIELDS = '''__typename
      ... on InstagramPostMetadata { type shouldShareToFeed isAiGenerated firstComment link
        stickerFields { music other products text topics } geolocation { id text } }
      ... on FacebookPostMetadata { type firstComment title linkAttachment { url } }
      ... on LinkedInPostMetadata { type firstComment linkAttachment { url } }
      ... on TwitterPostMetadata { type isAiGenerated threadCount retweet { id } }
      ... on ThreadsPostMetadata { type topic locationId locationName threadCount linkAttachment { url } }
      ... on TiktokPostMetadata { type isAiGenerated title }
      ... on YoutubePostMetadata { type title category { categoryId } privacy madeForKids notifySubscribers
        embeddable license isAiGenerated }
      ... on SubstackPostMetadata { type linkAttachment { url } }'''
# The account a post is on. Field names verified with introspect_schema on
# 27 October 2026; verify against live schema after a provider change.
CHANNEL_FIELDS = 'channel { id name service isDisconnected isLocked }'
POST_FIELDS = '''id status text dueAt channelId channelService schedulingType via ''' + CHANNEL_FIELDS + '''
    assets { type source mimeType
      ... on ImageAsset { image { altText userTags { handle x y } } }
      ... on VideoAsset { video { title thumbnailOffset } } }
    metadata { ''' + METADATA_FIELDS + ''' }'''

# What the edit does with each field the reads select (F109). An edit is revalidated as a
# whole post (F01), so a field selected here that the edit neither sends nor holds on would
# be dropped from the post: a draft with any other field set holds as uncarried_field_set.
# `type` is carried as the post's shape on the services whose input takes none, and an
# asset's mimeType follows its file. A newly selected field holds until it is listed here.
HANDLED_METADATA = {
    'InstagramPostMetadata': {'type', 'shouldShareToFeed', 'isAiGenerated', 'firstComment', 'link', 'stickerFields',
                              'geolocation'},
    'FacebookPostMetadata': {'type', 'firstComment', 'linkAttachment'},
    'TwitterPostMetadata': {'type', 'isAiGenerated', 'threadCount', 'retweet'},
    'ThreadsPostMetadata': {'type', 'topic', 'locationId', 'locationName', 'threadCount', 'linkAttachment'},
    'TiktokPostMetadata': {'type', 'isAiGenerated', 'title'},
    'YoutubePostMetadata': {'type', 'title', 'category', 'privacy', 'madeForKids', 'notifySubscribers', 'embeddable',
                            'license', 'isAiGenerated'},
    'SubstackPostMetadata': {'type', 'linkAttachment'},
}
HANDLED_ASSET = {'type', 'source', 'mimeType', 'image', 'video', 'document'}
HANDLED_MEDIA = {'image': {'altText', 'userTags'}, 'video': {'title', 'thumbnailOffset'}}
# The services whose grid or player shows a video's cover (engine/run/cover_gate.py COVER_SERVICES, kept here so
# this client imports nothing of the engine's).
COVER_SERVICES = ('instagram', 'tiktok', 'youtube', 'facebook', 'threads', 'twitter')
# Where a post's one subscribe link is written in PostInputMetaData (specs/subscribe-route.json link_field, the
# plan Krish approved on 8 Dec 2026, B2): Buffer's metadata key and field for each channel whose link sits outside
# the words. The other fields are never written here: a YouTube description (and the words on threads and x) is the
# post's text, which Krish signs, and Instagram and TikTok carry their link on the profile. Field names in
# PostInputMetaData are inferred from the read selection above, not read with introspect_schema: read them before
# intensity.json conversion link_field_rules_live is turned on.
LINK_INPUT = {'facebook': ('facebook', 'firstComment'), 'substack-notes': ('substack', 'linkAttachment')}
LINK_ELSEWHERE = ('description', 'text', 'profile', 'profile_or_keyword')


def _offset_ok(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


ACCOUNT_QUERY = 'query AccountCheck { account { id organizations { id } } }'
POST_QUERY = 'query GetPost($input: PostInput!) { post(input: $input) { ' + POST_FIELDS + ' } }'
POSTS_QUERY = ('query ListPosts($first: Int, $after: String, $input: PostsInput!) { posts(first: $first, after: $after, '
               'input: $input) { edges { node { ' + POST_FIELDS + ' } } pageInfo { hasNextPage endCursor } } }')
# Sent posts are only read, never edited, so their listing also selects when each went out
# (sentAt, read live on 29 October 2026); the board tick adds the native URL (externalLink,
# release.py's schema notes; not yet read live, so only the tick's own listing asks for it).
# The edit path never sees either.
def _listing(name, extra):
    return ('query ' + name + '($first: Int, $after: String, $input: PostsInput!) { posts(first: $first, '
            'after: $after, input: $input) { edges { node { ' + POST_FIELDS + ' ' + extra + ' } } '
            'pageInfo { hasNextPage endCursor } } }')


SENT_QUERY = _listing('ListSentPosts', 'sentAt')
LINKED_QUERY = _listing('ListSentPostsLinked', 'sentAt externalLink')
SCHEDULE_MUTATION = ('mutation ScheduleDraft($input: EditPostInput!) { editPost(input: $input) { __typename '
                     '... on PostActionSuccess { post { ' + POST_FIELDS + ' } } ... on MutationError { message } } }')


class BufferError(Exception):
    """A Buffer failure named by a lower_snake code. Never carries a body, URL or key."""

    def __init__(self, code, status=None):
        self.code = code if isinstance(code, str) and CODE.match(code) else 'buffer_error'
        self.status = status
        super().__init__('Buffer: ' + self.code + (' (HTTP ' + str(status) + ')' if status else ''))


class BufferAuthError(BufferError):
    """The key was refused (401/403, or an auth error in the GraphQL body)."""

    def __init__(self, status=None):
        super().__init__('buffer_key_refused', status)


class CarryHold(ValueError):
    """The draft carries something a whole-post edit cannot carry forward safely."""

    def __init__(self, code):
        self.code = code
        super().__init__(code)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """A redirect could carry the bearer elsewhere, so the API client follows none."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise BufferError('redirect_refused', code)


class _HttpsRedirectOnly(urllib.request.HTTPRedirectHandler):
    """Media hosts may redirect to a CDN; only to https, and never with a key."""

    def __init__(self, loopback=False):
        self.loopback = loopback

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not (newurl.startswith('https://') or (self.loopback and LOOPBACK.match(newurl))):
            raise BufferError('asset_redirect_refused', code)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _transient(error):
    if isinstance(error, urllib.error.HTTPError):
        return error.code >= 500
    # A cut-off body (IncompleteRead) is an HTTPException, not an OSError.
    return isinstance(error, (urllib.error.URLError, socket.timeout, ConnectionError, TimeoutError,
                              http.client.HTTPException))


class Buffer:
    """Reads, plus one scheduling edit of a draft. Nothing else."""

    def __init__(self, key, endpoint=ENDPOINT, timeout=TIMEOUT, loopback_for_tests=False):
        if loopback_for_tests:
            if not LOOPBACK.match(endpoint or ''):
                raise BufferError('endpoint_refused')
        elif endpoint != ENDPOINT:
            raise BufferError('endpoint_refused')
        if not isinstance(key, str) or not key or any(c.isspace() for c in key):
            raise BufferError('buffer_key_missing')
        self._endpoint = endpoint
        self._key = key
        self._timeout = timeout
        self._loopback = loopback_for_tests
        handlers = [_NoRedirect()]
        if loopback_for_tests:
            handlers.append(urllib.request.ProxyHandler({}))
        self._opener = urllib.request.build_opener(*handlers)
        self.mutations = 0
        self.requests = 0

    def __repr__(self):
        return '<Buffer client>'

    # Transport

    def _send(self, body):
        data = json.dumps(body, ensure_ascii=False).encode('utf-8')
        request = urllib.request.Request(self._endpoint, data=data, method='POST', headers={
            'Authorization': 'Bearer ' + self._key, 'Content-Type': 'application/json', 'Accept': 'application/json'})
        self.requests += 1
        with self._opener.open(request, timeout=self._timeout) as response:
            raw = response.read(MAX_RESPONSE + 1)
        if len(raw) > MAX_RESPONSE:
            raise BufferError('response_too_large')
        return raw

    def _graphql(self, operation, query, variables=None, retry=True):
        """One GraphQL call. A read is tried twice on a transient failure; a mutation passes
        retry=False and is sent once, because a failure may still have landed (F107)."""
        body = {'operationName': operation, 'query': query, 'variables': variables or {}}
        raw = None
        for attempt in ((1, 2) if retry else (1,)):
            try:
                raw = self._send(body)
                break
            except BufferError:
                raise
            except urllib.error.HTTPError as error:
                status = error.code
                error.close()
                if status in (401, 403):
                    raise BufferAuthError(status) from None
                if retry and attempt == 1 and _transient(error):
                    continue
                if status == 429:
                    raise BufferError('buffer_rate_limited', status) from None
                raise BufferError('buffer_server_error' if status >= 500 else 'buffer_rejected', status) from None
            except (urllib.error.URLError, OSError, http.client.HTTPException) as error:
                if retry and attempt == 1 and _transient(error):
                    continue
                reason = getattr(error, 'reason', error)
                raise BufferError('buffer_timeout' if isinstance(reason, socket.timeout) else 'buffer_unreachable') from None
        try:
            result = json.loads(raw.decode('utf-8'))
        except (ValueError, UnicodeDecodeError):
            raise BufferError('buffer_bad_response') from None
        if not isinstance(result, dict):
            raise BufferError('buffer_bad_response')
        errors = result.get('errors')
        if errors:
            codes = {((e or {}).get('extensions') or {}).get('code') for e in errors if isinstance(e, dict)}
            if codes & set(AUTH_CODES):
                raise BufferAuthError()
            raise BufferError('buffer_graphql_error')
        if not isinstance(result.get('data'), dict):
            raise BufferError('buffer_bad_response')
        return result['data']

    # Reads

    def account_check(self):
        """Proves the key works. Returns ids only: {'account': True, 'organization_ids': [...]}."""
        account = self._graphql('AccountCheck', ACCOUNT_QUERY).get('account')
        if not isinstance(account, dict) or not account.get('id'):
            raise BufferError('buffer_bad_response')
        orgs = [o.get('id') for o in account.get('organizations') or [] if isinstance(o, dict) and o.get('id')]
        return {'account': True, 'organization_ids': orgs}

    def get_post(self, post_id):
        if not isinstance(post_id, str) or not BUFFER_ID.match(post_id):
            raise BufferError('bad_post_id')
        post = self._graphql('GetPost', POST_QUERY, {'input': {'id': post_id}}).get('post')
        if not isinstance(post, dict) or post.get('id') != post_id:
            raise BufferError('post_not_read_back')
        return post

    def list_posts(self, organization_id, status=None, channel_ids=None, since=None, links=False):
        """Posts in one organisation, filtered by status, channels and dueAt from since.
        A sent listing also carries sentAt, and with links=True each post's externalLink."""
        flt = {}
        if status:
            flt['status'] = [status] if isinstance(status, str) else list(status)
        if channel_ids:
            flt['channelIds'] = list(channel_ids)
        if since:
            flt['dueAt'] = {'start': since}
        variables = {'first': PAGE, 'after': None, 'input': {'organizationId': organization_id, 'filter': flt}}
        out = []
        for _ in range(MAX_PAGES):
            op, query = ('ListPosts', POSTS_QUERY)
            if flt.get('status') == ['sent']:
                op, query = ('ListSentPostsLinked', LINKED_QUERY) if links else ('ListSentPosts', SENT_QUERY)
            posts = self._graphql(op, query, variables).get('posts') or {}
            out += [e['node'] for e in posts.get('edges') or [] if isinstance(e, dict) and isinstance(e.get('node'), dict)]
            page = posts.get('pageInfo') or {}
            if not page.get('hasNextPage') or not page.get('endCursor'):
                return out
            variables['after'] = page['endCursor']
        raise BufferError('too_many_posts')

    # The one mutation

    def schedule_draft(self, post, due_at, text=None):
        """Schedule one draft at exactly due_at, carrying its whole payload.

        post is a fresh get_post of the draft. text, when given, is the signed
        (or Krish's amended) words; otherwise the draft's own words are kept.
        Returns the post the mutation returned; the caller still reads back."""
        if not isinstance(post, dict) or post.get('status') != 'draft':
            raise BufferError('not_a_draft')
        if not isinstance(due_at, str) or not due_at:
            raise BufferError('no_due_at')
        payload = edit_input(post, due_at, text)
        self.mutations += 1
        result = self._graphql('ScheduleDraft', SCHEDULE_MUTATION, {'input': payload}, retry=False).get('editPost')
        if not isinstance(result, dict):
            raise BufferError('buffer_bad_response')
        if result.get('__typename') != 'PostActionSuccess' or not isinstance(result.get('post'), dict):
            name = result.get('__typename') if isinstance(result.get('__typename'), str) else ''
            raise BufferError('edit_refused_' + re.sub(r'(?<!^)(?=[A-Z])', '_', name).lower() if name else 'edit_refused')
        return result['post']


# Carrying a draft forward

def _uncarried(record, handled):
    """True when the record sets a field (truthy) the edit does not handle (F109)."""
    return isinstance(record, dict) and any(value for key, value in record.items()
                                            if key != '__typename' and key not in handled)


def _asset_input(asset):
    kind = asset.get('type') if isinstance(asset, dict) else None
    url = asset.get('source') if isinstance(asset, dict) else None
    if not isinstance(url, str) or not url:
        raise CarryHold('asset_without_source')
    if _uncarried(asset, HANDLED_ASSET) or _uncarried(asset.get(kind), HANDLED_MEDIA.get(kind, ())):
        raise CarryHold('uncarried_field_set')
    if kind == 'image':
        body = {'url': url}
        image = asset.get('image') or {}
        meta = {}
        if image.get('altText'):
            meta['altText'] = image['altText']
        if image.get('userTags'):
            if 'altText' not in meta:
                raise CarryHold('user_tags_without_alt_text')
            meta['userTags'] = [{'handle': t['handle'], 'x': t['x'], 'y': t['y']} for t in image['userTags']]
        if meta:
            body['metadata'] = meta
        return {'image': body}
    if kind == 'video':
        body = {'url': url}
        video = asset.get('video') or {}
        meta = {k: video[k] for k in ('title', 'thumbnailOffset') if video.get(k) is not None}
        if meta:
            body['metadata'] = meta
        return {'video': body}
    if kind == 'document':
        # F52: Buffer lost a saved PDF preview; documents are held, never re-sent.
        raise CarryHold('document_asset_held')
    raise CarryHold('unknown_asset_type')


def _has_link(meta):
    return bool((meta.get('linkAttachment') or {}).get('url')) if isinstance(meta.get('linkAttachment'), dict) else False


def _metadata_input(post, link_card=None):
    """The draft's stored metadata as PostInputMetaData, or a CarryHold.

    link_card is the one link card a Substack Note may carry forward: its post's counted subscribe link
    (engine/route.py link_field, field linkAttachment), passed only while the gate's per-channel rules are on. Any
    other card, and every card when link_card is None, holds as link_preview_held, as before (F03)."""
    meta = post.get('metadata')
    if meta is None:
        return None
    if not isinstance(meta, dict):
        raise CarryHold('unknown_metadata')
    kind = meta.get('__typename')
    has_video = any(isinstance(a, dict) and a.get('type') == 'video' for a in post.get('assets') or [])
    if kind == 'LinkedInPostMetadata':
        raise CarryHold('linkedin_is_krish_click')
    if kind in HANDLED_METADATA and _uncarried(meta, HANDLED_METADATA[kind]):
        raise CarryHold('uncarried_field_set')  # e.g. a Facebook title: EditPostInput has nowhere to put it
    if kind == 'InstagramPostMetadata':
        stickers = meta.get('stickerFields') or {}
        if meta.get('link') or (isinstance(stickers, dict) and any(stickers.values())):
            raise CarryHold('instagram_link_sticker')  # F09
        out = {'type': meta['type'], 'shouldShareToFeed': bool(meta.get('shouldShareToFeed'))}
        for key in ('isAiGenerated', 'firstComment'):
            if meta.get(key) is not None:
                out[key] = meta[key]
        geo = meta.get('geolocation') or {}
        if isinstance(geo, dict) and (geo.get('id') or geo.get('text')):
            out['geolocation'] = {k: geo[k] for k in ('id', 'text') if geo.get(k) is not None}
        return {'instagram': out}
    if kind == 'FacebookPostMetadata':
        if _has_link(meta):
            raise CarryHold('link_preview_held')  # F03
        if meta.get('type') not in ('post', 'reel', 'story'):
            raise CarryHold('unknown_metadata')
        out = {'type': meta['type']}
        if meta.get('firstComment'):
            out['firstComment'] = meta['firstComment']
        return {'facebook': out}
    if kind == 'TwitterPostMetadata':
        if (meta.get('threadCount') or 0) > 0 or meta.get('retweet'):
            raise CarryHold('thread_not_carried')
        return {'twitter': {'isAiGenerated': True}} if meta.get('isAiGenerated') else None
    if kind == 'ThreadsPostMetadata':
        if (meta.get('threadCount') or 0) > 0:
            raise CarryHold('thread_not_carried')
        if _has_link(meta):
            raise CarryHold('link_preview_held')
        out = {k: meta[k] for k in ('type', 'topic', 'locationId', 'locationName') if meta.get(k) is not None}
        return {'threads': out} if out else None
    if kind == 'TiktokPostMetadata':
        if meta.get('isAiGenerated') and not has_video:
            raise CarryHold('tiktok_photo_ai_flag')  # F02
        out = {k: meta[k] for k in ('title',) if meta.get(k)}
        if meta.get('isAiGenerated'):
            out['isAiGenerated'] = True
        return {'tiktok': out} if out else None
    if kind == 'YoutubePostMetadata':
        category = (meta.get('category') or {}).get('categoryId')
        if not meta.get('title') or not category:
            raise CarryHold('youtube_needs_title_and_category')
        out = {'title': meta['title'], 'categoryId': category}
        for key in ('privacy', 'madeForKids', 'notifySubscribers', 'embeddable', 'license', 'isAiGenerated'):
            if meta.get(key) is not None:
                out[key] = meta[key]
        return {'youtube': out}
    if kind == 'SubstackPostMetadata':
        if _has_link(meta):
            if link_card is None or meta['linkAttachment']['url'] != link_card:
                raise CarryHold('link_preview_held')
            return {'substack': {'linkAttachment': {'url': link_card}}}
        return None
    raise CarryHold('unknown_metadata')


def carried(post, link_card=None):
    """Everything an edit sends besides the post id, words, dueAt and mode:
    every asset with its metadata, the post metadata and the fixed flags.
    link_card: _metadata_input's one Substack link card, or None."""
    out = {'assets': [_asset_input(a) for a in post.get('assets') or []],
           'schedulingType': 'automatic', 'saveToDraft': False}
    if post.get('channelService') in COVER_SERVICES and any(
            'video' in a and not _offset_ok((a['video'].get('metadata') or {}).get('thumbnailOffset'))
            for a in out['assets']):
        # F133 (Ruling, Krish, 2026-11-15): a video with no cover frame shows frame 0 on the grid. Never carried
        # forward with a null offset: content-engine names the cover frame first (engine/run/cover_gate.py).
        raise CarryHold('video_without_cover_offset')
    meta = _metadata_input(post, link_card)
    if meta:
        out['metadata'] = meta
    return out


def with_link(channel, metadata, link, line=None):
    """metadata (PostInputMetaData, or None) with the post's one subscribe link written in its channel's field,
    never into the text (specs/subscribe-route.json link_field; the plan Krish approved on 8 Dec 2026, B2).

    link is engine/route.py link_field's answer for this post, {channel, field, url, in_words}. On Facebook the first
    comment is line (its words, which carry url exactly) or url alone; on Substack Notes the link card is {url}. A
    field that is the words (a YouTube description; threads and x) or the profile (Instagram, TikTok) is not written
    here and metadata comes back unchanged: the words carry it as Krish signed them, the profile as its owner set
    it, and the subscribe gate checks both. CarryHold when the link is for another channel or is not https
    (link_refused), when line does not carry url (link_line_without_link), or when the field already holds something
    else (first_comment_set, link_card_set): a field is never overwritten. Returns a new dict; metadata is not
    changed."""
    if (not isinstance(link, dict) or link.get('channel') != channel or not isinstance(link.get('url'), str)
            or not link['url'].startswith('https://')):
        raise CarryHold('link_refused')
    if link.get('field') in LINK_ELSEWHERE:
        return metadata
    if channel not in LINK_INPUT or LINK_INPUT[channel][1] != link.get('field'):
        raise CarryHold('link_refused')
    key, field = LINK_INPUT[channel]
    out = {name: dict(value) if isinstance(value, dict) else value for name, value in (metadata or {}).items()}
    service = out.setdefault(key, {})
    if field == 'firstComment':
        words = link['url'] if line is None else line
        if not isinstance(words, str) or link['url'] not in words.split():
            raise CarryHold('link_line_without_link')
        if service.get('firstComment') not in (None, '', words):
            raise CarryHold('first_comment_set')
        service['firstComment'] = words
    else:
        card = service.get('linkAttachment')
        if card not in (None, {}) and card != {'url': link['url']}:
            raise CarryHold('link_card_set')
        service['linkAttachment'] = {'url': link['url']}
    return out


def edit_input(post, due_at, text=None, link=None, line=None):
    """EditPostInput for one draft: id, words, every asset, metadata, exact time.

    link (engine/route.py link_field's answer, with line for a Facebook first comment) writes the post's one
    subscribe link in its field through with_link, never into the words; a Substack link card already on the draft
    is carried when it is that link. The caller passes link only while intensity.json conversion
    link_field_rules_live is on; with link None the edit is exactly what it was.

    Every word it would schedule (the text, carried alt text, titles and first
    comments) runs content-engine's copy lint the way release does
    (engine/run/release.py copy_errors and media_copy_errors), so a failing word
    holds as copy_lint_refused before any mutation (Krish, 28 Oct 2026: "no
    content refers to Krish, ever")."""
    from .release import copy_errors, media_copy_errors  # release imports this module
    if not isinstance(post.get('id'), str) or not BUFFER_ID.match(post['id']):
        raise CarryHold('bad_post_id')
    words = post.get('text') if text is None else text
    if not isinstance(words, str) or not words.strip():
        raise CarryHold('no_words')
    payload = {'id': post['id'], 'text': words, 'mode': SCHEDULE_MODE, 'dueAt': due_at}
    card = link['url'] if isinstance(link, dict) and link.get('field') == 'linkAttachment' else None
    payload.update(carried(post, card))
    if link is not None:
        channel = {'substack': 'substack-notes', 'twitter': 'x'}.get(post.get('channelService'), post.get('channelService'))
        metadata = with_link(channel, payload.get('metadata'), link, line)
        if metadata:
            payload['metadata'] = metadata
    if copy_errors(payload['text']) or media_copy_errors(payload):
        raise CarryHold('copy_lint_refused')
    return payload


def _plain_numbers(value):
    """Floats (user tag positions) as their repr, so canonical JSON never refuses them."""
    if isinstance(value, float):
        return repr(value)
    if isinstance(value, dict):
        return {key: _plain_numbers(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_plain_numbers(item) for item in value]
    return value


def signed_meta(post, hashes):
    """What Krish signs beside the words: exactly what edit_input sends, less the
    post id, text, dueAt and mode, with each asset url replaced by the sha256 of
    its bytes (hashes, in asset order). None when the draft cannot be carried
    forward at all (that slot is held or stays Krish's click)."""
    try:
        body = carried(post)
    except CarryHold:
        return None
    if len(hashes) != len(body['assets']):
        return None
    assets = []
    for asset, digest in zip(body['assets'], hashes):
        (kind, inner), = asset.items()
        inner = {('sha256' if key == 'url' else key): (digest if key == 'url' else item) for key, item in inner.items()}
        assets.append({kind: inner})
    body['assets'] = assets
    return _plain_numbers(body)


# Media bytes

def download_bytes(url, cap=ASSET_CAP, timeout=ASSET_TIMEOUT, loopback_for_tests=False):
    """The bytes at url, read fresh, capped. Never sends a key. Any failure raises
    BufferError with a code; the caller holds."""
    if not isinstance(url, str) or not (url.startswith('https://') or (loopback_for_tests and LOOPBACK.match(url))):
        raise BufferError('asset_url_refused')
    handlers = [_HttpsRedirectOnly(loopback_for_tests)]
    if loopback_for_tests:
        handlers.append(urllib.request.ProxyHandler({}))
    request = urllib.request.Request(url, method='GET', headers={'Accept': '*/*'})
    chunks, size = [], 0
    try:
        with urllib.request.build_opener(*handlers).open(request, timeout=timeout) as response:
            while True:
                chunk = response.read(1 << 16)
                if not chunk:
                    break
                size += len(chunk)
                if size > cap:
                    raise BufferError('asset_too_large')
                chunks.append(chunk)
    except BufferError:
        raise
    except (urllib.error.URLError, OSError, ValueError, http.client.HTTPException):
        raise BufferError('asset_download_failed') from None
    if size == 0:
        raise BufferError('asset_download_failed')
    return b''.join(chunks)


def download_sha256(url, cap=ASSET_CAP, timeout=ASSET_TIMEOUT, loopback_for_tests=False):
    """sha256 and size of the bytes at url, read fresh, capped. Never sends a key.
    Any failure raises BufferError with a code; the caller holds."""
    digest, size, _ = download_facts(url, cap, timeout, loopback_for_tests)
    return digest, size


def file_type(head):
    """A file's extension from its first bytes (png, jpg, gif, webp, mp4, mov, webm), or None for anything else
    (an HTML page, a document): a mock is only ever a picture or a video."""
    if head.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'png'
    if head.startswith(b'\xff\xd8\xff'):
        return 'jpg'
    if head[:4] == b'GIF8':
        return 'gif'
    if head[:4] == b'RIFF' and head[8:12] == b'WEBP':
        return 'webp'
    if head[4:8] == b'ftyp':
        return 'mov' if head[8:12] == b'qt  ' else 'mp4'
    if head.startswith(b'\x1a\x45\xdf\xa3'):
        return 'webm'
    return None


def download_facts(url, cap=ASSET_CAP, timeout=ASSET_TIMEOUT, loopback_for_tests=False):
    """(sha256, size, extension) of the bytes at url, read fresh and capped; the extension is file_type of
    the first bytes.
    Never sends a key. Any failure raises BufferError with a code; the caller holds."""
    if not isinstance(url, str) or not (url.startswith('https://') or (loopback_for_tests and LOOPBACK.match(url))):
        raise BufferError('asset_url_refused')
    handlers = [_HttpsRedirectOnly(loopback_for_tests)]
    if loopback_for_tests:
        handlers.append(urllib.request.ProxyHandler({}))
    request = urllib.request.Request(url, method='GET', headers={'Accept': '*/*'})
    digest, size, head = hashlib.sha256(), 0, b''
    try:
        with urllib.request.build_opener(*handlers).open(request, timeout=timeout) as response:
            while True:
                chunk = response.read(1 << 16)
                if not chunk:
                    break
                if len(head) < 16:
                    head += chunk[:16 - len(head)]
                size += len(chunk)
                if size > cap:
                    raise BufferError('asset_too_large')
                digest.update(chunk)
    except BufferError:
        raise
    except (urllib.error.URLError, OSError, ValueError, http.client.HTTPException):
        raise BufferError('asset_download_failed') from None
    if size == 0:
        raise BufferError('asset_download_failed')
    return digest.hexdigest(), size, file_type(head)
