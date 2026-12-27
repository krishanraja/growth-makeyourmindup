"""`growth.py run learn [--now TIME]`: last judged week's posts, judged by subscribers, for `mix learn`.

Ruling (Krish, 2026-11-12): the engine reads subscribers every week and judges posts by subscribers, not
engagement. The learn workflow (.github/workflows/learn.yml, Sundays 10:30 UTC, before next week's mix
plan is made that day) runs this, then `growth.py mix learn --verdicts`, and commits the learn file
lists/mix-learn/for-<next Monday>.json, which `growth.py mix plan` reads for that week (engine/mix.py).

The judged week is the latest New York week whose posts have all had their seven days: on a Sunday, the
week that ended a week ago. For each post this engine sent that week on its pinned Buffer channels:

1. its verdict by subscribers, exactly as the measure job gives it (measure_auto.subscriber_verdicts: the
   GA4 sign-ups on its own utm_content over its first seven days, from Control Center's web_analytics);
2. its concept, by its Buffer id in that week's derived index in Control Center (the maker's
   `growth-derived-index/1` records, autorelease.week_entries), and so its lane (mix.lane_of).

A post that is not in the index was not made from the week's mix, so it is counted and left out of the
lanes. Each such post is then matched to the judged week's board items (content-engine's GET
/api/board/<Monday>/pieces, its off-day items and its pieces) by its utm_content (route.item_content, or the bare
content_of(item), the rule Control Center binds on), and counted as a piece post, an off-day post or unjoined, with
verdict tallies by channel for every post. Those are counts beside the lanes: the mix moves only on lane verdicts.
The board read needs GROWTH_WRITEBACK_TOKEN; without it the board is 'absent' and every such post is unjoined.
Reads only: Buffer's sent posts, today's directive and Control Center's records. It writes one local
file under .scratch/learn/ and prints counts and codes only, never a word, URL, id or figure: this
repository and its Actions logs are public. Nothing here posts, sends, publishes or spends.
"""
import argparse
import datetime as dt
from pathlib import Path
import sys

from ..cc_loop import subscribers_block, web_analytics_block
from ..core import instant, ny_time, write_json
from .. import mix, route
from . import buffer_reads
from .ga4 import load_config, reserved_keys
from .measure import monday
from .measure_auto import VERDICTS, subscriber_verdicts

ROOT = Path(__file__).resolve().parents[2]
SCRATCH = Path('.scratch') / 'learn'


def weeks(now):
    """(judged Monday, plan Monday): the latest week whose every post has had its seven days, and the week
    whose plan the learning feeds (the next Monday)."""
    day = ny_time(now).date()
    judged = monday(day - dt.timedelta(days=13))
    return judged, monday(day) + dt.timedelta(days=7)


KINDS = ('mix_post', 'piece_post', 'offday_post', 'unjoined')


def board_items(listed):
    """{board item id: 'offday_post' or 'piece_post'} from the board's pieces read. Pure; {} for a board not read.

    An off-day item is its `item` (the id the maker routes on, maker.item_route); a piece is its day's `item`
    where the board gives one, else its piece_id. Nothing else is guessed."""
    items = {}
    if not isinstance(listed, dict):
        return items
    for row in listed.get('offdays') if isinstance(listed.get('offdays'), list) else []:
        if isinstance(row, dict) and isinstance(row.get('item'), str) and row['item']:
            items[row['item']] = 'offday_post'
    for entry in listed.get('days') if isinstance(listed.get('days'), list) else []:
        if not isinstance(entry, dict):
            continue
        item = entry.get('item') if isinstance(entry.get('item'), str) and entry['item'] else entry.get('piece_id')
        if isinstance(item, str) and item:
            items.setdefault(item, 'piece_post')
    return items


