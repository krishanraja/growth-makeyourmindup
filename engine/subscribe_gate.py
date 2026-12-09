"""The subscribe gate on every Buffer post this engine's channels send (Ruling, Krish, 2026-11-12).

From 2 to 11 November the eight pinned makeyourmindup channels sent 58 posts through Buffer and none of them
asked anyone to subscribe: hand-run sessions drafted straight into Buffer with the connector, so the subscribe
route that release and social preflight require (subscribe_cta, intensity.json conversion) never ran. This
module is the one check on the path every post takes, the Buffer connector's create_post and edit_post; the
Claude Code hook in .claude/hooks/buffer-subscribe-gate.py calls it before the connector runs.

A post on one of this engine's pinned channels (engine/buffer_channels.py) needs the tagged subscribe page
(intensity.json conversion.subscribe_url, with all four UTM tags GA4 credits it by, engine/route.py, and
utm_source naming the channel):

- in the post's own words, on a channel whose posts carry a clickable link;
- or in the first comment (Buffer's firstComment), the first reply;
- or, on Instagram and TikTok, where a post's words carry no clickable link, in the first comment, or words
  that point to the profile link (whose link is the tagged subscribe page, engine/channel_audit.py).

Below the conversion urgency nothing is required, as everywhere else. Other ventures' channels in the shared
Buffer organisation are never this engine's and pass untouched. Offline only: no network, no credentials.

A channel this engine handed to another engine is refused outright, at every urgency, before any subscribe
check (owners.HOLD): Krish's personal LinkedIn is growth-mindmake's (Ruling, Krish, 2026-11-13), so a
create_post on its Buffer channel id (buffer_channels.HANDED_OFF_CHANNELS), or a call that carries LinkedIn's
own metadata, never runs from this repository.

Buffer's edit_post names only its post (postId) and no channel, so an edit is gated by the post: read before
you edit. The channel of each post read (get_post, list_posts or create_post) is recorded by the hook
.claude/hooks/buffer-post-channels.py, and this engine's release ledgers, which record each released post with
its channel, seed the same map (engine/post_channels.py). An edit of a post on a handed-off channel is refused with the same
line; an edit of a post whose channel is not known is refused until the post is read with get_post. Once
read, an edit on this engine's channels is checked as before, and one on another venture's channel passes.

Two routes are credited (specs/subscribe-route.json, schema 2): the counted /go exit, which names its channel by
from (ig, fb, yt, sn, tt; engine/route.py FROM), and the legacy page, which names it by utm_source. A post drafted
with either passes, so the counted route going live holds nothing already drafted.

A link from the weekly edition (utm_source=newsletter, specs/subscribe-route.json edition; Krish, 2026-11-25) is
credited to newsletter (credited_source). It is the edition's own link, so it never stands in for a channel's:
a post that carries only an edition link is held as before, now with the reason that names it.

The per-channel rule table (FIELD_RULES; specs/subscribe-route.json link_field; the plan Krish approved on 8 Dec
2026, B2). Captions stay link-free and each channel's one link sits in the field that clicks:

- instagram: the words carry no URL at all, and the caption's last line is a profile line (status in_use or
  approved) or the line of an armed keyword (specs/keywords.json); the profile carries the link;
- facebook: the tagged link is in firstComment, and the words carry no subscribe link;
- substack-notes: the tagged link is the linkAttachment card, and the words carry no subscribe link;
- youtube: the tagged link is in the description (Buffer's text for a YouTube post), not a first comment.

The table is code, not only a session hook: engine/run/autorelease.py and engine/run/buffer_drafts.py call errors()
on the exact call they are about to send. It is behind a switch, intensity.json conversion link_field_rules_live,
off: while it is off every channel is gated exactly as before, because turning it on changes which posts can go out
(Krish's decision 20 and his yes on the link lines come first). Other channels (tiktok, threads, x) keep the rule
above either way.
"""
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, urlsplit

from . import intensity, owners, post_channels
from .buffer_channels import BUFFER_CHANNEL_ID, HANDED_OFF_CHANNELS

