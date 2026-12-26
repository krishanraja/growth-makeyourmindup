"""One subscribe route, built one way and checked one way, so every gate and GA4 agree (13 November 2026).

Before this, three places disagreed about what a tracked subscribe link is: the subscribe gate needed two
tags (utm_source and utm_content, engine/intensity.py), the GA4 join needed four (engine/run/ga4.py
own_links: utm_source, utm_medium, utm_campaign and utm_content), and the gate's own hint suggested
utm_medium=organic while the profile links Krish approved use utm_medium=social (jobs/channel-audit.md). A link
could pass the gate and still never be credited by GA4, so its post could only ever read "insufficient".

subscribe_url builds the one route: the subscribe page with all four tags, utm_medium=social (his approved
scheme), utm_campaign=growth and a unique utm_content per post or slot. intensity.subscribe_errors, the
subscribe gate and GA4 all read links by the same four tags. line_errors checks a go-live line (its words and
its first comment) the way the Buffer hook checks a hand-made call, so the engine's own path carries the same
gate as a session's (engine/run/handoff.py and engine/run/autorelease.py).

The route's shape is also written down once, for every repository that builds a subscribe link
(content-engine's kit, krishraja.com): specs/subscribe-route.json (mymu-subscribe-route/2, audit 2026-11-14,
I-09). tests/test_subscribe_route_spec.py fails when this module, engine/intensity.py, the gate or GA4's reader
stops equalling it, so change the spec and the code in one pull request. Copies elsewhere are pinned by hash;
specs/vendored-copies.json lists the ones to update.

The counted route (schema 2 of the spec; the plan Krish approved on 8 Dec 2026, B2): every link becomes
https://makeyourmindup.ai/go/subscribe?from=<ig|fb|yt|sn|tt>&src=<post key>&utm_content=<board item id>-<channel>.
makeyourmindup's cover counter counts the arrival by from and src, and GA4 and Control Center join it to its post by
utm_content. src_of makes a post key the counter takes (at most 32 characters); link_field says which field of a
channel's post carries the one link and which link it is. Until intensity.json conversion counted_route_live (and the
spec's live) is true, every builder here builds the legacy link below, exactly as before. The /go exit has carried
utm_content through since 17 December 2026 (makeyourmindup #121), so the switch is Krish's and nothing else. A channel
with no from value (threads, x) stays on the legacy route. The gate and GA4 credit both routes either way, so nothing
already drafted is held by this change.

The weekly edition (Krish, 2026-11-25: one email a week, Saturday 08:00 New York) has its own tags, the spec's
`edition` block: utm_source=newsletter, utm_medium=email, utm_campaign=weekly and
utm_content=edition-<the Saturday>-<place>. edition_url builds one of its links; edition_tags reads one back.
The subscribe gate and GA4's reader credit such a link to the source newsletter, never to a social channel, so
the social sources and the pinned Buffer channels stay exactly as they were.

Offline only: no network, no credentials. Nothing here posts, sends, publishes or spends.
"""
import datetime as dt
import hashlib
import re
from urllib.parse import parse_qsl, urlencode, urlsplit

from . import intensity, subscribe_gate

# The counted route (specs/subscribe-route.json: post_tags, from, src_pattern, link_field).
TAGS = intensity.POST_TAGS
FROM = {'instagram': 'ig', 'facebook': 'fb', 'youtube': 'yt', 'substack-notes': 'sn', 'tiktok': 'tt'}
CHANNEL_BY_FROM = {code: channel for channel, code in FROM.items()}
SRC = intensity.SRC
SRC_MAX = 32
PROFILE_SRC = 'bio'
LINK_FIELD = {'facebook': 'firstComment', 'substack-notes': 'linkAttachment', 'youtube': 'description',
              'instagram': 'profile_or_keyword', 'tiktok': 'profile', 'threads': 'text', 'x': 'text'}
