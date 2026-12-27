"""`growth.py run weekplan`: next week's mix plan, built from content-engine's weekly package by code with no model.

Ruling (Krish, 2026-12-26): build "the full plan for everything, all of it" (docs/GET-GOING.md, Y1b). No job had built a
plan since 29 October 2026, so week after week there was nothing for him to approve. This lane runs in GitHub Actions
(.github/workflows/mix-plan.yml) three times:

- on Sunday, after the learn job, it reads next week's package from content-engine's board (GET
  /api/board/<Monday>/week-package, with the key the board tick already uses), lays the week out with engine/mix.py,
  exactly as `growth.py mix plan` does, and hands it to the handoff that already carries every plan
  (engine/run/handoff.py), which proposes it to Krish. His yes stays his. With no package and no plan in Control Center
  it posts one hold naming content-engine and fails, so GitHub emails him before the week starts instead of after;
- on Monday, after his press on the board (--again), it reads the same week once more. A fuller package becomes the
  plan's next version and the same one changes nothing. Finding none is no failure then: Sunday already said so;
- woken with a package (repository_dispatch `growth-week-package`), it builds that one.

A 404 from the board means there is no package. Every other refusal means the board could not be read: it is tried again
(READ_WAITS), then fails under its own code, and is never told as "no package".

A package with no finished asset gets the same hold: a plan of nothing ready is nothing for him to approve. The hold is
the week's one missing-plan notice (engine/run/maker.py no_plan_run_id), so the maker does not say it a second time.

The package (`growth-week-package/1`) holds only what the planner and the handoff already take, under their own names:
  schema, week_of (the Monday), ideas (growth.py mix plan --ideas), mocks ({concept_id: {claim, mock_sha256,
  style_card?, day?}}, --mocks), and optionally mock_files, mock_covers, mock_captions and mock_choices (the handoff's own fields).
GitHub carries at most 65,535 characters in one wake, and a full week with its captions is larger. So the wake may hold
{schema, week_of, package: {url, sha256}} instead: a direct link to the same package as a JSON file. It is read as the
piece manifest is (https, no key sent), refused over MAX_PACKAGE_BYTES or if its bytes are not that sha256, and then
checked exactly as a package that came whole.
Nothing here writes a caption, makes an asset, chooses a source or fills a gap. content-engine's switch is off, so no real
package has come yet: the only one so far is the synthetic one in tests/test_run_weekplan.py.

This repository is public: the log is one JSON object of counts and codes, never a word, a link or an id.
"""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import sys
import time

from .. import backlog, intensity
from .. import mix as mix_rules
from ..cc_loop import STATE_DIR, revision
from ..control_center import ProtocolError, build_report
from ..core import http_url, instant, ny_time, write_json
from . import autorelease, board_tick, buffer_api, cc_records, handoff
from .buffer_api import BufferError
from .maker import Held, no_plan_run_id, placement_files

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = 'growth-week-package/1'
REQUIRED = frozenset({'schema', 'week_of', 'ideas', 'mocks'})
OPTIONAL = frozenset({'mock_files', 'mock_covers', 'mock_captions', 'mock_choices'})
MOCK_KEYS = frozenset({'claim', 'mock_sha256', 'style_card', 'day'})
MAX_IDEAS = 200
BY_LINK, LINK_KEYS = frozenset({'schema', 'week_of', 'package'}), frozenset({'url', 'sha256'})
MAX_PACKAGE_BYTES = 2 * 1024 * 1024  # a full week with captions is about 0.1 MB
# Why a week has no plan, in words for the one hold.
WHY = {'no_package': 'content-engine has not sent its weekly package',
       'week_package_off': "content-engine's weekly package is switched off",
       'week_package_not_found': "content-engine's weekly package holds no approved idea it can list",
       'no_finished_assets': "content-engine's weekly package holds no finished asset, so there is nothing to approve"}
# What happens next, by code. week_package_not_found is given both when Krish has approved no idea of the week and when
# none he approved can be listed, so the notice names both (content-engine docs/GROWTH-HANDOFF.md).
NEXT = {'week_package_off': "It turns on with Krish's own words to a content-engine session.",
        'week_package_not_found': 'If Krish has approved no idea for this week on the content board, approving some is the'
                                  ' step that is missing. If he has, content-engine finds out why none can be listed.'}