def item_kind(contents, channel, items):
    """The kind of the board item whose utm_content this post carries, or 'unjoined'. Pure."""
    carried = set(contents or ())
    for item, kind in items.items():
        wanted = set()
        for make in (lambda: route.item_content(item, channel), lambda: route.content_of(item)):
            try:
                wanted.add(make())
            except ValueError:
                pass
        if wanted & carried:
            return kind
    return 'unjoined'


def verdict_rows(posts, block, config, entries, judged, now, items=None, native=()):
    """The judged week's posts with their subscriber verdict and, where the index has it, their concept; a post
    the index does not have is matched to the board's items (board_items) by its utm_content."""
    end = judged + dt.timedelta(days=6)
    # A native post or another week's post can reuse a key. Neither gets a verdict here.
    week, others = [], list(native)
    for post in posts:
        if judged <= ny_time(post['sent_at']).date() <= end:
            week.append(post)
        else:
            others.append(post)
    results = subscriber_verdicts(week, now, block, config, reserved_keys(others))
    by_draft = {e['buffer_draft_id']: e for e in entries or []}
    rows = []
    for post in week:
        entry = by_draft.get(post['post_id'])
        result = results[post['post_id']]
        kind = 'mix_post' if entry else item_kind(result.get('utm_content'), post['channel'], items or {})
        rows.append({'post_id': post['post_id'], 'channel': post['channel'],
                     'concept_id': entry['concept_id'] if entry else None, 'verdict': result['verdict'],
                     'code': result['code'], 'kind': kind})
    return rows


def kinds_tally(rows, board_read):
    """Counts only, for the committed learn file: every post by kind, and every post's verdict by channel."""
    kinds = dict.fromkeys(KINDS, 0)
    channels = {}
    for row in rows:
        kinds[row['kind']] += 1
        tally = channels.setdefault(row['channel'], dict.fromkeys(VERDICTS, 0))
        tally[row['verdict']] += 1
    return {'board': board_read, 'kinds': kinds, 'verdicts_by_channel': channels}


def build(posts_read, directive, entries, now, root=ROOT, board=None):
    """The growth-learn-verdicts/1 document, or ValueError naming what could not be read.

    board is the judged week's pieces read: a dict, or a lower_snake code saying why it was not read ('absent'
    when no board key is set, the default)."""
    if 'error' in posts_read:
        raise ValueError('buffer_read_failed: ' + str(posts_read['error']))
    if 'note' in posts_read:
        raise ValueError('buffer_not_configured: ' + str(posts_read['note']))
    if entries is None:
        raise ValueError('derived_index_unreadable')
    judged, plan_week = weeks(now)
    board_read = 'read' if isinstance(board, dict) else board if isinstance(board, str) else 'absent'
    rows = verdict_rows(posts_read.get('posts') or [], web_analytics_block(directive), load_config(root), entries,
                        judged, now, board_items(board), posts_read.get('native') or [])
    channels = mix.load(root)['channels']
    mixed = [r for r in rows if r['concept_id'] is not None and r['channel'] in channels]
    return {'schema': mix.VERDICTS_SCHEMA, 'basis': 'subscribers', 'for_week_of': plan_week.isoformat(),
            'judged_week_of': judged.isoformat(), 'made_at': instant(now).isoformat(), 'rows': mixed,
            'counts': {'posts_in_week': len(rows), 'from_the_mix': len(mixed),
                       'not_from_the_mix': len(rows) - len(mixed), **kinds_tally(rows, board_read)},
            'subscribers_by_source': by_source_tally(directive, judged),
            'local_only': True}


def by_source_tally(directive, judged):
    """Beside the lane verdicts: which sources brought new subscribers, as Control Center counts them from
    Substack's notices (cc_loop.subscribers_block, audit 2026-11-14, I-09). Its own week (the block's week_of),
    said beside the judged week so they are never read as one; 'absent' when it is not served. Kept in this local
    file only: `mix learn` reads lanes and channels, so no weight moves on a source's count until Krish rules."""
    block = subscribers_block(directive)
    if block is None:
        return {'read': 'absent'}
    return {'read': 'served', 'week_of': block['week_of'], 'judged_week_of': judged.isoformat(),
            'same_week': block['week_of'] == judged.isoformat(), 'by_source': block['by_source'],
            'total': block['total'], 'organic': block['organic'], 'unclassified_n': block['unclassified_n']}


