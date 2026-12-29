"""Buffer reads for the measure job, behind one small interface.

The measure job needs only two calls from a Buffer client, so any client with
these methods works (engine/run/buffer_api.py in production, a fake in tests):

    client.list_posts(status='sent' or 'scheduled', since=ISO8601) -> posts
        a list of Post objects, or {'posts': [...]}, or a GraphQL connection
        {'edges': [{'node': Post}]}; each Post as Buffer's schema names it:
        id, status, via, sentAt, text, channelId, channelService,
        channel {id, name, service, isDisconnected, isLocked}, metadata and,
        when the list carries them, metrics [{type, value, unit}].
    client.get_post(post_id) -> Post
        read only when a listed post carries no `metrics` key.

Channel pinning reuses engine/run/release.py: a post counts for this engine
only when its channel is the one release.BUFFER_NAME names for that service
(release.resolve_channel), because the Buffer organisation is shared with
other ventures. Imported posts (via "network") are not this engine's
publications (F17) and are counted, never judged. A channel this engine
handed to another engine is read by its Buffer id for history only
(engine/buffer_channels.py read_channel): its posts from before the handover
are judged, later ones are the new owner's and are left out, with no hold.

Read-only: nothing here creates, edits or deletes anything in Buffer.
"""
import datetime as dt
import importlib
import math
import os

from ..buffer_channels import BUFFER_CHANNEL_ID, HANDED_OFF_CHANNELS, read_channel
from ..core import instant
from .release import CHANNELS, ChannelUnavailable, resolve_channel

KEY_ENV = 'BUFFER_API_KEY'
NOT_CONFIGURED = 'Buffer not configured'
NOT_INSTALLED = 'buffer_api not installed'
MAX_POSTS = 500
# How far ahead the pre-send check reads Buffer's scheduled posts: two days, so a routeless post is held on Krish's
# list at least one measure run before it goes out.
PRESEND_HOURS = 48


BUFFER_MODULE = 'engine.run.buffer_api'


def buffer_module():
    """engine/run/buffer_api.py when it is installed, else None."""
    try:
        return importlib.import_module(BUFFER_MODULE)
    except ModuleNotFoundError as exc:
        if exc.name != BUFFER_MODULE:
            raise
        return None


def buffer_client(environ=None, links=False):
    """(client, None) or (None, why). Degrades instead of failing when Buffer is absent.
    links=True lists sent posts with their native URL (the board tick)."""
    environ = os.environ if environ is None else environ
    key = (environ.get(KEY_ENV) or '').strip()
    if not key:
        return None, NOT_CONFIGURED
    buffer_api = buffer_module()
    if buffer_api is None:
        return None, NOT_INSTALLED
    if callable(getattr(buffer_api, 'Buffer', None)):
        return Reader(buffer_api.Buffer(key), links), None
    if callable(getattr(buffer_api, 'Client', None)):  # a stand-in with the reader's shape
        return buffer_api.Client(key), None
    return None, 'buffer_api has no client constructor this engine knows'


class Reader:
    """The measure job's view of buffer_api.Buffer: posts across the key's organisations.

    The key belongs to one person and may see several organisations; posts are
    read from each, and channel pinning (release.BUFFER_NAME) happens later.
    """

    def __init__(self, buffer, links=False):
        self.buffer, self.links = buffer, links
        self._orgs = None

    def account_check(self):
        result = self.buffer.account_check()
        self._orgs = list(result.get('organization_ids') or [])
        return result

    def list_posts(self, status=None, since=None):
        if self._orgs is None:
            self.account_check()
        posts = []
        for org in self._orgs:
            posts += (self.buffer.list_posts(org, status=status, since=since, links=True) if self.links
                      else self.buffer.list_posts(org, status=status, since=since))
        return posts

    def get_post(self, post_id):
        return self.buffer.get_post(post_id)


def _posts(listed):
    if isinstance(listed, dict):
        if isinstance(listed.get('posts'), list):
            listed = listed['posts']
        elif isinstance(listed.get('edges'), list):
            listed = [e.get('node') for e in listed['edges'] if isinstance(e, dict)]
        else:
            raise ValueError('Buffer list_posts returned no posts list')
    if not isinstance(listed, list):
        raise ValueError('Buffer list_posts returned no posts list')
    return [p for p in listed if isinstance(p, dict)]