# The board's own 404 codes for "there is no package"; any other answer is a failed read (content-engine
# docs/GROWTH-HANDOFF.md, "The weekly package").
NO_PACKAGE_CODES = ('week_package_off', 'week_package_not_found')
READ_WAITS = (15, 60)  # seconds before the second and the third try


class PackageRejected(ValueError):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def next_monday(now):
    """The Monday after the New York day that holds now: on Sunday it is tomorrow, on Monday it is a week away."""
    day = ny_time(now).date()
    return day + dt.timedelta(days=7 - day.weekday())


def this_monday(now):
    """The Monday of the New York week that holds now: the Monday read, even when GitHub starts it late."""
    day = ny_time(now).date()
    return day - dt.timedelta(days=day.weekday())


def board_package(board, week_of, sleep=time.sleep):
    """(package, None), or (None, code) when content-engine says there is none. Raises BoardError when the board could
    not be read: a busy or unreachable board is tried again, a refused key is not."""
    for wait in READ_WAITS + (None,):
        try:
            return board.week_package(week_of), None
        except board_tick.BoardError as error:
            if error.status == 404 and error.code in NO_PACKAGE_CODES:
                return None, error.code
            if wait is None or not (error.status is None or error.status in (429, 503)):
                raise
        sleep(wait)


def fetched(value, fetch_bytes=None):
    """The package itself: value as it came, or the file its link names, once its bytes match the sha256 in the wake."""
    if not isinstance(value, dict) or 'package' not in value:
        return value
    ref = value['package']
    if value.get('schema') != SCHEMA:
        raise PackageRejected('package_schema')
    if set(value) != BY_LINK or not isinstance(ref, dict) or set(ref) != LINK_KEYS:
        raise PackageRejected('package_fields')
    if not (isinstance(ref['url'], str) and ref['url'].startswith('https://') and http_url(ref['url'])):
        raise PackageRejected('package_url')
    if not isinstance(ref['sha256'], str) or not handoff.HEX64.match(ref['sha256']):
        raise PackageRejected('package_sha256')
    try:
        data = (fetch_bytes or buffer_api.download_bytes)(ref['url'], cap=MAX_PACKAGE_BYTES)
    except BufferError as error:
        raise PackageRejected('package_too_large' if error.code == 'asset_too_large' else 'package_unreadable') from None
    except Exception:  # an error this code does not know can quote the address, and the log is public
        raise PackageRejected('package_unreadable') from None
    if hashlib.sha256(data).hexdigest() != ref['sha256']:
        raise PackageRejected('package_sha256_mismatch')
    try:
        inner = json.loads(data.decode('utf-8'))
    except (UnicodeDecodeError, ValueError, RecursionError):
        raise PackageRejected('package_unreadable') from None
    if not isinstance(inner, dict) or inner.get('week_of') != value['week_of']:
        raise PackageRejected('package_week_of')
    return inner


def placements_that_fit(package, root=ROOT):
    """{concept_id: {channel: format}}: where each finished concept can go, by the maker's own rule for the files a format
    carries (maker.placement_files), and only where content-engine wrote its caption. A video is a file with a cover time
    in mock_covers, which every video has (F133); every other file is a picture. Pure."""
    covers, captions, lanes = package.get('mock_covers') or {}, package.get('mock_captions') or {}, mix_rules.load(root)['lanes']
    out = {}
    for name, lane in lanes.items():
        head = 'carousel-' if lane['source'] == 'backlog' else mix_rules._slug(name.replace('_', '-')) + '-'
        for cid, mock in package['mocks'].items():
            if not cid.startswith(head) or not mock['mock_sha256']:
                continue
            files, said, row = [(sha, 'mp4' if sha in covers else 'png') for sha in mock['mock_sha256']], captions.get(cid), {}
            for channel in lane['placements']:
                for fmt in mix_rules.lane_formats(lane, channel):
                    if isinstance(said, dict) and not {channel, channel + ':' + fmt} & set(said):
                        continue
                    try:
                        placement_files(files, fmt, channel)
                    except Held:
                        continue
                    row[channel] = fmt
                    break
            out[cid] = row
    return out


