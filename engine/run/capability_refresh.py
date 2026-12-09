"""`growth.py run capabilities [--write] [--history FILE] [--now ISO]`: the Buffer capability record, rebuilt from
Buffer's own sent history.

social/tools/buffer.json says, per channel and format, whether a Buffer route is verified, unverified or held.
It went stale: routes that post every week still said "unverified" (the ManyChat and Buffer plan Krish approved
on 8 Dec 2026, B4). This reads what Buffer itself sent and errored in the last 14 days and proposes each route's
status by three rules:

- a route with a sent post in the last 14 days is verified, with that post's New York date and a short sha256 of
  its id (evidence_post_sha256; the newest one; a verified route's date moves only once it is FRESH_DAYS old, so a route that posts daily is rewritten
  every few days, not three times a day);
- a route with a spam flag in the last 14 days is held, with the flags' dates and count, whatever it sent;
- a held route stays held: only Krish lifts a hold, under its recheck_when (engine/social.py route).

Nothing else moves. A route Buffer shows no activity on keeps its record (engine/social.py route already holds a
verification older than recheck_after_days); a route is never added, removed or turned back to unverified. A meme
cannot be told from a single image or a short video in Buffer's data, so meme routes are never refreshed.

Built and off. A fresh verified route lets release go out (engine/run/release.py, autorelease.py) and a held one
stops it, so rewriting the record changes what can post. That waits on Krish's decision 20, the same switch as the
frozen channels (engine/buffer_channels.py DECISION_20_SIGNED). Until he signs it the refresh only writes its
proposal to .scratch/capability-refresh.json (ignored) and leaves social/tools/buffer.json as it is, --write or
not. Signed, --write rewrites social/tools/buffer.json, checks it with engine/social.py inventory and puts the old
file back if the check fails; measure.yml's capabilities job then commits that one file.

Read-only on Buffer: two listings (sent and errored posts), no write. The log carries counts and codes only, never
a post id, a word or a URL, and so does the record, which is public: a post is kept only as the first 16 hex
characters of the sha256 of its id (post_ref), which Control Center or a private read can match and the public
cannot reverse into a post. --history reads a JSON file {"sent": [...], "errored": [...]} of Buffer posts instead
of Buffer (synthetic fixtures and offline checks).
"""
import argparse
import copy
import datetime as dt
import json
import hashlib
from pathlib import Path
import re
import sys

from .. import buffer_channels
from ..core import instant, read_json, today, write_json
from . import buffer_reads
from .release import CHANNELS

ROOT = Path(__file__).resolve().parents[2]
COMMAND = 'capabilities'
TOOL_FILE = Path('social') / 'tools' / 'buffer.json'
SCRATCH_FILE = Path('.scratch') / 'capability-refresh.json'
WINDOW_DAYS = 14
FRESH_DAYS = 3
OPERATIONS = ('draft', 'schedule', 'publish')
POST_ID = re.compile(r'^[a-f0-9]{24}$')
SPAM = re.compile(r'spam', re.I)
# Where an errored post's reason may sit. Buffer's posts listing (engine/run/buffer_api.py POST_FIELDS) does not
# select an error field yet, so live reads find no reason and flag no spam until a reviewed change adds the field,
# read first with introspect_schema; the TikTok carousel hold of 9 Dec 2026 was recorded by hand for that reason.
ERROR_KEYS = ('error', 'errorMessage', 'failedReason', 'failureReason', 'errors')
TEXT_FORMATS = ('x', 'threads', 'facebook', 'linkedin')
STORY_CHANNELS = ('instagram', 'facebook')
# This engine's YouTube drafts set no type and are Shorts (engine/run/maker.py draft_metadata); a type Buffer
# reports on read is not yet read live, so any other type is left unclassified rather than guessed.
YOUTUBE_SHORT_TYPES = ('', 'short', 'shorts')
RECHECK = ('Buffer or the platform explains or clears the spam flags; then one bounded check under Krish\'s approval, '
           'never a repeat attempt.')
CHANGES = ('verified', 'held', 'held_kept', 'unchanged')


def writes_live():
    """True once Krish signs decision 20 (engine/buffer_channels.py); False until then."""
    return buffer_channels.DECISION_20_SIGNED is not None


def _channel_by_id():
    return {cid: channel for channel, cid in buffer_channels.BUFFER_CHANNEL_ID.items()}


def channel_of(post):
    """This engine's channel key for a post, by its pinned Buffer channelId and service together, else None.
    Another venture's, a handed-off and an unknown channel are never this engine's to record."""
    pinned = _channel_by_id()
    channel = post.get('channel') if isinstance(post.get('channel'), dict) else {}
    cid = channel.get('id') or post.get('channelId')
    name = pinned.get(cid) if isinstance(cid, str) else None
    if name is None:
        return None
    service = channel.get('service') or post.get('channelService')
    if service is not None and service != CHANNELS[name][0]:
        return None
    return name


