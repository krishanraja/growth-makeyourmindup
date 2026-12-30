"""`growth.py run edition readiness`: the four things that must hold before Brain Food may be scheduled.

Brain Food goes to every subscriber on Saturday at 08:00 New York, only on Krish's Approve for send
(`jobs/edition.md`). Before that press can do anything, four preconditions must hold. This command lists them for
one Saturday, each as ready, not ready or unknown, with the one thing that closes it:

1. banner: the Substack email banner is the masthead of the look that is live (`docs/V5-REBRAND.md` section 5:
   nothing sends until Krish says the Substack branding is finished). Read from a browser read-back record of Substack's email settings, never assumed.
2. branding line: section 5 of `docs/V5-REBRAND.md` carries the dated line, in Krish's words, that the Substack
   branding is finished (the gate part B of `jobs/edition.md` reads).
3. lanes: the edition job is switched on. `lanes.json` no longer holds it `off-until-krish`, and the three edition
   automations are in `automations.json`.
4. card: the Saturday card on the week's board shows exactly the package saved for this edition (its sha256 equals
   the sha256 of the saved `edition.draft.json` bytes), and any draft already built was built from it.

Missing evidence is never a pass: a record that cannot be read is unknown, and unknown is not ready. The press itself
is reported on its own line and is not a precondition: it is Krish's, and part B of `jobs/edition.md` reads it.

Offline by default. `--live` makes one GET of the Saturday card (`GET /api/board/<Monday>/edition`, Growth's key in
GROWTH_WRITEBACK_TOKEN); nothing here writes, sends, schedules or changes a setting. Output carries dates, codes and
hashes only: this repository is public.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

from ..core import instant, ny_time

ROOT = Path(__file__).resolve().parents[2]
CHECKS = ('banner', 'branding_line', 'lanes', 'card')
LABELS = {
    'banner': 'the live Substack banner',
    'branding_line': 'the dated section 5 line',
    'lanes': "the edition job's lanes.json status",
    'card': "the Saturday card's package sha256",
}
EDITION_JOB = 'jobs/edition.md'
EDITION_AUTOMATIONS = ('Growth: edition draft', 'Growth: edition schedule', 'Growth: edition read-back')
REBRAND = 'docs/V5-REBRAND.md'
SECTION_5 = re.compile(r'^## 5\.')
# The one form of the branding line (READINESS_DOC): a session writes it only on Krish's typed words.
BRANDING_LINE = re.compile(r'^- \*\*Substack branding is finished:\*\* Krish, (\d{4}-\d{2}-\d{2}): "([^"]*\S[^"]*)"\s*$')
BANNER_SCHEMA = 'edition-banner-read/1'
BANNER_HOST = 'home.makeyourmindup.ai'
BANNER_MAX_AGE = dt.timedelta(days=7)
PACKAGE_SCHEMA = 'content-engine-edition/2'
HEX64 = re.compile(r'^[0-9a-f]{64}$')
SCRATCH = Path('.scratch') / 'edition'
TOKEN_ENV = 'GROWTH_WRITEBACK_TOKEN'
# Where the four checks and how to gather each one's evidence are written down.
READINESS_DOC = 'jobs/edition.md, "Readiness"'

FIX = {
    'no_banner_read': 'A browser session reads Substack Settings, Emails, the email header, and saves the read '
                      'record (' + READINESS_DOC + ', check 1). Krish sets the banner himself.',
    'banner_read_unreadable': 'The banner read record is not valid JSON of schema ' + BANNER_SCHEMA + '; read it again.',
    'banner_read_stale': 'The banner was read more than 7 days before this edition; read it again.',
    'banner_read_in_future': 'The banner read is dated after now; read it again.',
    'banner_read_wrong_page': 'The banner read is not from the publication\'s own Substack settings on '
                              + BANNER_HOST + '; read it again there.',
    'banner_not_compared': 'The read does not say what it compared the header against; compare it with '
                           'site/email-banner.png in makeyourmindup\'s brand kit and read it again.',
    'banner_not_live_look': 'The email header is not the live masthead. Krish uploads the masthead in Substack, '
                     'then a session reads it again.',
    'no_rebrand_doc': REBRAND + ' is missing.',
    'no_section_5': REBRAND + ' has no section 5.',
    'no_branding_line': 'No dated line in ' + REBRAND + ' section 5. When Krish says the Substack branding is finished, '
                        'a session adds it in his exact words (' + READINESS_DOC + ', check 2).',
    'branding_line_bad_date': 'The branding line\'s date is not a real date; fix it to the day Krish said it.',
    'branding_line_future': 'The branding line is dated after today or after the edition; fix the date.',
    'branding_line_twice': 'Section 5 holds more than one branding line; keep the one with his words.',
    'no_lanes': 'lanes.json or automations.json cannot be read.',
    'no_edition_lane': 'lanes.json names no automation for ' + EDITION_JOB + '.',
    'off_until_krish': 'The edition job is off-until-krish. The three edition automations wait in the pull request '
                       'labelled keep: Krish merges it, then a Codex session creates them on the worker.',
    'automations_incomplete': 'automations.json lacks one of the three edition automations; merge the keep pull '
                              'request whole.',
    'no_package': 'No edition.draft.json saved for this Saturday. Part A of jobs/edition.md saves it once '
                  'content-engine has written it.',
    'package_unreadable': 'The saved package is not valid JSON; save its exact bytes again.',
    'package_wrong_schema': 'The saved package is not ' + PACKAGE_SCHEMA + '; content-engine writes it again.',
    'package_wrong_date': 'The saved package is for another Saturday; save this week\'s.',
    'card_unread': 'The Saturday card was not read. Save GET /api/board/<Monday>/edition to a file and pass '
                   '--item, or pass --live where Growth\'s key is set.',
    'card_unreadable': 'The Saturday card read is not a JSON object with a sha256; read it again.',
    'card_wrong_date': 'The card read is for another Saturday; read this week\'s.',
    'card_shows_another_package': 'The Saturday card shows another package than the one saved. Save the package '
                                  'the card shows, and build the draft from it (part A again).',
    'draft_from_another_package': 'The draft was built from another package (record.json); run part A again '
                                  'from the saved package.',
    'record_unreadable': "Part A's record.json cannot be read or does not name the package its draft was built "
                         'from (package_sha256); run part A again from the saved package.',
    'board_not_configured': 'GROWTH_WRITEBACK_TOKEN is not set here; use --item with a saved read.',
}


def coming_saturday(now=None):
    """The edition date: this Saturday in New York, today when today is Saturday."""
    today = ny_time(now).date()
    return today + dt.timedelta(days=(5 - today.weekday()) % 7)


def monday_of(saturday):
    return saturday - dt.timedelta(days=5)


def _result(check, status, code=None, detail=None):
    row = {'check': check, 'label': LABELS[check], 'status': status, 'code': code}
    if code:
        row['fix'] = FIX.get(code, 'The read failed (' + code + '); read it again.')
    if detail:
        row['detail'] = detail
    return row


def _read_json(path):
    """(value, error): error is 'missing' or 'unreadable'."""
    path = Path(path)
    if not path.is_file():
        return None, 'missing'
    try:
        return json.loads(path.read_text(encoding='utf-8-sig')), None
    except (ValueError, OSError, UnicodeDecodeError):
        return None, 'unreadable'


def banner_check(record, edition, now):
    """Check 1. `record` is the browser read of Substack's email header, or None when there is none."""
    if record is None:
        return _result('banner', 'unknown', 'no_banner_read')
    if not isinstance(record, dict) or record.get('schema') != BANNER_SCHEMA:
        return _result('banner', 'unknown', 'banner_read_unreadable')
    try:
        read_at = instant(record.get('read_at'))
    except (ValueError, TypeError):
        return _result('banner', 'unknown', 'banner_read_unreadable')
    page = record.get('page')
    parts = urlsplit(page) if isinstance(page, str) else None
    if not parts or parts.scheme != 'https' or parts.hostname != BANNER_HOST:
        return _result('banner', 'unknown', 'banner_read_wrong_page')
    if read_at > instant(now):
        return _result('banner', 'unknown', 'banner_read_in_future')
    send_at = send_instant(edition)
    if read_at < send_at - BANNER_MAX_AGE:
        return _result('banner', 'unknown', 'banner_read_stale', 'read ' + read_at.date().isoformat())
    compared = record.get('compared_with')
    if not isinstance(compared, str) or not compared.strip():
        return _result('banner', 'unknown', 'banner_not_compared')
    if record.get('header_is_live_masthead') is not True:
        return _result('banner', 'not_ready', 'banner_not_live_look', 'read ' + read_at.date().isoformat())
    return _result('banner', 'ready', None, 'read ' + read_at.date().isoformat())