def _channel_of(post):
    channel = post.get('channel') if isinstance(post.get('channel'), dict) else {}
    cid = channel.get('id') or post.get('channelId')
    return {'id': cid, 'name': channel.get('name'), 'service': channel.get('service') or post.get('channelService'),
            'isDisconnected': channel.get('isDisconnected', False), 'isLocked': channel.get('isLocked', False)}


def metric_values(metrics):
    """{type: value} for whole-count metrics; percentages and unreadable values are left out."""
    out = {}
    for item in metrics if isinstance(metrics, list) else []:
        if not isinstance(item, dict) or item.get('unit', 'count') != 'count' or not isinstance(item.get('type'), str):
            continue
        value = item.get('value')
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            continue
        out[item['type']] = int(value) if float(value).is_integer() else value
    return out


def _words(post):
    """The post's text, any link attachment and its first comment, so a tracked link in any is joined."""
    words = post.get('text') if isinstance(post.get('text'), str) else ''
    meta = post.get('metadata') if isinstance(post.get('metadata'), dict) else {}
    link = meta.get('linkAttachment') if isinstance(meta.get('linkAttachment'), dict) else {}
    if isinstance(link.get('url'), str):
        words += ' ' + link['url']
    if isinstance(meta.get('firstComment'), str):
        words += ' ' + meta['firstComment']  # a route in the first comment counts, as the gate allows it
    if isinstance(meta.get('link'), str):
        words += ' ' + meta['link']  # an Instagram story's link sticker, as engine/subscribe_gate.py _texts allows it
    return words


def _thread_count(post):
    """How many items follow an X or Threads post in its thread (metadata.threadCount), else 0. The listing
    selects the count only, never the items, so a route in a later item cannot be read here."""
    meta = post.get('metadata') if isinstance(post.get('metadata'), dict) else {}
    count = meta.get('threadCount')
    return count if isinstance(count, int) and not isinstance(count, bool) and count > 0 else 0


def sent_posts(client, since, now=None):
    """This engine's sent posts on its seven pinned channels, with per-post metrics where present, and its
    posts from before a handover on a channel it handed to another engine (read_channel: Krish's personal
    LinkedIn, growth-mindmake's since 13 Nov 2026), read and judged as history. A later post on a handed-off
    channel is the new owner's: left out, with no hold, for that channel is not this engine's to pin."""
    since, now = instant(since), instant(now)
    listed = _posts(client.list_posts(status='sent', since=since.isoformat()))[:MAX_POSTS]
    seen = {}
    for post in listed:
        channel = _channel_of(post)
        if isinstance(channel['id'], str):
            seen.setdefault(channel['id'], channel)
    pinned, missing, held = {}, [], []
    for cid in BUFFER_CHANNEL_ID:
        try:
            pinned[resolve_channel({'channel': cid}, list(seen.values()))['id']] = cid
        except ChannelUnavailable as exc:
            held.append({'channel': cid, 'reason': str(exc), 'status': exc.status})
        except ValueError as exc:
            (missing if str(exc).startswith('no Buffer channel') else held).append(
                {'channel': cid, 'reason': str(exc)})
    posts, imported, reads, native, history = [], 0, 0, [], 0
    for post in listed:
        channel_id = _channel_of(post)['id']
        handed = isinstance(channel_id, str) and channel_id in HANDED_OFF_CHANNELS
        cid = HANDED_OFF_CHANNELS[channel_id] if handed else pinned.get(channel_id)
        if cid is None or post.get('status') != 'sent':
            continue
        if not isinstance(post.get('sentAt'), str):
            continue  # instant(None) would read as now
        try:
            sent_at = instant(post['sentAt'])
        except (TypeError, ValueError, AttributeError):
            continue
        if not since <= sent_at <= now:
            continue
        if handed and read_channel(channel_id, sent_at) is None:
            continue  # the new owner's post, never this engine's to judge
        pid = post.get('id')
        if post.get('via') == 'network':
            imported += 1
            if isinstance(pid, str) and 0 < len(pid) <= 64:
                # Never judged (F17), but reconciled: a native post needs a route too (engine/run/reconcile.py).
                native.append({'post_id': pid, 'channel': cid, 'sent_at': sent_at, 'words': _words(post),
                               'thread_count': _thread_count(post)})
            continue
        if not isinstance(pid, str) or not pid or len(pid) > 64:
            continue
        if 'metrics' in post:
            metrics = post['metrics']
        else:
            detail = client.get_post(pid)
            reads += 1
            metrics = detail.get('metrics') if isinstance(detail, dict) else None
        history += int(handed)
        posts.append({'post_id': pid, 'channel': cid, 'service': CHANNELS[cid][0], 'sent_at': sent_at,
                      'due_at': post.get('dueAt'), 'external_link': post.get('externalLink'), 'words': _words(post),
                      'caption': post.get('text') if isinstance(post.get('text'), str) else '',
                      'thread_count': _thread_count(post),
                      'metrics': metric_values(metrics) if metrics is not None else None})
    return {'posts': posts, 'missing': missing, 'held': held, 'imported': imported, 'get_post_reads': reads,
            'listed': len(listed), 'native': native, 'history': history}