def format_of(channel, post):
    """The buffer.json format a post shows, or None when Buffer's data cannot say. Never 'meme'."""
    meta = post.get('metadata') if isinstance(post.get('metadata'), dict) else {}
    kind = meta.get('type').lower() if isinstance(meta.get('type'), str) else ''
    assets = [a for a in post.get('assets') or [] if isinstance(a, dict)]
    kinds = [a.get('type') for a in assets]
    if channel == 'substack-notes':
        return 'note'
    if kind == 'story':
        return 'story' if channel in STORY_CHANNELS else None
    if 'document' in kinds:
        return 'carousel' if channel == 'linkedin' and len(assets) == 1 else None
    videos, images = kinds.count('video'), kinds.count('image')
    if videos + images != len(assets) or (videos and images) or videos > 1:
        return None
    if videos:
        if channel == 'youtube':
            return 'short-video' if kind in YOUTUBE_SHORT_TYPES else None
        return 'short-video'
    if images > 1:
        return 'carousel'
    if images == 1:
        return 'single-image'
    return 'text' if channel in TEXT_FORMATS else None


def _error_text(post):
    out = []
    for key in ERROR_KEYS:
        value = post.get(key)
        items = value if isinstance(value, list) else [value]
        for item in items:
            if isinstance(item, str):
                out.append(item)
            elif isinstance(item, dict) and isinstance(item.get('message'), str):
                out.append(item['message'])
    return ' '.join(out)


def reasonless(errored):
    """How many errored posts carry no reason at all (no ERROR_KEYS field): for each, whether it was flagged as spam
    is unknown, never a no. On live reads today that is every one (POST_FIELDS selects no error field)."""
    return sum(1 for post in errored if isinstance(post, dict) and not any(k in post for k in ERROR_KEYS))


def spam_flagged(post):
    """True when an errored post's own reason names spam."""
    return post.get('status') == 'error' and bool(SPAM.search(_error_text(post)))


def _when(post, keys):
    for key in keys:
        if isinstance(post.get(key), str):
            try:
                return instant(post[key])
            except (TypeError, ValueError, AttributeError):
                return None
    return None


def history(sent, errored, now, days=WINDOW_DAYS):
    """{(channel, format): {'sent': newest (id, when) or None, 'spam': [(id, when), ...]}} over the window, with
    counts of what could not be placed: {'unclassified', 'foreign', 'imported', 'out_of_window'}."""
    now = instant(now)
    start = now - dt.timedelta(days=days)
    routes, counts = {}, dict.fromkeys(('unclassified', 'foreign', 'imported', 'out_of_window'), 0)

    def place(post, keys):
        channel = channel_of(post)
        if channel is None:
            counts['foreign'] += 1
            return None, None
        when = _when(post, keys)
        if when is None or not start <= when <= now:
            counts['out_of_window'] += 1
            return None, None
        fmt = format_of(channel, post)
        if fmt is None:
            counts['unclassified'] += 1
            return None, None
        return routes.setdefault((channel, fmt), {'sent': None, 'spam': []}), when

    for post in sent:
        if not isinstance(post, dict) or post.get('status') != 'sent' or not POST_ID.match(str(post.get('id'))):
            continue
        if post.get('via') == 'network':
            counts['imported'] += 1  # posted natively, not through Buffer: proves nothing about a Buffer route
            continue
        route, when = place(post, ('sentAt',))
        if route is not None and (route['sent'] is None or when > route['sent'][1]):
            route['sent'] = (post['id'], when)
    for post in errored:
        if not isinstance(post, dict) or not spam_flagged(post) or not POST_ID.match(str(post.get('id'))):
            continue
        route, when = place(post, ('erroredAt', 'updatedAt', 'dueAt'))
        if route is not None:
            route['spam'].append((post['id'], when))
    for route in routes.values():
        route['spam'].sort(key=lambda item: item[1])
    return routes, counts


def _operations(existing):
    have = set(existing or []) | {'publish'}
    return [op for op in OPERATIONS if op in have]


def post_ref(post_id):
    """A post as the public record keeps it: the first 16 hex characters of the sha256 of its Buffer id."""
    return hashlib.sha256(str(post_id).encode('utf-8')).hexdigest()[:16]