# The fields whose link sits in the post's own words (a YouTube description is the post's text in Buffer).
IN_WORDS = ('description', 'text')
# The legacy route (the spec's legacy block): the four tags GA4 credits a link by, on the publication's own host.
UTMS = intensity.LEGACY_POST_TAGS
MEDIUM = 'social'
CAMPAIGN = 'growth'
CONTENT = re.compile(r'^[a-z0-9][a-z0-9_-]{0,63}$')
# The weekly edition's own links (specs/subscribe-route.json, edition; the contract with content-engine, 25 Nov 2026).
EDITION_SOURCE = 'newsletter'
EDITION_MEDIUM = 'email'
EDITION_CAMPAIGN = 'weekly'
EDITION_CONTENT = re.compile(r'^edition-[0-9]{4}-[0-9]{2}-[0-9]{2}-[a-z0-9-]{1,40}$')
EDITION_PLACES = ('forward', 'subscribe', 'piece-mon', 'piece-wed', 'piece-fri', 'video-mon', 'video-wed',
                  'video-fri', 'note')
# A subscribe place goes to the one page; a piece or video place goes to the piece's own address.
EDITION_PAGE_PLACES = ('forward', 'subscribe')
EDITION_TARGET_PLACES = ('piece-mon', 'piece-wed', 'piece-fri', 'video-mon', 'video-wed', 'video-fri')


def counted(channel, root=intensity.ROOT):
    """True when channel's links are built on the counted route: it is live (intensity.json conversion
    counted_route_live) and the channel has a from value the cover counter counts."""
    return channel in FROM and intensity.bounds(root)['conversion']['counted_route_live'] is True


def src_of(key):
    """A post key as the cover counter takes it in src: lower case, each run of characters outside a-z and 0-9 made
    one -, no leading or trailing -, at most 32. A longer key keeps its first 23 characters and adds - and the first
    8 hex characters of the sha256 of the whole key, so two posts never share one src. ValueError when nothing is
    left."""
    key = re.sub(r'[^a-z0-9]+', '-', str(key).strip().lower()).strip('-')
    if not key:
        raise ValueError('src needs a post key with a letter or digit')
    if len(key) > SRC_MAX:
        key = key[:SRC_MAX - 9].rstrip('-') + '-' + hashlib.sha256(key.encode('utf-8')).hexdigest()[:8]
    if not SRC.match(key):
        raise ValueError('not a src the cover counter takes: ' + key)
    return key


def _pinned(channel):
    if channel not in subscribe_gate.CHANNEL_BY_ID.values():
        raise ValueError('not one of this engine\'s pinned channels: ' + str(channel))


def subscribe_url(channel, content, campaign=CAMPAIGN, root=intensity.ROOT, src=None):
    """The tagged subscribe link for one post on one channel, utm_content unique to the post.

    On the counted route: the /go exit with from (the channel's own), src (src, or the post key made from content)
    and utm_content. Otherwise the legacy page with all four UTMs."""
    _pinned(channel)
    content = str(content).strip().lower()
    if not CONTENT.match(content):
        raise ValueError('utm_content must be a post or slot id: lower case letters, digits, - and _, at most 64')
    conversion = intensity.bounds(root)['conversion']
    if counted(channel, root):
        return conversion['subscribe_url'] + '?' + urlencode([('from', FROM[channel]),
                                                              ('src', src_of(content if src is None else src)),
                                                              ('utm_content', content)])
    if not CONTENT.match(campaign):
        raise ValueError('utm_campaign must be lower case letters, digits, - and _')
    return conversion['legacy_subscribe_url'] + '?' + urlencode([
        ('utm_source', channel), ('utm_medium', MEDIUM), ('utm_campaign', campaign), ('utm_content', content)])


def profile_url(channel, root=intensity.ROOT):
    """The profile link for a channel: from and src=bio on the counted route, else the legacy approved shape
    (utm_source, utm_medium=social, utm_content=bio; jobs/channel-audit.md)."""
    _pinned(channel)
    conversion = intensity.bounds(root)['conversion']
    if counted(channel, root):
        return conversion['subscribe_url'] + '?' + urlencode([('from', FROM[channel]), ('src', PROFILE_SRC)])
    return conversion['legacy_subscribe_url'] + '?' + urlencode([('utm_source', channel), ('utm_medium', MEDIUM),
                                                                 ('utm_content', PROFILE_SRC)])


MINDMAKE = 'https://mindmake.co/'
MINDMAKE_TAGS = (('utm_source', 'makeyourmindup'), ('utm_medium', 'referral'), ('utm_campaign', 'reader'))