def read_entries(cc, judged):
    from .autorelease import week_entries
    holds = {}
    entries = week_entries(cc, judged.isoformat(), holds)
    return entries, holds


def read_board(board, judged):
    """The judged week's pieces read from content-engine's board, or a code: 'absent' with no board key."""
    from .board_tick import BoardError, board_from_env
    client = board_from_env() if board is None else board
    if client is False or client is None:
        return 'absent'
    try:
        listed = client.pieces(judged.isoformat())
    except BoardError as error:
        return error.code
    except (AttributeError, TypeError):
        return 'board_bad_response'
    return listed if isinstance(listed, dict) else 'board_bad_response'


def main(argv=None, buffer=None, make_client=None, out=print, root=ROOT, environ=None, board=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(prog='growth.py run learn', description=__doc__.split('\n')[0])
    parser.add_argument('--now'); parser.add_argument('--out')
    args = parser.parse_args(argv[1:] if argv and argv[0] == 'learn' else argv)
    now = instant(args.now)
    judged, plan_week = weeks(now)
    root = Path(root)
    client, note = buffer if buffer is not None else buffer_reads.buffer_client(environ)
    if client is None:
        posts_read = {'note': note}
    else:
        start = dt.datetime.combine(judged, dt.time(0), ny_time(now).tzinfo)
        try:
            posts_read = buffer_reads.sent_posts(client, start - dt.timedelta(days=1), now)
        except Exception as exc:  # an outside module: keep only its name or code, never its words
            code = getattr(exc, 'code', None)
            posts_read = {'error': code if isinstance(code, str) and code.isidentifier() else type(exc).__name__}
    if make_client is None:
        import growth
        make_client = growth.engine_client
    try:
        cc = make_client()
    except ValueError:  # its message names where the key goes; the log names the code only
        out('learn: not written; engine_key_missing')
        return 1
    try:
        directive = cc.directive()
        entries, holds = read_entries(cc, judged)
        doc = build(posts_read, directive, entries, now, root, read_board(board, judged))
    except Exception as exc:  # the log stays counts and codes: a code or a class name, never a message body
        code = getattr(exc, 'code', None)
        head = str(exc).split(':')[0] if isinstance(exc, ValueError) else ''
        why = (code if isinstance(code, str) and code.isidentifier()
               else head if head.isidentifier() and head.islower() else type(exc).__name__)
        out('learn: not written; ' + why)
        return 1
    path = Path(args.out) if args.out else root / SCRATCH / ('verdicts-for-' + doc['for_week_of'] + '.json')
    write_json(path, doc)
    tally = dict.fromkeys(VERDICTS, 0)
    for row in doc['rows']:
        tally[row['verdict']] += 1
    out('learn: week of ' + doc['judged_week_of'] + ' for the plan of ' + doc['for_week_of'] + '; '
        + str(doc['counts']['posts_in_week']) + ' posts, ' + str(doc['counts']['from_the_mix'])
        + ' from the mix; by sign-up signals ' + ' '.join(k + '=' + str(v) for k, v in tally.items())
        + ('; index holds ' + ','.join(sorted(holds)) if holds else '')
        + '; subscribers by source ' + doc['subscribers_by_source']['read']
        + '; board ' + doc['counts']['board'] + ' ' + ' '.join(k + '=' + str(v) for k, v in doc['counts']['kinds'].items()))
    out('written locally to ' + str(path.relative_to(root) if path.is_relative_to(root) else path)
        + '; next: growth.py mix learn --verdicts')
    return 0


if __name__ == '__main__':
    sys.exit(main())