def refresh(record, routes, now, days=WINDOW_DAYS):
    """(new record, {code: count}, [(channel, format, code)]). Pure: record is not changed."""
    out = copy.deepcopy(record)
    day = today(now)
    counts = dict.fromkeys(CHANGES, 0)
    changed = []
    known = set()
    for cap in out['capabilities']:
        key = (cap['channel'], cap['format'])
        known.add(key)
        seen = routes.get(key)
        if seen and seen['spam']:
            if cap['status'] == 'held':
                counts['held_kept'] += 1
                continue
            dates = sorted({today(when) for _, when in seen['spam']})
            ids = [pid for pid, _ in seen['spam']]  # counted only: the record is public
            cap.update({
                'status': 'held',
                'held_since': day,
                'failure': (str(len(ids)) + ' spam flag' + ('' if len(ids) == 1 else 's') + ' from Buffer on this '
                            'route in the ' + str(days) + ' days to ' + day + ', on ' + ', '.join(dates) + '.'),
                'recheck_when': RECHECK,
                'evidence_ref': ('Buffer errored posts read by the capability refresh on ' + day + ': '
                                 + str(len(ids)) + ' flagged as spam, on ' + ', '.join(dates) + '.'),
            })
            cap.pop('evidence_post_sha256', None)
            counts['held'] += 1
            changed.append(key + ('held',))
        elif seen and seen['sent'] and cap['status'] == 'held':
            counts['held_kept'] += 1  # only Krish lifts a hold
        elif seen and seen['sent']:
            pid, when = seen['sent']
            sent_day = today(when)
            current = cap.get('verified_at')
            if (cap['status'] == 'verified' and current and cap.get('evidence_post_sha256')
                    and (dt.date.fromisoformat(sent_day) - dt.date.fromisoformat(current)).days < FRESH_DAYS):
                counts['unchanged'] += 1
                continue
            cap.update({'status': 'verified', 'verified_at': sent_day, 'evidence_post_sha256': post_ref(pid),
                        'verified_operations': _operations(cap.get('verified_operations')),
                        'evidence_ref': ('Buffer sent history: a post sent ' + sent_day + ', post_ref '
                                         + post_ref(pid) + ' (capability refresh of ' + day + ').')})
            counts['verified'] += 1
            changed.append(key + ('verified',))
        else:
            counts['unchanged'] += 1
    counts['unrecorded'] = len([k for k in routes if k not in known])
    return out, counts, changed


def read_buffer(client, now, days=WINDOW_DAYS):
    """(sent, errored) from Buffer, read-only: two listings from the window's start."""
    since = (instant(now) - dt.timedelta(days=days)).isoformat()
    sent = buffer_reads._posts(client.list_posts(status='sent', since=since))
    errored = buffer_reads._posts(client.list_posts(status='error', since=since))
    return sent, errored


def _line(read, counts, place):
    return ('capabilities: read ' + str(read[0]) + ' sent and ' + str(read[1]) + ' errored posts over '
            + str(WINDOW_DAYS) + ' days; ' + ', '.join(k + ' ' + str(counts[k]) for k in CHANGES + ('unrecorded',))
            + '; not placed: ' + ', '.join(k + ' ' + str(v) for k, v in place.items()))


def main(argv=None, buffer=None, out=print, root=ROOT, environ=None):
    parser = argparse.ArgumentParser(prog='growth.py run capabilities', description=__doc__.split('\n')[0])
    parser.add_argument('command', choices=(COMMAND,))
    parser.add_argument('--write', action='store_true', help='rewrite social/tools/buffer.json (only once decision 20 is signed)')
    parser.add_argument('--history', help='a JSON file {"sent": [...], "errored": [...]} read instead of Buffer')
    parser.add_argument('--now')
    args = parser.parse_args(argv)
    root = Path(root)
    now = instant(args.now) if args.now else instant()
    if args.history:
        data = read_json(args.history)
        sent, errored = list(data.get('sent') or []), list(data.get('errored') or [])
    else:
        client, note = buffer if buffer is not None else buffer_reads.buffer_client(environ)
        if client is None:
            out(note + ': capability record not refreshed')
            return 0
        try:
            sent, errored = read_buffer(client, now)
        except Exception as exc:  # an outside module: keep only its code or name, never its words
            code = getattr(exc, 'code', None)
            out('capabilities: Buffer could not be read ('
                + (code if isinstance(code, str) and code.isidentifier() else type(exc).__name__) + ')')
            return 1
    record = read_json(root / TOOL_FILE)
    routes, place = history(sent, errored, now)
    proposed, counts, changed = refresh(record, routes, now)
    out(_line((len(sent), len(errored)), counts, place))
    unread = reasonless(errored)
    if unread:
        out('capabilities: spam unknown on ' + str(unread) + ' errored post' + ('' if unread == 1 else 's')
            + ': Buffer gave no reason, so no route was held for spam on them')
    write_json(root / SCRATCH_FILE, proposed)
    if not changed:
        out('capabilities: nothing to change in ' + TOOL_FILE.as_posix())
        return 0
    if not writes_live():
        out('capabilities: off until Krish signs decision 20; proposal written to ' + SCRATCH_FILE.as_posix()
            + ', ' + TOOL_FILE.as_posix() + ' unchanged')
        return 0
    if not args.write:
        out('capabilities: dry run; proposal written to ' + SCRATCH_FILE.as_posix())
        return 0
    return _write(root, proposed, out)


def _write(root, proposed, out):
    from .. import social
    path = root / TOOL_FILE
    before = path.read_bytes()
    path.write_text(json.dumps(proposed, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    try:
        social.inventory(root)
    except ValueError as exc:
        path.write_bytes(before)
        out('capabilities: refreshed record refused by the social inventory (' + type(exc).__name__
            + '); ' + TOOL_FILE.as_posix() + ' put back')
        return 1
    out('capabilities: wrote ' + TOOL_FILE.as_posix())
    return 0


if __name__ == '__main__':
    sys.exit(main())