def send_instant(edition):
    """08:00 New York on the edition's Saturday, as a UTC instant."""
    try:
        from zoneinfo import ZoneInfo
        return dt.datetime(edition.year, edition.month, edition.day, 8, tzinfo=ZoneInfo('America/New_York'))
    except Exception:  # no tz database: New York is UTC-5 in winter, UTC-4 in summer, within an hour either way
        return dt.datetime(edition.year, edition.month, edition.day, 13, tzinfo=dt.timezone.utc)


def section_5(text):
    """The lines of section 5 outside fenced code blocks, or None when the document has no section 5.

    A line inside a ``` fence is an example (the form documented for a session), never the line itself.
    """
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if SECTION_5.match(line)), None)
    if start is None:
        return None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith('## ')), len(lines))
    kept, fenced = [], False
    for line in lines[start + 1:end]:
        if line.lstrip().startswith('```'):
            fenced = not fenced
            continue
        if not fenced:
            kept.append(line)
    return kept


def branding_line_check(text, edition, now):
    """Check 2. `text` is docs/V5-REBRAND.md, or None when it is missing."""
    if text is None:
        return _result('branding_line', 'not_ready', 'no_rebrand_doc')
    lines = section_5(text)
    if lines is None:
        return _result('branding_line', 'not_ready', 'no_section_5')
    found = [m for m in (BRANDING_LINE.match(line) for line in lines) if m]
    if not found:
        return _result('branding_line', 'not_ready', 'no_branding_line')
    if len(found) > 1:
        return _result('branding_line', 'not_ready', 'branding_line_twice')
    try:
        said = dt.date.fromisoformat(found[0].group(1))
    except ValueError:
        return _result('branding_line', 'not_ready', 'branding_line_bad_date')
    if said > ny_time(now).date() or said > edition:
        return _result('branding_line', 'not_ready', 'branding_line_future', 'dated ' + said.isoformat())
    return _result('branding_line', 'ready', None, 'dated ' + said.isoformat())