def scheduled_posts(client, now, hours=PRESEND_HOURS):
    """This engine's posts Buffer has scheduled on its seven pinned channels, due from now to `hours` ahead,
    whoever scheduled them (engine/run/reconcile.py presend checks each for a subscribe route before it goes out).

    Each is {'post_id', 'channel', 'due_at', 'text', 'metadata', 'thread_count', 'cover_offsets'}: its own words and Buffer's
    metadata as read (first comment, link card, story link sticker), never rewritten. A post on a channel another
    engine owns (HANDED_OFF_CHANNELS) is never this engine's to check, and another venture's channel is left out."""
    now = instant(now)
    until = now + dt.timedelta(hours=hours)
    listed = _posts(client.list_posts(status='scheduled', since=now.isoformat()))[:MAX_POSTS]
    seen = {}
    for post in listed:
        channel = _channel_of(post)
        if isinstance(channel['id'], str) and channel['id'] not in HANDED_OFF_CHANNELS:
            seen.setdefault(channel['id'], channel)
    pinned = {}
    for cid in BUFFER_CHANNEL_ID:
        try:
            pinned[resolve_channel({'channel': cid}, list(seen.values()))['id']] = cid
        except ValueError:
            continue  # no scheduled post on it, or a lock the sent read already reports
    out = []
    for post in listed:
        cid = pinned.get(_channel_of(post)['id'])
        if cid is None or post.get('status') != 'scheduled' or not isinstance(post.get('dueAt'), str):
            continue
        try:
            due = instant(post['dueAt'])
        except (TypeError, ValueError, AttributeError):
            continue
        pid = post.get('id')
        if not now <= due <= until or not isinstance(pid, str) or not 0 < len(pid) <= 64:
            continue
        out.append({'post_id': pid, 'channel': cid, 'due_at': due,
                    'text': post.get('text') if isinstance(post.get('text'), str) else '',
                    'metadata': post.get('metadata') if isinstance(post.get('metadata'), dict) else {},
                    'thread_count': _thread_count(post), 'cover_offsets': _cover_offsets(post)})
    return sorted(out, key=lambda p: p['due_at'])


def _cover_offsets(post):
    """The thumbnailOffset of each video asset Buffer holds for the post, in order (None where none is set)."""
    out = []
    for asset in post.get('assets') if isinstance(post.get('assets'), list) else []:
        if isinstance(asset, dict) and asset.get('type') == 'video':
            video = asset.get('video') if isinstance(asset.get('video'), dict) else {}
            out.append(video.get('thumbnailOffset'))
    return out


def account_check(client):
    """Ask Buffer who the key belongs to. True, or raise; never returns the account."""
    check = getattr(client, 'account_check', None)
    if not callable(check):
        module_check = getattr(buffer_module(), 'account_check', None)
        if not callable(module_check):
            raise ValueError('buffer_api has no account_check')
        result = module_check(client)
    else:
        result = check()
    if result is False or result is None or (isinstance(result, dict) and result.get('ok') is False):
        raise PermissionError('buffer_key_refused')
    return True


def refused(exc):
    """True when an error says the key itself was refused (401, 403 or a named refusal)."""
    code = getattr(exc, 'code', None)
    status = getattr(exc, 'status', None) or getattr(exc, 'http_status', None)
    if isinstance(exc, PermissionError) or status in (401, 403):
        return True
    return code in (401, 403, 'unauthorized', 'forbidden', 'buffer_key_refused', 'key_refused', 'UNAUTHENTICATED')
