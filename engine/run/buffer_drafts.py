"""The maker's one Buffer write: save a new draft. Never a scheduled, queued or published post.

engine/run/buffer_api.py is release's client and can only schedule an existing
draft. This module adds the one call the maker (engine/run/maker.py) needs: a
createPost with saveToDraft true and no dueAt, on this engine's pinned
channels only and never LinkedIn (F13, social/guides/buffer.md step 4).

Schema facts relied on (engine/run/release.py, read with introspect_schema on
27 October 2026; recheck after a provider change): Mutation.createPost(input:
CreatePostInput!) returns PostActionPayload. CreatePostInput needs channelId,
schedulingType and mode (ShareMode!, required, with no default in GraphQL;
only the create_post domain tool fills it in, as addToQueue). Because a mode
must be sent, the maker sends addToQueue with saveToDraft true, the shape the
draft tools in this repository have always relied on, and never a mode that
names a time or sends now. That
saveToDraft true wins over the mode is proved only by Buffer's answer, so the
maker reads every draft back, and a readback that is not a draft with no due
time stops the whole run at once, loud, as draft_not_a_draft
(engine/run/maker.py): one such post at most, never a night of them. The
first live run proves it (docs/MAKER.md).

The one read it adds, list_drafts, lists this engine's drafts created since a
given instant (PostsFiltersInput.createdAt {start}, as the domain tool's
list_posts filter takes it), so finding what is already made never reads a
channel's whole history.

Errors carry a lower_snake code only, never words, URLs or the key.

The subscribe gate is code here, not only a session hook (the plan Krish approved on 8 Dec 2026, B2): create_draft
calls engine/subscribe_gate.py errors() on the exact createPost it is about to send, at the run's urgency, and a
draft with no subscribe route is refused as subscribe_route_missing before any request. A link given as link
(engine/route.py link_field) is written in its channel's field by buffer_api.with_link, never into the words, and
only while intensity.json conversion link_field_rules_live is on (else link_field_rules_off).
"""
import re

from engine import intensity, subscribe_gate
from engine.buffer_channels import write_errors
from engine.run.buffer_api import (LOOPBACK, MAX_PAGES, PAGE, POST_FIELDS, POSTS_QUERY, Buffer, BufferError, CarryHold,
                                   _offset_ok, with_link)

CREATE_MUTATION = ('mutation CreateDraft($input: CreatePostInput!) { createPost(input: $input) { __typename '
                   '... on PostActionSuccess { post { ' + POST_FIELDS + ' } } ... on MutationError { message } } }')
# The services a draft may be made on: the four concept channels (engine/concepts.py), never LinkedIn.
DRAFT_CHANNELS = {'instagram': 'instagram', 'youtube': 'youtube', 'tiktok': 'tiktok', 'x': 'twitter'}
# CreatePostInput requires a mode; saveToDraft true keeps the post a draft, and the readback proves it
# (anything else stops the maker's run at once as draft_not_a_draft).
DRAFT_MODE = 'addToQueue'