def mindmake_url(content):
    """The link from one post or page of the publication to Mindmake, so a reader who becomes a lead there can be
    traced to it (docs/GET-GOING.md, Y12): journeys.json's mindmake route, with these tags. Nothing here can count
    the lead: Mindmake's site keeps the tags and Control Center serves the count."""
    content = str(content).strip().lower()
    if not CONTENT.match(content):
        raise ValueError('utm_content must be a post or page id: lower case letters, digits, - and _, at most 64')
    return MINDMAKE + '?' + urlencode(MINDMAKE_TAGS + (('utm_content', content),))


def item_url(item, channel, root=intensity.ROOT):
    """The one link for a board item's post on one channel: utm_content item_content(item, channel), and on the
    counted route src_of(item), the post key."""
    return subscribe_url(channel, item_content(item, channel), root=root, src=src_of(item))


def link_field(channel, item_id, root=intensity.ROOT):
    """Where a board item's post on channel carries its one link, and which link (specs/subscribe-route.json
    link_field): {channel, field, url, in_words}.

    field is firstComment (Facebook), linkAttachment (the Notes link card), description (the last line of the
    YouTube description), profile_or_keyword (Instagram) or profile (TikTok), whose words carry no link and point to
    the profile link (url is that profile link), or text (a channel still on the legacy route). in_words is True when
    the link sits in the post's own words. Read only: it builds a link and writes nothing."""
    _pinned(channel)
    field = LINK_FIELD[channel]
    if field in ('profile_or_keyword', 'profile'):
        item_content(item_id, channel)  # the item id is checked even when its link is the profile's
        url = profile_url(channel, root)
    else:
        url = item_url(item_id, channel, root)
    return {'channel': channel, 'field': field, 'url': url, 'in_words': field in IN_WORDS}


def content_of(post_id):
    """A slot or post id as a utm_content subscribe_url takes: lower case, each run of other characters made one -,
    no leading - or _, at most 64. ValueError when nothing is left."""
    content = re.sub(r'[^a-z0-9_-]+', '-', str(post_id).strip().lower()).lstrip('-_')[:64]
    if not CONTENT.match(content):
        raise ValueError('utm_content needs a slot or post id with a letter or digit')
    return content


def item_content(item, channel):
    """utm_content for a post that is a board item: content_of(<board item id>-<channel>), the rule agreed with
    Control Center (audit 2026-11-14, I-09; its buffer_sent sweep binds a post whose utm_content equals this, or the
    bare content_of(item), never a prefix). Unique per post, since one item goes out on several channels. ValueError
    for a channel that is not pinned or an id that leaves nothing."""
    _pinned(channel)
    content = content_of(str(item) + '-' + channel)
    if not content.endswith('-' + channel):
        raise ValueError('a board item id that long would lose its channel: at most 64 characters in all')
    return content


def edition_content(edition_date, place):
    """utm_content for one link in the weekly edition: edition-<the Saturday, YYYY-MM-DD>-<place>.

    edition_date is the Saturday the edition goes out (a date or YYYY-MM-DD); place is one of EDITION_PLACES.
    ValueError for any other date or place, so a link the spec does not describe is never built."""
    text = edition_date.isoformat()[:10] if isinstance(edition_date, dt.date) else str(edition_date)
    if not re.match(r'^[0-9]{4}-[0-9]{2}-[0-9]{2}$', text):
        raise ValueError('the edition date is YYYY-MM-DD, not ' + text)
    try:
        day = dt.date.fromisoformat(text)
    except ValueError:
        raise ValueError('the edition date is not a real date: ' + text) from None
    if day.weekday() != 5:
        raise ValueError('the edition date is the Saturday it goes out, not ' + day.strftime('%A ') + text)
    if place not in EDITION_PLACES:
        raise ValueError('not one of the edition places (' + ', '.join(EDITION_PLACES) + '): ' + str(place))
    content = 'edition-' + text + '-' + place
    if not EDITION_CONTENT.match(content):
        raise ValueError('not an edition utm_content: ' + content)
    return content