HOLD = 'subscribe_route_missing'
UNKNOWN = 'post_channel_unknown'
UNREAD_POST = 'read the post with get_post first, so its channel is known'
CHANNEL_BY_ID = {v: k for k, v in BUFFER_CHANNEL_ID.items()}
# Buffer's metadata key for each channel, where it differs from the channel name: Buffer keeps an X post's
# metadata (its thread among it) under twitter, as its create_post schema names it.
SERVICE = {'substack-notes': 'substack', 'x': 'twitter'}
# The channel each of Buffer's metadata keys belongs to, the inverse of SERVICE (an edit names no channel).
CHANNEL_BY_SERVICE = {SERVICE.get(channel, channel): channel for channel in BUFFER_CHANNEL_ID}
TOOLS = ('create_post', 'edit_post')
# The per-channel rule table (specs/subscribe-route.json link_field, engine/route.py LINK_FIELD): where each channel's
# one link must sit while intensity.json conversion link_field_rules_live is true. words_may_link is whether the
# post's own words may carry a link at all (on Instagram no URL; on Facebook and Notes no subscribe link; a YouTube
# description is where its link goes).
FIELD_RULES = {
    'instagram': {'field': 'profile_or_keyword', 'words_may_link': False},
    'facebook': {'field': 'firstComment', 'words_may_link': False},
    'substack-notes': {'field': 'linkAttachment', 'words_may_link': False},
    'youtube': {'field': 'description', 'words_may_link': True},
}
KEYWORDS = Path('specs') / 'keywords.json'
KEYWORDS_SCHEMA = 'mymu-keywords/1'
LINE_STATUSES = ('in_use', 'approved', 'proposed')
# Any link in an Instagram caption, a bare www. address included: none of them can be clicked there.
ANY_URL = re.compile(r'(?:https?://|\bwww\.)[^\s<>"]+', re.I)
QUOTES = str.maketrans({'\u2018': "'", '\u2019': "'", '\u201c': '"', '\u201d': '"'})


def _texts(tool_input, channel):
    """(words, first_comment, other_links): the post's own words (thread items included), its first comment
    and any link Buffer attaches outside the words (link card, story link sticker)."""
    meta = (tool_input.get('metadata') or {})
    key = SERVICE.get(channel, channel)
    service = meta.get(key) or {}
    thread = list(service.get('thread') or [])
    words = [tool_input.get('text') or '']
    for item in thread:
        words.append(item.get('text') or '')
    links = []
    # A link card sits on the post or on a thread item, on the item itself or in Buffer's documented shape for a
    # thread item (thread[i].metadata.<service>.linkAttachment).
    for holder in [service] + thread + [(item.get('metadata') or {}).get(key) or {} for item in thread]:
        card = (holder.get('linkAttachment') or {}) if isinstance(holder, dict) else {}
        if card.get('url'):
            links.append(card['url'])
    if service.get('link'):
        links.append(service['link'])
    return '\n'.join(words), service.get('firstComment') or '', links


def credited_source(url, root=intensity.ROOT):
    """The source a tagged subscribe link is credited to, or None.

    A link from the weekly edition (its four tags, specs/subscribe-route.json edition, engine/route.py
    edition_tags) is credited to newsletter (Krish, 2026-11-25); any other link to the pinned channel its
    utm_source names, Buffer's own service name included. The social sources are unchanged: newsletter is never one
    of them, so an edition link never stands in for a channel's own link."""
    from . import route  # route imports this module, so it is read here, when first needed
    if route.edition_tags(url, root):
        return route.EDITION_SOURCE
    query = parse_qs(urlsplit(url).query)
    if intensity.page_of(url, root) == 'counted':
        code = (query.get('from') or [''])[0].strip().lower()
        return route.CHANNEL_BY_FROM.get(code)
    tag = (query.get('utm_source') or [''])[0].strip().lower()
    channel = CHANNEL_BY_SERVICE.get(tag, tag)
    return channel if channel in BUFFER_CHANNEL_ID else None