class DraftBuffer(Buffer):
    """Buffer's reads and release's scheduling edit, plus the maker's one draft save."""

    def list_drafts(self, organization_id, channel_ids, created_since):
        """The drafts on these channels created at or after created_since (ISO 8601), every page."""
        if not isinstance(created_since, str) or not created_since:
            raise BufferError('bad_created_since')
        flt = {'status': ['draft'], 'channelIds': list(channel_ids), 'createdAt': {'start': created_since}}
        variables = {'first': PAGE, 'after': None, 'input': {'organizationId': organization_id, 'filter': flt}}
        out = []
        for _ in range(MAX_PAGES):
            posts = self._graphql('ListPosts', POSTS_QUERY, variables).get('posts') or {}
            out += [e['node'] for e in posts.get('edges') or [] if isinstance(e, dict) and isinstance(e.get('node'), dict)]
            page = posts.get('pageInfo') or {}
            if not page.get('hasNextPage') or not page.get('endCursor'):
                return out
            variables['after'] = page['endCursor']
        raise BufferError('too_many_posts')

    def create_draft(self, channel, channel_id, text, assets, metadata=None, link=None, line=None, urgency=None,
                     root=intensity.ROOT):
        """Save one new draft on this engine's pinned channel: saveToDraft true, no dueAt.

        channel is the engine's channel id (x, instagram, youtube, tiktok); assets a list of
        AssetInput ({image: {url}} or {video: {url, metadata: {thumbnailOffset}}}, https only); metadata at most the one key of
        its service. Sent once, never retried (a failure may have landed, so the caller reads
        Buffer before it tries again). Returns the post the mutation returned; the caller reads
        it back.

        link and line: the post's one subscribe link (engine/route.py link_field) and, for a first comment, its
        words, written by buffer_api.with_link while the gate's per-channel rules are on. urgency (None reads it) and
        root are the subscribe gate's: the whole call is gated by subscribe_gate.errors before it is sent."""
        if channel not in DRAFT_CHANNELS or write_errors(channel, channel_id, draft=True):
            raise BufferError('draft_channel_refused')
        if not isinstance(text, str) or not text.strip():
            raise BufferError('no_words')
        for asset in assets or []:
            pair = list(asset.items()) if isinstance(asset, dict) and len(asset) == 1 else [(None, None)]
            kind, body = pair[0]
            url = body.get('url') if isinstance(body, dict) else None
            allowed = {'url'} if kind == 'image' else {'url', 'metadata'}
            if kind not in ('image', 'video') or not isinstance(body, dict) or 'url' not in body \
                    or set(body) - allowed or not isinstance(url, str) or not (
                    url.startswith('https://') or (self._loopback and LOOPBACK.match(url))):
                raise BufferError('draft_asset_refused')
            if kind == 'video':
                # Every draft channel shows a video's cover; Buffer takes only a frame, so the designed cover is
                # baked into the cut by content-engine and its frame named (engine/run/cover_gate.py; Ruling, Krish, 2026-11-15).
                meta = body.get('metadata')
                if not isinstance(meta, dict) or set(meta) != {'thumbnailOffset'} \
                        or not _offset_ok(meta['thumbnailOffset']):
                    raise BufferError('draft_video_without_cover')
        service = DRAFT_CHANNELS[channel]
        if metadata is not None and (not isinstance(metadata, dict) or set(metadata) != {service}):
            raise BufferError('draft_metadata_refused')
        if link is not None:
            if not subscribe_gate.rules_live(root):
                raise BufferError('link_field_rules_off')
            try:
                metadata = with_link(channel, metadata, link, line)
            except CarryHold as hold:
                raise BufferError(hold.code) from None
            if metadata is not None and set(metadata) != {service}:
                raise BufferError('draft_metadata_refused')
        payload = {'channelId': channel_id, 'text': text, 'schedulingType': 'automatic', 'mode': DRAFT_MODE,
                   'saveToDraft': True, 'assets': list(assets or [])}
        if metadata:
            payload['metadata'] = metadata
        # The subscribe gate, in code: the exact call about to be sent, as the Buffer hook checks a session's.
        if subscribe_gate.errors('create_post', payload, urgency, root):
            raise BufferError(subscribe_gate.HOLD)
        self.mutations += 1
        result = self._graphql('CreateDraft', CREATE_MUTATION, {'input': payload}, retry=False).get('createPost')
        if not isinstance(result, dict):
            raise BufferError('buffer_bad_response')
        if result.get('__typename') != 'PostActionSuccess' or not isinstance(result.get('post'), dict):
            name = result.get('__typename') if isinstance(result.get('__typename'), str) else ''
            raise BufferError('create_refused_' + re.sub(r'(?<!^)(?=[A-Z])', '_', name).lower() if name
                              else 'create_refused')
        return result['post']