def edition_url(edition_date, place, target=None, root=intensity.ROOT):
    """One link in the weekly edition, with all four of its tags (specs/subscribe-route.json, edition).

    A subscribe place (forward, subscribe) goes to the one subscribe page and takes no target. A piece or video
    place goes to target, the piece's own https address on the publication, with the same four tags after any
    query it already has. note goes to either. ValueError for a target on another host, one that already carries a
    utm_ tag, or a place sent to the wrong address."""
    content = edition_content(edition_date, place)
    page = intensity.bounds(root)['conversion']['legacy_subscribe_url']
    tags = [('utm_source', EDITION_SOURCE), ('utm_medium', EDITION_MEDIUM), ('utm_campaign', EDITION_CAMPAIGN),
            ('utm_content', content)]
    if target is None:
        if place in EDITION_TARGET_PLACES:
            raise ValueError('a ' + place + ' link goes to the piece\'s own address: pass it as target')
        return page + '?' + urlencode(tags)
    if place in EDITION_PAGE_PLACES:
        raise ValueError('a ' + place + ' link goes to the one subscribe page, never to another address')
    host = urlsplit(page).hostname
    try:
        parts = urlsplit(str(target))
        port = parts.port
    except ValueError:
        raise ValueError('the piece address is not a URL: ' + str(target)) from None
    if (parts.scheme != 'https' or not intensity.same_host(parts.hostname, host) or parts.username or parts.password
            or port is not None or not parts.path.strip('/')):
        raise ValueError('a piece link goes to the piece\'s own https address on ' + host + ', not ' + str(target))
    query = parse_qsl(parts.query, keep_blank_values=True)
    if any(key.lower().startswith('utm_') for key, _ in query):
        raise ValueError('the piece address already carries a utm_ tag; pass it without one')
    link = 'https://' + parts.netloc + parts.path + '?' + urlencode(query + tags)
    return link + ('#' + parts.fragment if parts.fragment else '')


def edition_tags(url, root=intensity.ROOT):
    """The weekly edition's tags read back from url, or None when url is not one of the edition's links.

    It is one when it is on the publication's own host and carries the edition's three fixed tags exactly
    (utm_source=newsletter, utm_medium=email, utm_campaign=weekly) and an edition utm_content. Returns
    {source, content, edition_date, place}: source is what the link is credited to, always newsletter."""
    try:
        parts = urlsplit(str(url))
        host = (parts.hostname or '').lower()
    except ValueError:
        return None
    if host != urlsplit(intensity.bounds(root)['conversion']['legacy_subscribe_url']).hostname:
        return None
    tags = {}
    for key, value in parse_qsl(parts.query, keep_blank_values=True):
        tags.setdefault(key.lower(), value)
    fixed = (tags.get('utm_source'), tags.get('utm_medium'), tags.get('utm_campaign'))
    content = tags.get('utm_content') or ''
    if fixed != (EDITION_SOURCE, EDITION_MEDIUM, EDITION_CAMPAIGN) or not EDITION_CONTENT.match(content):
        return None
    return {'source': EDITION_SOURCE, 'content': content, 'edition_date': content[8:18], 'place': content[19:]}


# The keyword DM's two links (the plan Krish approved on 8 Dec 2026, M1 and M3): one private reply carries the piece's
# own link and the Brain Food link, each counted at from=<the channel's> and src=<door>-<MMDD>, the Reel's New York
# day. A DM link is always on the counted /go exit, never the legacy page: the cover counter is how the ledger reads
# it (engine/run/measure.py keyword_ledger). Facebook's door runs only inside the Facebook trial (M3).
DM_DOOR = {'instagram': 'dmb', 'facebook': 'dmf'}
DM_SRC = re.compile(r'^(dmb|dmf)-[0-9]{4}$')
DM_NOT_LIVE = ('not live: counted_route_live is off (intensity.json conversion), and Krish switches it on; do not put '
               'these links in a ManyChat message until it is on')


def dm_src(channel, day):
    """src for a keyword DM on channel for the Reel published on day (a date or YYYY-MM-DD, New York): dmb-<MMDD> on
    Instagram, dmf-<MMDD> on Facebook. ValueError for any other channel or a date that is not real."""
    if channel not in DM_DOOR:
        raise ValueError('a keyword DM runs on instagram or facebook only, not ' + str(channel))
    text = day.isoformat()[:10] if isinstance(day, dt.date) else str(day)
    try:
        when = dt.date.fromisoformat(text)
    except ValueError:
        raise ValueError('the Reel\'s day is YYYY-MM-DD, not ' + text) from None
    return DM_DOOR[channel] + '-' + when.strftime('%m%d')