def check_package(value):
    """The package's closed shape. The planner and the handoff check every idea, hash, file and caption themselves."""
    if not isinstance(value, dict) or value.get('schema') != SCHEMA:
        raise PackageRejected('package_schema')
    if REQUIRED - set(value) or set(value) - REQUIRED - OPTIONAL:
        raise PackageRejected('package_fields')
    try:
        mix_rules.week_days(value['week_of'])
    except (ValueError, TypeError):
        raise PackageRejected('package_week_of') from None
    if not isinstance(value['ideas'], list) or len(value['ideas']) > MAX_IDEAS \
            or not all(isinstance(i, dict) for i in value['ideas']):
        raise PackageRejected('package_ideas')
    if not isinstance(value['mocks'], dict) or not all(
            isinstance(m, dict) and not set(m) - MOCK_KEYS and isinstance(m.get('mock_sha256'), list)
            and m.get('day', 'mon') in mix_rules.ON_DAYS
            for m in value['mocks'].values()):
        raise PackageRejected('package_mocks')
    if not all(isinstance(value.get(key, {}), dict) for key in OPTIONAL):
        raise PackageRejected('package_maps')
    return value


def payload_of(mix, package):
    """The growth-mix-plan payload: the plan's own fields, with the files, covers and captions of the concepts that made
    it into the plan. A finished asset the planner placed nowhere is counted, never sent as if it were in the week."""
    body = {key: mix[key] for key in handoff.MIX_KEYS}
    body['concepts'] = [{key: c[key] for key in handoff.MIX_CONCEPT_KEYS | {'ready', 'text_only', 'concept_sha256'}}
                        for c in mix['concepts']]
    ids = {c['concept_id'] for c in mix['concepts']}
    hashes = {h for c in mix['concepts'] for h in c['mock_sha256']}
    files = {h: f for h, f in (package.get('mock_files') or {}).items() if h in hashes}
    covers = {h: ms for h, ms in (package.get('mock_covers') or {}).items() if h in files}
    captions = {cid: words for cid, words in (package.get('mock_captions') or {}).items() if cid in ids}
    choices = {cid: why for cid, why in (package.get('mock_choices') or {}).items() if cid in ids}
    for key, value in (('mock_files', files), ('mock_covers', covers), ('mock_captions', captions),
                       ('mock_choices', choices)):
        if value:
            body[key] = value
    return body


def missing_report(monday, code, now, root):
    """The week's one missing-plan notice, naming content-engine and the step that is missing (NEXT). Never an ask."""
    label = autorelease._week_label(monday.isoformat())
    return build_report(no_plan_run_id(label), 'live', now, revision(root), now, 'held', cc_records.objectives(),
                        [{'line': 'No mix plan was built for ' + label + ': ' + WHY[code]},
                         {'line': 'Posted, sent, published and spent nothing'}], [], [],
                        [{'reason': 'No mix plan was built for this week',
                          'detail': label + ' (from ' + monday.isoformat() + '): waiting on content-engine. ' + WHY[code]
                          + '. When the package arrives this job builds the plan. '
                          + NEXT.get(code, 'Krish has nothing to press.')}])