def lanes_check(lanes, automations):
    """Check 3. `lanes` and `automations` are the two files' contents, or None when either cannot be read."""
    if not isinstance(lanes, dict) or not isinstance(automations, dict):
        return _result('lanes', 'unknown', 'no_lanes')
    entries = [a for a in lanes.get('automations') or [] if isinstance(a, dict) and EDITION_JOB in (a.get('jobs') or [])]
    if not entries:
        return _result('lanes', 'not_ready', 'no_edition_lane')
    if any(a.get('source') == 'worker' or a.get('status') == 'off-until-krish' for a in entries):
        return _result('lanes', 'not_ready', 'off_until_krish', 'status off-until-krish')
    names = {a.get('name') for a in automations.get('automations') or [] if isinstance(a, dict)}
    listed = {a.get('name') for a in lanes.get('automations') or [] if isinstance(a, dict)}
    if not all(n in names and n in listed for n in EDITION_AUTOMATIONS):
        return _result('lanes', 'not_ready', 'automations_incomplete')
    # The files say the job is on; whether the worker has created the three tasks is not read here.
    return _result('lanes', 'ready', None, 'the three edition automations are listed in the files, '
                   'not read from the worker')


def press_line(item, sha):
    """Krish's press on the card, reported beside the four checks and never counted as one."""
    if not isinstance(item, dict):
        return 'unread'
    state = item.get('state')
    if state == 'approved' and sha and item.get('approved_sha256') == sha and item.get('sha256') == sha:
        return 'approved for this package'
    if state == 'approved':
        return 'approved for another package'
    if state == 'waiting':
        return 'waiting for Approve for send'
    return 'changed since his press' if state == 'changed' else 'unread'


def card_item(value):
    """The edition item from a read of GET /api/board/<Monday>/edition or the board view's days.sat.edition."""
    if isinstance(value, dict) and isinstance(value.get('edition'), dict):
        return value['edition']
    days = value.get('days') if isinstance(value, dict) else None
    if isinstance(days, dict) and isinstance(days.get('sat'), dict) and isinstance(days['sat'].get('edition'), dict):
        return days['sat']['edition']
    return value