def dm_content(piece_id, src):
    """utm_content for a keyword DM's links: content_of(<piece id>-<src>), so GA4 credits the DM apart from the
    Reel's own post. ValueError when the piece id is so long the src would be cut off."""
    if not DM_SRC.match(str(src)):
        raise ValueError('not a keyword DM src (dmb-MMDD or dmf-MMDD): ' + str(src))
    content = content_of(str(piece_id) + '-' + src)
    if not content.endswith('-' + src):
        raise ValueError('a piece id that long would lose its src: at most 64 characters in all')
    return content


def dm_subscribe_url(channel, src, content, root=intensity.ROOT):
    """The keyword DM's Brain Food link: the counted /go/subscribe exit with from, src and utm_content."""
    if channel not in DM_DOOR or not DM_SRC.match(str(src)) or not str(src).startswith(DM_DOOR[channel] + '-'):
        raise ValueError('a keyword DM src for ' + str(channel) + ' is ' + DM_DOOR.get(channel, '?') + '-MMDD')
    if not CONTENT.match(str(content)):
        raise ValueError('utm_content must be lower case letters, digits, - and _, at most 64')
    page = intensity.bounds(root)['conversion']['subscribe_url']
    return page + '?' + urlencode([('from', FROM[channel]), ('src', src), ('utm_content', content)])


def dm_article_url(article, channel, src, root=intensity.ROOT):
    """The piece's own https address on the publication's counted host (bare or www, intensity.COUNTED_HOSTS), with
    from and src added after any query it has, so the cover counter counts the visit by the DM. ValueError for another
    host, credentials, a port, no path, or an address that already carries from, src or a utm_ tag."""
    host = urlsplit(intensity.bounds(root)['conversion']['subscribe_url']).hostname
    try:
        parts = urlsplit(str(article))
        port = parts.port
    except ValueError:
        raise ValueError('the piece address is not a URL: ' + str(article)) from None
    if (parts.scheme != 'https' or not intensity.same_host(parts.hostname, host) or parts.username or parts.password
            or port is not None or not parts.path.strip('/') or parts.path.startswith('/go/')):
        raise ValueError('the article link is the piece\'s own https address on ' + host + ', not ' + str(article))
    query = parse_qsl(parts.query, keep_blank_values=True)
    if any(key.lower() in ('from', 'src') or key.lower().startswith('utm_') for key, _ in query):
        raise ValueError('the piece address already carries from, src or a utm_ tag; pass it without them')
    link = 'https://' + parts.netloc + parts.path + '?' + urlencode(query + [('from', FROM[channel]), ('src', src)])
    return link + ('#' + parts.fragment if parts.fragment else '')


def dm_links(piece_id, article, day, channel='instagram', root=intensity.ROOT):
    """Both links of one keyword DM, read only: {piece_id, channel, from, src, utm_content, article_link,
    subscribe_link, live, why}.

    live is True only once the counted route is on (counted(channel)); until then the links are printed with why
    they must not be used. Nothing here posts, sends, arms or calls anything."""
    piece = str(piece_id).strip()
    if not re.match(r'^[A-Za-z0-9][A-Za-z0-9:._-]{0,119}$', piece):
        raise ValueError('not a piece id: ' + str(piece_id))
    src = dm_src(channel, day)
    content = dm_content(piece, src)
    live = counted(channel, root)
    return {'piece_id': piece, 'channel': channel, 'from': FROM[channel], 'src': src, 'utm_content': content,
            'article_link': dm_article_url(article, channel, src, root),
            'subscribe_link': dm_subscribe_url(channel, src, content, root),
            'live': live, 'why': None if live else DM_NOT_LIVE}


def line_errors(line, urgency=None, root=intensity.ROOT):
    """Why a go-live line (engine/run/autorelease.py LINE_KEYS) would send a post with no subscribe route, or [].

    The same check the Buffer hook makes on a hand-made call (engine/subscribe_gate.py), on the line's words
    and its first comment. Below the conversion urgency nothing is required; another venture's channel is
    never this engine's and passes."""
    if not isinstance(line, dict):
        return ['subscribe_route_missing: the go-live line is unreadable']
    meta = line.get('meta') if isinstance(line.get('meta'), dict) else {}
    call = {'channelId': line.get('buffer_channel_id'), 'text': line.get('words') or '',
            'metadata': meta.get('metadata') if isinstance(meta.get('metadata'), dict) else {}}
    return subscribe_gate.errors('create_post', call, urgency, root)