def _source_errors(url, channel, root=intensity.ROOT):
    from . import route
    query = parse_qs(urlsplit(url).query)
    if intensity.page_of(url, root) == 'counted':
        code = (query.get('from') or [''])[0].strip().lower()
        if channel in route.FROM and code == route.FROM[channel]:
            return []
        if channel not in route.FROM:
            return [url + ' is a counted link, but ' + channel + ' has no from value the cover counter counts; '
                    'its link stays on the legacy route (specs/subscribe-route.json from)']
        return ['from=' + (code or '(none)') + ' does not name the channel ' + channel + ' (from=' + route.FROM[channel]
                + ')']
    tag = (query.get('utm_source') or [''])[0].strip().lower()
    names = {channel, SERVICE.get(channel, channel)}
    if tag in names:
        return []
    if credited_source(url, root) == 'newsletter':
        return [url + ' is a link from the weekly edition, credited to newsletter (specs/subscribe-route.json '
                'edition); a ' + channel + ' post carries its own link, utm_source=' + channel]
    return ['utm_source=' + (tag or '(none)') + ' does not name the channel ' + channel]


def _tagged(text, channel, root):
    """The first tagged subscribe URL in text that names this channel, and why each other one fails."""
    why = []
    for url in intensity.URL_IN_TEXT.findall(text or ''):
        url = url.rstrip('.,;:!?)')
        if intensity.page_of(url, root) is None:
            continue
        problems = intensity.subscribe_errors({'url': url, 'placement': 'in_post'}, channel, url, None, 5, root)
        problems = problems or _source_errors(url, channel, root)
        if not problems:
            return url, []
        why += problems
    return None, why


def _handed_off(tool_input, channel_id=None):
    """Why this call acts on a channel another engine owns, or '': its Buffer channel id (the call's own, or, for
    an edit, the one its post was read on), or a metadata key that is that channel's own (Ruling, Krish,
    2026-11-13)."""
    channel_id = tool_input.get('channelId') if channel_id is None else channel_id
    if isinstance(channel_id, str) and channel_id in HANDED_OFF_CHANNELS:
        return 'Buffer channel ' + channel_id + ': ' + owners.refusal(HANDED_OFF_CHANNELS[channel_id])
    meta = tool_input.get('metadata')
    for key in (meta if isinstance(meta, dict) else {}):
        if owners.handed_off_channel(key):
            return 'a ' + str(key) + ' post: ' + owners.refusal(key)
    return ''


def rules_live(root=intensity.ROOT):
    """True when the per-channel rule table is on (intensity.json conversion link_field_rules_live)."""
    return intensity.bounds(root)['conversion']['link_field_rules_live'] is True


def keywords(root=intensity.ROOT):
    """specs/keywords.json under root (else this repository's), checked: its schema, each profile line's channel,
    words and status, and each keyword's channel, line and armed flag. ValueError when it is malformed."""
    path = Path(root) / KEYWORDS
    with open(path if path.is_file() else intensity.ROOT / KEYWORDS, encoding='utf-8') as handle:
        value = json.load(handle)
    if not isinstance(value, dict) or value.get('schema') != KEYWORDS_SCHEMA:
        raise ValueError('specs/keywords.json needs schema ' + KEYWORDS_SCHEMA)
    for entry in value.get('profile_lines') or []:
        if (not isinstance(entry, dict) or entry.get('channel') not in BUFFER_CHANNEL_ID
                or not isinstance(entry.get('line'), str) or not entry['line'].strip()
                or entry.get('status') not in LINE_STATUSES):
            raise ValueError('a profile line needs a pinned channel, its words and a status (' + ', '.join(LINE_STATUSES)
                             + ')')
    for entry in value.get('keywords') or []:
        if (not isinstance(entry, dict) or entry.get('channel') not in BUFFER_CHANNEL_ID
                or not isinstance(entry.get('keyword'), str) or not re.match(r'^[A-Z][A-Z0-9]{1,23}$', entry['keyword'])
                or not isinstance(entry.get('line'), str) or entry['keyword'] not in entry['line']
                or entry.get('line_status') not in LINE_STATUSES or not isinstance(entry.get('armed'), bool)):
            raise ValueError('a keyword needs a pinned channel, an upper-case keyword, a line that names it, a '
                             'line_status and armed true or false')
        if entry['armed'] and entry['line_status'] == 'proposed':
            raise ValueError('keyword ' + entry['keyword'] + ' is armed on a line Krish has not approved')
    return value