def card_check(package_bytes, item, edition, record=None, item_error=None):
    """Check 4. `package_bytes` are the saved edition.draft.json bytes or None; `item` the card read or None."""
    if package_bytes is None:
        return _result('card', 'unknown', 'no_package'), None
    sha = hashlib.sha256(package_bytes).hexdigest()
    try:
        package = json.loads(package_bytes.decode('utf-8-sig'))
    except (ValueError, UnicodeDecodeError):
        return _result('card', 'unknown', 'package_unreadable'), sha
    if not isinstance(package, dict) or package.get('schema') != PACKAGE_SCHEMA:
        return _result('card', 'not_ready', 'package_wrong_schema'), sha
    if package.get('edition_date') != edition.isoformat():
        return _result('card', 'not_ready', 'package_wrong_date'), sha
    if item is None:
        return _result('card', 'unknown', item_error or 'card_unread', 'package ' + sha), sha
    item = card_item(item)
    if not isinstance(item, dict) or not isinstance(item.get('sha256'), str) or not HEX64.match(item['sha256']):
        return _result('card', 'unknown', 'card_unreadable', 'package ' + sha), sha
    for key in ('edition_date', 'date'):
        if isinstance(item.get(key), str) and item[key] != edition.isoformat():
            return _result('card', 'not_ready', 'card_wrong_date', 'package ' + sha), sha
    if item['sha256'] != sha:
        return _result('card', 'not_ready', 'card_shows_another_package',
                       'package ' + sha + ', card ' + item['sha256']), sha
    if record is None:  # no record: no draft has been built yet, so none was built from another package
        return _result('card', 'ready', None, 'package ' + sha), sha
    built = record.get('package_sha256') if isinstance(record, dict) else None
    if not isinstance(built, str) or not HEX64.match(built):
        return _result('card', 'unknown', 'record_unreadable', 'package ' + sha), sha
    if built != sha:
        return _result('card', 'not_ready', 'draft_from_another_package', 'package ' + sha + ', draft ' + built), sha
    return _result('card', 'ready', None, 'package ' + sha), sha


def readiness(edition, now, rebrand_text, lanes, automations, banner_record, package_bytes, item,
              record=None, item_error=None):
    """The four checks for one Saturday. Pure: every input is already read."""
    card, sha = card_check(package_bytes, item, edition, record, item_error)
    rows = [banner_check(banner_record, edition, now), branding_line_check(rebrand_text, edition, now),
            lanes_check(lanes, automations), card]
    ready = sum(1 for r in rows if r['status'] == 'ready')
    return {'schema': 'edition-readiness/1', 'edition_date': edition.isoformat(), 'ready': ready,
            'of': len(CHECKS), 'all_ready': ready == len(CHECKS), 'checks': rows,
            'press': press_line(card_item(item) if item is not None else None, sha)}


SENT_OUTCOME = 'published'
SENT_STATE = 'sent'


def _sent_instant(value, edition, now):
    """value as an instant when it is a dated time on the edition's Saturday in New York, no later than now."""
    if not isinstance(value, str) or not re.match(r'^\d{4}-\d{2}-\d{2}T', value):
        return None
    try:
        at = instant(value)
    except (ValueError, TypeError, OverflowError):
        return None
    if ny_time(at).date() != edition or (now is not None and at > instant(now)):
        return None
    return at


def record_sent_at(record, edition, now=None):
    """The send time part C read back from Substack (jobs/edition.md, "Part C"), or None.

    The record must be this edition's (edition_date), its outcome `published` (part C saw it published and sent by
    email to all subscribers), its post_url the publication's own page on BANNER_HOST, and its `sent_at` the time
    Substack showed for the send, with its offset, on that Saturday in New York and no later than now. A record that
    says anything less is no send: missing evidence is never a pass."""
    if not isinstance(record, dict) or record.get('edition_date') != edition.isoformat():
        return None
    if record.get('outcome') != SENT_OUTCOME:
        return None
    page = record.get('post_url')
    parts = urlsplit(page) if isinstance(page, str) else None
    if not parts or parts.scheme != 'https' or parts.hostname != BANNER_HOST:
        return None
    return _sent_instant(record.get('sent_at'), edition, now)


def card_sent_at(item, edition, now=None):
    """The send time on the Saturday card (content-engine's week item carries the edition-sent gate: the plan Krish
    approved on 8 Dec 2026, B3), or None. Only a card for this Saturday whose state is `sent` and whose sent_at is a
    time on that Saturday counts; any other state, or none, is no send."""
    item = card_item(item) if item is not None else None
    if not isinstance(item, dict) or item.get('state') != SENT_STATE:
        return None
    for key in ('edition_date', 'date'):
        if key in item and item[key] != edition.isoformat():
            return None
    return _sent_instant(item.get('sent_at'), edition, now)


def edition_sent_at(edition, now=None, record=None, card=None, root=ROOT):
    """When Brain Food for this Saturday went out by email, read back, as an instant; None when it did not, or when
    nothing says it did.

    Sources, first that answers: the part C read-back record (record, else .scratch/edition/<date>/record.json
    under root), then the Saturday card read (card, a read of GET /api/board/<Monday>/edition). Autorelease reads it
    (engine/run/autorelease.py week_schedule_lane): the week's signed set holds while the previous Saturday did not
    send, and the Saturday Note line releases only once that day's edition has sent. Reads only; never writes."""
    if isinstance(edition, str):
        try:
            edition = dt.date.fromisoformat(edition)
        except ValueError:
            return None
    if not isinstance(edition, dt.date) or edition.weekday() != 5:
        return None
    if record is None:
        record, _ = _read_json(Path(root) / SCRATCH / edition.isoformat() / 'record.json')
    return record_sent_at(record, edition, now) or card_sent_at(card, edition, now)