def weekplan(package=None, cc=None, now=None, deliver=False, root=None, inventory=None, fetch=None, out_path=None,
             fetch_bytes=None, board=None, again=False, sleep=time.sleep):
    """Returns (summary, exit_code). package None reads the board's: next week's, or this week's with again (the Monday
    read). With no board it only checks that the week has a plan. summary holds counts and codes only."""
    now = instant(now)
    root = Path(root or ROOT)
    summary = {'lane': 'L0', 'command': 'weekplan', 'deliver': bool(deliver), 'package': package is not None,
               'week': None, 'plan': None, 'concepts': {}, 'handoff': None, 'error': None}
    try:
        monday = this_monday(now) if again else next_monday(now)
        why = 'no_package'
        if package is None and board is not None:
            package, code = board_package(board, monday.isoformat(), sleep)
            why = summary['board'] = code or 'read'
            if package is not None and check_package(package)['week_of'] != monday.isoformat():
                raise PackageRejected('package_week_of')
            summary['package'] = package is not None
        elif package is not None:
            package = check_package(fetched(package, fetch_bytes))
            monday = dt.date.fromisoformat(package['week_of'])
        week_of = monday.isoformat()
        label = summary['week'] = autorelease._week_label(week_of)
        if package is None:
            return _missing(summary, why, monday, cc, now, deliver, root, again)
        if inventory is None:
            inventory, _ = backlog.for_runner(root, now)
            if inventory is None:
                raise PackageRejected('backlog_unreadable')
        learned, _ = mix_rules.learned_for(week_of, root)
        mix = mix_rules.plan(inventory, week_of, package['ideas'], package['mocks'], learned, root,
                             intensity.state(root)['urgency'], placements_that_fit(package, root))
        ready = sum(1 for c in mix['concepts'] if c['ready'])
        placed = {c['concept_id'] for c in mix['concepts']}
        summary['concepts'] = {'ready': ready, 'not_ready': len(mix['concepts']) - ready,
                               'refused': len(mix['refused_ideas']), 'open_slots': len(mix['shortfalls']),
                               'not_placed': len(set(package['mocks']) - placed)}
        if not ready:
            return _missing(summary, 'no_finished_assets', monday, cc, now, deliver, root, again)
        body = payload_of(mix, package)
        path = Path(out_path) if out_path else root / STATE_DIR / 'weekplan.json'
        write_json(path, body)
        result, code = handoff.handoff(handoff.MIX_PLAN, body, cc, None, now, deliver, fetch, root)
        summary['handoff'] = {key: result[key] for key in ('error', 'holds', 'loud', 'proposals', 'reports')}
        summary['plan'] = 'handed_off' if deliver else 'built'
        if code or not result['proposals'].get('plan'):
            # The handoff can finish cleanly with the plan itself held (mix_plan_part_over_cap): that is no plan.
            summary['plan'], summary['error'] = 'refused', result['error'] or 'handoff_proposed_nothing'
    except PackageRejected as error:
        summary['error'] = error.code
    except board_tick.BoardError as error:
        summary['error'] = error.code
    except ProtocolError as error:
        summary['error'] = 'control_center_' + error.code
    except Exception:
        # Never the exception's own words, whatever it is: they can carry the package's, and a traceback prints them.
        summary['error'] = 'plan_not_built'
    return _finish(summary)


def _missing(summary, code, monday, cc, now, deliver, root, again=False):
    if cc is not None and cc_records.read_report(cc, cc_records.version_run_id(summary['week'], 1)) is not None:
        summary['plan'] = 'already_reported'  # an earlier plan stands, so the week is not without one
        return _finish(summary)
    summary['plan'] = 'missing'
    if again:
        return _finish(summary)  # Sunday's read, or the maker, tells it; Monday never says it twice
    summary['error'] = code
    if cc is not None and cc_records.read_report(cc, no_plan_run_id(summary['week'])) is not None:
        summary['notice'] = 'already_told'
    elif deliver:
        posted = cc.post_report(missing_report(monday, code, now, root))
        summary['notice'] = 'told' if posted['accepted'] else 'already_told'
    else:
        summary['notice'] = 'would_tell'
    return _finish(summary)


def _finish(summary):
    summary['exit'] = 1 if summary['error'] else 0
    return summary, summary['exit']


def main(argv=None, make_cc=None, out=print, root=None, inventory=None, fetch=None, make_board=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ['weekplan']:
        argv = argv[1:]
    parser = argparse.ArgumentParser(prog='growth.py run weekplan', description=__doc__.split('\n')[0])
    parser.add_argument('--package', help="a file holding content-engine's package; without it, the board's own")
    parser.add_argument('--again', action='store_true', help="the Monday read: this week's package once more")
    parser.add_argument('--deliver', action='store_true', help='report to Control Center; without it, a dry run')
    parser.add_argument('--now', help='a fixed clock, for tests')
    parser.add_argument('--out', help='where the payload goes; default .scratch/cc/weekplan.json')
    args = parser.parse_args(argv)
    package, cc, board, failed = None, None, None, None
    try:
        if args.package:
            package = handoff.load_payload(args.package)
            if package is None:
                raise handoff.PayloadRejected('payload_unreadable')
        else:
            board = (make_board or board_tick.board_from_env)()
        if args.deliver:
            cc = (make_cc or autorelease._cc_client)()
    except handoff.PayloadRejected as error:
        failed = 'package_' + error.code
    except ProtocolError as error:
        failed = 'control_center_' + error.code
    if failed:
        summary, code = {'lane': 'L0', 'command': 'weekplan', 'deliver': args.deliver, 'error': failed, 'exit': 1}, 1
    else:
        summary, code = weekplan(package, cc, args.now, args.deliver, root, inventory, fetch, args.out,
                                 board=board, again=args.again)
    out(json.dumps(summary, sort_keys=True))
    return code


if __name__ == '__main__':
    sys.exit(main())