def _fold(line):
    """A line as the gate compares it: curly quotes made straight, runs of space made one, trimmed."""
    return ' '.join(str(line).translate(QUOTES).split())


def ending_lines(channel, root=intensity.ROOT):
    """{'profile': [...], 'keyword': [...]}: the lines a caption on channel may end on under the rule table, folded.
    A profile line counts when its status is in_use or approved; a keyword line only when the keyword is armed."""
    value = keywords(root)
    return {'profile': [_fold(e['line']) for e in value.get('profile_lines') or []
                        if e['channel'] == channel and e['status'] in ('in_use', 'approved')],
            'keyword': [_fold(e['line']) for e in value.get('keywords') or []
                        if e['channel'] == channel and e['armed'] and e['line_status'] != 'proposed']}


def keyword_for(channel, words, root=intensity.ROOT):
    """The keyword row (specs/keywords.json keywords) whose line a caption on channel ends on, or None. A proposed
    line never counts; armed or not, an approved line names its keyword, so the step to arm it can be said.
    Words are compared as the gate compares them (folded, never a model)."""
    lines = [part for part in str(words or '').splitlines() if part.strip()]
    if not lines:
        return None
    last = _fold(lines[-1])
    return next((r for r in keywords(root).get('keywords') or [] if r['channel'] == channel
                 and r['line_status'] != 'proposed' and _fold(r['line']) == last), None)


def _subscribe_links(text, root):
    """Every subscribe-page link (counted or legacy, tagged or not) in text."""
    return [u.rstrip('.,;:!?)') for u in intensity.URL_IN_TEXT.findall(text or '')
            if intensity.page_of(u.rstrip('.,;:!?)'), root) is not None]


def field_errors(tool_input, channel, urgency, root=intensity.ROOT):
    """Why this post on channel breaks the per-channel rule table (FIELD_RULES), or []. The caller has checked the
    channel is this engine's, the urgency requires a route and the table is on."""
    rule = FIELD_RULES[channel]
    meta = tool_input.get('metadata') if isinstance(tool_input.get('metadata'), dict) else {}
    service = meta.get(SERVICE.get(channel, channel)) if isinstance(meta.get(SERVICE.get(channel, channel)), dict) else {}
    words, first, _ = _texts(tool_input, channel)
    caption = tool_input.get('text') or ''
    lead = HOLD + ': this ' + channel + ' post at U' + str(urgency) + ' '
    why = []
    if channel == 'instagram':
        found = ANY_URL.findall(words) + ([service['link']] if service.get('link') else [])
        if found:
            why.append(lead + 'carries a URL in its words, which Instagram never makes clickable (' + found[0].rstrip(
                '.,;:!?)') + '); the link is the profile\'s, and the caption ends on the profile line or an armed '
                'keyword line (specs/keywords.json)')
        lines = [line for line in caption.splitlines() if line.strip()]
        last = _fold(lines[-1]) if lines else ''
        allowed = ending_lines(channel, root)
        if last not in allowed['profile'] + allowed['keyword']:
            why.append(lead + 'must end on the profile line (' + ' | '.join(allowed['profile'] or ['none in use'])
                       + ') or an armed keyword line (' + (' | '.join(allowed['keyword']) or 'none armed') + '); its '
                       'last line is: ' + (last or '(none)') + ' (specs/keywords.json; FIELD_RULES)')
        return why
    if not rule['words_may_link']:
        stray = _subscribe_links(words, root)
        if stray:
            why.append(lead + 'carries a subscribe link in its words (' + stray[0] + '); its one link goes in '
                       + rule['field'] + ', never in the text (FIELD_RULES; specs/subscribe-route.json link_field)')
    if rule['field'] == 'firstComment':
        place, text = 'firstComment', first
    elif rule['field'] == 'linkAttachment':
        card = service.get('linkAttachment') if isinstance(service.get('linkAttachment'), dict) else {}
        place, text = 'linkAttachment', card.get('url') or ''
    else:
        place, text = 'the description', caption
    url, problems = _tagged(text, channel, root)
    if not url:
        why.append(lead + 'carries no tagged subscribe link in ' + place + ' (FIELD_RULES; engine/route.py '
                   'link_field)')
        why += problems
    return why