def render(report):
    lines = ['Brain Food readiness for Saturday ' + report['edition_date'] + ': ' + str(report['ready'])
             + ' of ' + str(report['of'])]
    words = {'ready': 'ready', 'not_ready': 'not ready', 'unknown': 'unknown, so not ready'}
    for i, row in enumerate(report['checks'], 1):
        line = '  ' + str(i) + '. ' + row['label'] + ': ' + words[row['status']]
        if row.get('code'):
            line += ' (' + row['code'] + ')'
        if row.get('detail'):
            line += '; ' + row['detail']
        lines.append(line)
        if row.get('fix'):
            lines.append('     ' + row['fix'])
    lines.append("  Krish's Approve for send: " + report['press'] + ' (his press, not a precondition)')
    lines.append('Nothing is scheduled below 4 of 4.' if not report['all_ready']
                 else 'All four hold. Part B of jobs/edition.md still schedules only on his press.')
    return '\n'.join(lines)


def live_item(edition, token=None, board=None):
    """(item, error_code): one GET of the Saturday card. Never writes."""
    from .board_tick import Board, BoardError
    token = token if token is not None else os.environ.get(TOKEN_ENV, '').strip()
    if board is None and not token:
        return None, 'board_not_configured'
    board = board or Board(token)
    try:
        return board.edition(monday_of(edition).isoformat()), None
    except BoardError as error:
        return None, error.code


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(prog='growth.py run edition')
    sub = parser.add_subparsers(dest='cmd')
    r = sub.add_parser('readiness', help='the four Brain Food send preconditions for one Saturday')
    r.add_argument('--date', help='the edition Saturday, YYYY-MM-DD; default this Saturday in New York')
    r.add_argument('--root', default=str(ROOT))
    r.add_argument('--banner', help='the browser read of the email header; default .scratch/edition/banner-read.json')
    r.add_argument('--package', help='the saved package; default .scratch/edition/<date>/edition.draft.json')
    r.add_argument('--record', help="part A's record; default .scratch/edition/<date>/record.json")
    source = r.add_mutually_exclusive_group()
    source.add_argument('--item', help='a saved read of GET /api/board/<Monday>/edition')
    source.add_argument('--live', action='store_true', help='read the Saturday card now (one GET, never a write)')
    r.add_argument('--json', action='store_true')
    r.add_argument('--now')
    args = parser.parse_args(argv[1:])
    if args.cmd != 'readiness':
        parser.print_usage()
        return 2
    now = args.now or instant().isoformat()
    try:
        edition = dt.date.fromisoformat(args.date) if args.date else coming_saturday(now)
    except ValueError:
        print('the edition date is YYYY-MM-DD; ' + str(args.date) + ' is not a date')
        return 2
    if edition.weekday() != 5:
        print('the edition date is a Saturday; ' + edition.isoformat() + ' is not')
        return 2
    root = Path(args.root)
    folder = root / SCRATCH / edition.isoformat()
    doc = root / REBRAND
    rebrand_text = doc.read_text(encoding='utf-8-sig') if doc.is_file() else None
    lanes, _ = _read_json(root / 'lanes.json')
    automations, _ = _read_json(root / 'automations.json')
    banner, banner_error = _read_json(args.banner or root / SCRATCH / 'banner-read.json')
    if banner_error == 'unreadable':
        banner = 'unreadable'
    package_path = Path(args.package) if args.package else folder / 'edition.draft.json'
    package_bytes = package_path.read_bytes() if package_path.is_file() else None
    record, record_error = _read_json(args.record or folder / 'record.json')
    if record_error == 'unreadable':
        record = 'unreadable'
    item, item_error = None, None
    if args.live:
        item, item_error = live_item(edition)
    elif args.item:
        item, error = _read_json(args.item)
        if error:
            item, item_error = None, 'card_unread' if error == 'missing' else 'card_unreadable'
    report = readiness(edition, now, rebrand_text, lanes, automations, banner, package_bytes, item, record,
                       item_error)
    print(json.dumps(report, indent=2) if args.json else render(report))
    return 0 if report['all_ready'] else 1