def errors(tool_name, tool_input, urgency=None, root=intensity.ROOT, posts=None):
    """Why this Buffer call would send a post with no subscribe route, or on a channel another engine owns, or [].

    tool_name is the connector tool's name (anything ending create_post or edit_post); tool_input its input.
    urgency is the North Star urgency (intensity.state); None reads it. posts is {post id: channel id} for the
    posts already read (engine/post_channels.py); None reads the map under root."""
    if not str(tool_name).endswith(TOOLS) or not isinstance(tool_input, dict):
        return []
    edit = str(tool_name).endswith('edit_post')
    read_on = None
    if edit:
        posts = post_channels.known(root) if posts is None else posts
        read_on = posts.get(tool_input.get('postId')) if isinstance(tool_input.get('postId'), str) else None
    handed = _handed_off(tool_input, read_on)
    if handed:
        return [owners.HOLD + ': ' + handed]
    unnamed = []  # main's offline channel inference is replaced by the channel the post was read on
    if edit and read_on is None:
        return [UNKNOWN + ': ' + UNREAD_POST + '. An edit names only its post, and Buffer post '
                + str(tool_input.get('postId')) + ' has not been read here, so it may be on Krish\'s personal '
                'LinkedIn, which is growth-mindmake\'s (Ruling, Krish, 2026-11-13)']
    if edit and read_on not in CHANNEL_BY_ID:
        return []  # another venture's channel: never this engine's, passes untouched
    channel = CHANNEL_BY_ID.get(read_on if edit else tool_input.get('channelId'))
    if edit:
        # An edit of a post on this engine's channel, read on that channel. It is checked when its words or first
        # comment speak for the publication; an edit that changes no words (a reschedule, an asset swap) keeps
        # what was checked.
        meta = tool_input.get('metadata') or {}
        service = next((k for k, v in meta.items() if isinstance(v, dict) and ('firstComment' in v or 'thread' in v)), None)
        said = (tool_input.get('text') or '') + ' ' + str((meta.get(service) or {}).get('firstComment') or '')
        if 'text' not in tool_input or 'makeyourmindup' not in said.lower():
            return []
    if channel is None:
        return []
    if urgency is None:
        urgency = intensity.state(root)['urgency']
    if not intensity.subscribe_required(urgency, root):
        return []
    if unnamed:
        return unnamed
    if channel in FIELD_RULES and rules_live(root):
        return field_errors(tool_input, channel, urgency, root)
    words, first, links = _texts(tool_input, channel)
    url, why = _tagged(words + '\n' + '\n'.join(links), channel, root)
    if url:
        return []
    url, why_first = _tagged(first, channel, root)
    if url:
        return []
    from . import route
    conversion = intensity.bounds(root)['conversion']
    if channel in conversion['profile_link_channels']:
        if not intensity.subscribe_errors({'url': route.profile_url(channel, root), 'placement': 'profile_link'},
                                          channel, words, None, urgency, root):
            return []
    if route.counted(channel, root):
        shape = (conversion['subscribe_url'] + '?from=' + route.FROM[channel]
                 + '&src=<post key>&utm_content=<post or slot id>')
    else:
        shape = (conversion['legacy_subscribe_url'] + '?utm_source=' + channel
                 + '&utm_medium=social&utm_campaign=growth&utm_content=<post or slot id>')
    where = ('in the first comment, or words that point to the profile link'
             if channel in conversion['profile_link_channels'] else 'in the words or the first comment')
    return [HOLD + ': this ' + channel + ' post carries no subscribe route at U' + str(urgency) + '. Put '
            + shape + ' ' + where + ' (engine/route.py subscribe_url; intensity.json conversion; Ruling, Krish, '
            '2026-11-12)'] + why + why_first
