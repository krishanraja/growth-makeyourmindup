"""North Star attribution, secondary counts and What-Works verdicts.

Local only (`run measure auto`, the scheduled job that reads Buffer and Control
Center, lives in measure_auto.py). It reads captures a browser session saved and the repository's
own files; it never opens a network connection. It builds, validates and
records: the only files it can change are NOW.md's state line and the
lists/northstar-history.jsonl ledger beside it, and only with an explicit
write flag.
"""
import argparse
import datetime as dt
import difflib
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import urlsplit

from ..core import TIMEZONE, calendar_date, http_url, instant, ny_time, read_json, today as ny_today
from ..operations import METRICS, validate_observation
from ..packs import EM_DASH
from ..share import rules_or_default as share_rules_or_default

ROOT = Path(__file__).resolve().parents[2]
AWAITS = "classification awaits Krish's approval"
CATEGORIES = ('organic', 'unattributed', 'paid')
CAPTURE_KEYS = {'kind', 'captured_at', 'source_url', 'window', 'settled', 'metric', 'rows', 'total_new_free'}
WINDOW_KEYS = {'label', 'start', 'end', 'tz'}
ROW_KEYS = {'source', 'new_free', 'new_paid'}
# The names people read beside the five levels, fixed across the fleet on 25 December 2026. Only the name changed: the
# levels, their bands and the urgency_reason a machine reads are as they were (the harness north-star-metric
# contract). A name says where the number is on the way to its target. It never grades Krish or the work.
LABELS = {1: 'on pace', 2: 'nearly there', 3: 'part way', 4: 'a long way to go', 5: 'needs a new route'}
# U4 is also the level of a number nobody has read, or whose reading is more than 7 days old. Its name then says that.
NOT_MEASURED = 'not measured yet'
OLD_READING = 'the reading is old'
STALE_DAYS = 7
STALL_DAYS = 14
TWO_WEEKS = 'under two fifths two weeks running'
NO_MOVEMENT = 'no movement for 14 days'
HEADING = re.compile(r'^## Where it is right now\b')
STATE_PREFIX = '<!-- north-star-state'
LEDGER = Path('lists') / 'northstar-history.jsonl'
STATE_KEYS = ('week_of', 'week_target', 'current', 'current_as_of', 'current_source', 'urgency', 'urgency_reason')
MONTHS = ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
          'September', 'October', 'November', 'December')
# Proposed defaults for Krish's approval at G-A. Ratios of the post's leading
# indicator to the median of its own channel and format history.
WORKS_AT_OR_ABOVE = 1.5
FAILS_AT_OR_BELOW = 0.5
MIN_HISTORY = 6


def count(value, field, nullable=True):
    if value is None and nullable:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(field + ' must be a non-negative whole number' + (' or null' if nullable else ''))
    return value


def as_date(value, field='date'):
    if isinstance(value, dt.date) and not isinstance(value, dt.datetime):
        return value
    try:
        return calendar_date(value)
    except (TypeError, ValueError):
        raise ValueError(field + ' must be YYYY-MM-DD') from None


def human_date(value):
    value = as_date(value)
    return str(value.day) + ' ' + MONTHS[value.month - 1] + ' ' + str(value.year)


def monday(value):
    value = as_date(value)
    return value - dt.timedelta(days=value.weekday())


def plain(text, field):
    """Text a person reads: one line, no em dash, no percentages."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError(field + ' must be a non-empty string')
    if '\n' in text or '\r' in text or '-->' in text:
        raise ValueError(field + ' must be one line without a comment terminator')
    if EM_DASH.search(text) or '%' in text or re.search(r'\bper ?cent\b', text, re.I):
        raise ValueError(field + ' must have no em dash or percentage')
    return text


# Growth-sources capture

def validate_capture(capture, now=None):
    """A structured Substack Growth-sources read; F54 settle rule enforced."""
    if not isinstance(capture, dict) or capture.get('kind') != 'substack_growth_sources':
        raise ValueError('capture must be a substack_growth_sources object')
    if set(capture) != CAPTURE_KEYS:
        raise ValueError('capture fields must be exactly ' + ', '.join(sorted(CAPTURE_KEYS)))
    if not isinstance(capture['captured_at'], str):
        raise ValueError('captured_at must be a timestamp with an offset')
    captured = instant(capture['captured_at'])
    if captured > instant(now):
        raise ValueError('captured_at is in the future')
    url = capture['source_url']
    if not http_url(url) or urlsplit(url).scheme != 'https':
        raise ValueError('source_url must be an https URL without credentials')
    window = capture['window']
    if not isinstance(window, dict) or set(window) != WINDOW_KEYS:
        raise ValueError('window needs exactly label, start, end and tz')
    if not isinstance(window['label'], str) or not window['label'].strip():
        raise ValueError('window label must be the label the page showed')
    if window['tz'] != TIMEZONE:
        raise ValueError('window tz must be ' + TIMEZONE)
    start, end = as_date(window['start'], 'window start'), as_date(window['end'], 'window end')
    if end < start or ny_time(captured).date() < end:
        raise ValueError('window must end on or before the capture date and not before it starts')
    settled = capture['settled']
    if not isinstance(settled, dict) or set(settled) != {'label_seen', 'values_seen_after_label'}:
        raise ValueError('settled needs label_seen and values_seen_after_label')
    # F54 substack-filter-settle: the label changes before the old table goes.
    if settled['values_seen_after_label'] is not True or settled['label_seen'] != window['label']:
        raise ValueError('F54: the Growth-sources read has not settled; read again once the '
                         'selected window label and its values agree')
    if capture['metric'] != 'new_subscribers':
        raise ValueError('metric must be new_subscribers')
    rows = capture['rows']
    if not isinstance(rows, list):
        raise ValueError('rows must be a list')
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != ROW_KEYS:
            raise ValueError('each row needs exactly source, new_free and new_paid')
        if not isinstance(row['source'], str) or not row['source'].strip():
            raise ValueError('each row needs the source label the page showed')
        if label_key(row['source']) in seen:
            raise ValueError('duplicate source row: ' + row['source'])
        seen.add(label_key(row['source']))
        count(row['new_free'], 'new_free')
        count(row['new_paid'], 'new_paid')
    total = count(capture['total_new_free'], 'total_new_free')
    known = sum(r['new_free'] for r in rows if r['new_free'] is not None)
    if total is not None and known > total:
        raise ValueError('source rows exceed the total shown')
    if total is not None and all(r['new_free'] is not None for r in rows) and known != total:
        raise ValueError('source rows sum to ' + str(known) + ' but the total shows ' + str(total))
    return capture


def all_source(capture):
    if capture['total_new_free'] is not None:
        return {'value': capture['total_new_free'], 'reason': None}
    if any(r['new_free'] is None for r in capture['rows']):
        return {'value': None, 'reason': 'a source row shows no count and no total was shown'}
    return {'value': sum(r['new_free'] for r in capture['rows']), 'reason': None}


def label_key(label):
    """Source labels match whatever case or spacing the page shows ('Direct', 'direct ')."""
    return label.strip().casefold()


def load_sources(sources_path='invariants/sources.json', root=ROOT):
    """Return (label key -> category, approved, reason). The map counts only once approved.

    The same rules as engine/run/invariants.py load_sources: approved,
    approved_by, approved_at, note and a non-empty "categories" map keyed by
    lower-case labels; an unapproved file names no approver.
    """
    path = Path(sources_path)
    path = path if path.is_absolute() else Path(root) / path
    if not path.is_file():
        return None, None, AWAITS
    value = read_json(path)
    if not isinstance(value, dict) or not isinstance(value.get('approved'), bool) or not isinstance(value.get('categories'), dict):
        raise ValueError('sources file needs approved (true or false) and a categories map')
    for field in ('approved_by', 'approved_at', 'note'):
        if field not in value:
            raise ValueError('sources file needs ' + field)
    if not value['categories']:
        raise ValueError('sources file needs categories')
    if value['approved'] is not True and (value['approved_by'] is not None or value['approved_at'] is not None):
        raise ValueError('an unapproved classification names no approver')
    mapping = {}
    for label, category in value['categories'].items():
        if not isinstance(label, str) or not label.strip() or category not in CATEGORIES:
            raise ValueError('sources map labels to organic, unattributed or paid only')
        if label != label_key(label):
            raise ValueError('source ' + repr(label) + ' must be lower-case with no outer spaces')
        mapping[label] = category
    if value['approved'] is not True:
        return mapping, False, AWAITS
    return mapping, True, None


def classify(capture, sources_path='invariants/sources.json', root=ROOT):
    """All-source total always; organic, unattributed and paid only when approved."""
    mapping, approved, reason = load_sources(sources_path, root)
    labels = [r['source'] for r in capture['rows']]
    unknown = sorted(x for x in labels if mapping is None or label_key(x) not in mapping)
    result = {'all_source': all_source(capture), 'unknown_labels': unknown, 'approved': bool(approved)}
    if not approved:
        result.update({name: {'value': None, 'reason': reason} for name in CATEGORIES})
        return result
    blocking = [r['source'] for r in capture['rows'] if r['source'] in unknown and r['new_free'] != 0]
    for name in CATEGORIES:
        if blocking:
            result[name] = {'value': None, 'reason': 'unknown source labels need classification: ' + ', '.join(sorted(blocking))}
            continue
        rows = [r for r in capture['rows'] if mapping.get(label_key(r['source'])) == name]
        if any(r['new_free'] is None for r in rows):
            result[name] = {'value': None, 'reason': 'a ' + name + ' source shows no count'}
        else:
            result[name] = {'value': sum(r['new_free'] for r in rows), 'reason': None}
    return result


def paid_week(capture):
    """New paid subscribers in the capture window: summed only when every row shows it."""
    rows = capture['rows']
    out = {'window_start': capture['window']['start'], 'window_end': capture['window']['end']}
    if not rows and capture['total_new_free'] == 0:
        out.update(value=0, reason=None)  # an empty table under a zero total: nobody came in
    elif not rows:
        out.update(value=None, reason='no source rows were shown to read paid counts from')
    elif any(r['new_paid'] is None for r in rows):
        out.update(value=None, reason='the page did not show paid counts for every source')
    else:
        out.update(value=sum(r['new_paid'] for r in rows), reason=None)
    return out


# Followers per channel per day

def followers_daily(rows):
    """Daily follower snapshots per channel, via the shared metric registry."""
    if not isinstance(rows, list):
        raise ValueError('followers snapshots must be a JSON list')
    if 'followers' not in METRICS:
        raise ValueError('the followers metric is missing from the registry')
    latest = {}
    for row in rows:
        validate_observation(row)
        if row['metric'] != 'followers':
            raise ValueError('followers_daily reads followers snapshots only')
        key = (row['platform'], row['scope'], ny_time(row['end']).date().isoformat())
        old = latest.get(key)
        if old and instant(old['captured_at']) == instant(row['captured_at']) and old != row:
            raise ValueError('conflicting follower snapshots at the same capture time')
        if not old or instant(row['captured_at']) > instant(old['captured_at']):
            latest[key] = row
    channels = {}
    for (platform, scope, day) in sorted(latest):
        row = latest[(platform, scope, day)]
        days = channels.setdefault((platform, scope), [])
        previous = days[-1] if days else None
        adjacent = previous and as_date(day) - as_date(previous['date']) == dt.timedelta(days=1)
        value = row['value'] if row['availability'] == 'available' else None
        net = value - previous['value'] if adjacent and value is not None and previous['value'] is not None else None
        days.append({'date': day, 'value': value, 'net_change': net,
                     'reason': None if value is not None else row['reason']})
    return [{'channel': p, 'scope': s, 'days': d} for (p, s), d in sorted(channels.items())]


# North Star

def _scalar(text):
    text = text.strip()
    if not text or text.startswith('#'):
        return None  # "key:   # a comment" carries no value
    if text.startswith('"'):
        end = text.find('"', 1)
        while end != -1 and text[end - 1] == '\\':
            end = text.find('"', end + 1)
        if end == -1:
            raise ValueError('unterminated quoted value in north-star-metric')
        rest = text[end + 1:].strip()
        if rest and not rest.startswith('#'):
            raise ValueError('unexpected text after a quoted value')
        return json.loads(text[:end + 1])
    text = text.split(' #', 1)[0].strip()
    return int(text) if re.fullmatch(r'\d+', text) else text


def north_star(path=None):
    """Parse the one fenced yaml north-star-metric block. Purpose-built, no PyYAML."""
    path = Path(path) if path else ROOT / 'docs' / 'NORTH_STAR.md'
    text = path.read_text(encoding='utf-8-sig')
    blocks = re.findall(r'^```yaml north-star-metric[ \t]*\r?\n(.*?)^```', text, re.M | re.S)
    if len(blocks) != 1:
        raise ValueError('the North Star file needs exactly one yaml north-star-metric block')
    metric, ladder = {}, None
    for line in blocks[0].splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        row = re.fullmatch(r'\s+-\s*\[\s*(\d{4}-\d{2}-\d{2})\s*,\s*(\d+)\s*\]\s*(?:#.*)?', line)
        if row:
            if not isinstance(ladder, list):
                raise ValueError('ladder row outside a ladder list')
            ladder.append((as_date(row.group(1), 'ladder date'), int(row.group(2))))
            continue
        pair = re.fullmatch(r'([a-z_]+):(.*)', line)
        if not pair:
            raise ValueError('unreadable north-star-metric line: ' + line.strip())
        key, value = pair.group(1), pair.group(2)
        if key in metric or (key == 'ladder' and ladder is not None):
            raise ValueError('duplicate north-star-metric key: ' + key)
        if key == 'ladder':
            value = _scalar(value)
            ladder = [] if value is None else value
            metric['ladder'] = ladder
        else:
            metric[key] = _scalar(value)
    if isinstance(ladder, list):
        dates = [d for d, _ in ladder]
        if not ladder or any(d.weekday() != 0 for d in dates) or dates != sorted(set(dates)):
            raise ValueError('ladder rows need ascending, unique Monday dates')
    for key in ('metric', 'target', 'deadline', 'ladder'):
        if key not in metric:
            raise ValueError('north-star-metric needs ' + key)
    return metric


def week_target(monday_date, metric=None):
    week = as_date(monday_date, 'week')
    if week.weekday() != 0:
        raise ValueError('a week target is looked up by its Monday')
    metric = metric or north_star()
    if not isinstance(metric['ladder'], list):
        raise ValueError('the ladder is pending a baseline; no week target yet')
    for day, value in metric['ladder']:
        if day == week:
            return value
    raise ValueError('no ladder row for the week of ' + week.isoformat())


def _reading(entry):
    if not isinstance(entry, dict):
        raise ValueError('history entries are north-star-state objects')
    current = count(entry.get('current'), 'history current')
    target = count(entry.get('week_target'), 'history week_target', nullable=False)
    as_of = as_date(entry['current_as_of'], 'history current_as_of') if entry.get('current_as_of') else None
    reason = entry.get('urgency_reason')
    return {'week_of': as_date(entry.get('week_of'), 'history week_of'), 'week_target': target,
            'current': current, 'as_of': as_of, 'urgency': entry.get('urgency'),
            'reason': reason if isinstance(reason, str) else ''}


def _under(current, target):
    return current * 5 < target * 2


def urgency(current, week_target, current_as_of, today, history=(), deadline=None):
    """Urgency U1 to U5, exactly per the harness north-star-metric contract."""
    today = as_date(today, 'today')
    target = count(week_target, 'week_target', nullable=False)
    if target == 0:
        raise ValueError('week_target must be positive')
    current = count(current, 'current')
    as_of = as_date(current_as_of, 'current_as_of') if current_as_of else None
    if current is not None and as_of is None:
        raise ValueError('a reading needs its date')
    if as_of and as_of > today:
        raise ValueError('current_as_of is in the future')
    readings = [_reading(x) for x in history]
    on_target = current is not None and current >= target
    shown = '' if current is None else '{:,} of {:,}; '.format(current, target)

    def level(n, why, label=None):
        return {'urgency': n, 'label': label or LABELS[n], 'urgency_reason': shown + why}
    if deadline is not None and today > as_date(deadline, 'deadline') + dt.timedelta(days=6) and not on_target:
        return level(5, 'past the deadline week of ' + human_date(deadline) + ' and off target')
    if current is None:
        return level(4, 'not measured yet', NOT_MEASURED)
    if (today - as_of).days > STALE_DAYS:
        return level(4, 'the reading of ' + human_date(as_of) + ' is more than 7 days old', OLD_READING)
    if on_target:
        return level(1, "at or above this week's target")
    # A U5 found earlier this week holds for the rest of it while it still applies.
    held = [r for r in readings if r['week_of'] == monday(today) and r['urgency'] == 5]
    if _under(current, target) and any(r['reason'].endswith(TWO_WEEKS) for r in held):
        return level(5, TWO_WEEKS)
    if any(r['reason'].endswith(NO_MOVEMENT) and r['current'] == current for r in held):
        return level(5, NO_MOVEMENT)
    previous = [r for r in readings if r['week_of'] == monday(today) - dt.timedelta(days=7)
                and r['current'] is not None and r['as_of']]
    if _under(current, target) and previous:
        last = max(previous, key=lambda r: r['as_of'])
        if _under(last['current'], last['week_target']):
            return level(5, TWO_WEEKS)
    dated = [r for r in readings if r['current'] is not None and r['as_of'] and r['as_of'] <= as_of]
    anchors = [r for r in dated if r['as_of'] <= today - dt.timedelta(days=STALL_DAYS)]
    if anchors:
        anchor = max(anchors, key=lambda r: r['as_of'])
        if all(r['current'] == current for r in dated if r['as_of'] >= anchor['as_of']):
            return level(5, NO_MOVEMENT)
    if current * 4 >= target * 3:
        return level(2, 'at least three quarters')
    if not _under(current, target):
        return level(3, 'from two fifths to three quarters')
    return level(4, 'under two fifths')


def level_name(urgency, current=None, label=None):
    """The name written beside a level. label is the one urgency() gave it. Without one, a U4 nobody has read says
    so and every other level takes its own name. Only U4 has the two names for a missing or an old reading."""
    if isinstance(urgency, bool) or urgency not in LABELS:
        raise ValueError('urgency must be 1 to 5')
    if label is None:
        return NOT_MEASURED if urgency == 4 and current is None else LABELS[urgency]
    allowed = (LABELS[4], NOT_MEASURED, OLD_READING) if urgency == 4 else (LABELS[urgency],)
    if label not in allowed or (label == NOT_MEASURED and current is not None):
        raise ValueError('label must be a name of urgency ' + str(urgency))
    return label


def distance(current, week_target, week_over=False):
    """How far a reading is from its week's target, in subscribers, as words: '25 to go' while the week runs, and
    "85 short of that week's target" once the week has ended. '' with no reading, or at or above the target."""
    if current is None or current >= week_target:
        return ''
    short = '{:,}'.format(week_target - current)
    return short + (" short of that week's target" if week_over else ' to go')


def state_line(week_of, week_target, current, current_as_of, current_source, urgency, urgency_reason, sentence=None,
               label=None):
    """The one NOW.md line: machine JSON in a comment, then the level with its name and one plain sentence.

    The sentence says the reading against the week's target and, below the target, how far there is to go. It names
    no step: this writer holds none, and never makes one up."""
    name = level_name(urgency, current, label)
    as_date(week_of, 'week_of')
    count(week_target, 'week_target', nullable=False)
    count(current, 'current')
    if current is not None and not current_as_of:
        raise ValueError('a reading needs its date')
    if current_as_of:
        as_date(current_as_of, 'current_as_of')
    if current_source is not None:
        plain(current_source, 'current_source')
    plain(urgency_reason, 'urgency_reason')
    if sentence is None:
        if current is None:
            sentence = ('New publication subscribers this week from organic posts and shares: not measured '
                        'yet, against {:,} this week, so measuring it comes first.').format(week_target)
        elif as_date(current_as_of) >= as_date(week_of) + dt.timedelta(days=6):
            # A whole week read once it has ended (jobs/subscribers.md) is that week's, never "this week"
            # (ai-harness contract/north-star-metric.md: a completed week's line says "in the week of").
            gap = distance(current, week_target, week_over=True)
            sentence = ('{:,} of {:,} new publication subscribers in the week of {} from organic posts and shares, '
                        '{}the whole week to {}.').format(current, week_target, human_date(week_of),
                                                          gap + ', ' if gap else '', human_date(current_as_of))
        else:
            gap = distance(current, week_target)
            sentence = ('{:,} of {:,} new publication subscribers this week from organic posts and shares, '
                        '{}read on {}.').format(current, week_target, gap + ', ' if gap else '',
                                                human_date(current_as_of))
    plain(sentence, 'sentence')
    state = dict(zip(STATE_KEYS, (as_date(week_of).isoformat(), week_target, current,
                                  as_date(current_as_of).isoformat() if current_as_of else None,
                                  current_source, urgency, urgency_reason)))
    return (STATE_PREFIX + ' ' + json.dumps(state) + ' --> **North Star number: U' + str(urgency)
            + ', ' + name + '.** ' + sentence)


def _state_index(lines):
    heads = [i for i, line in enumerate(lines) if HEADING.match(line)]
    states = [i for i, line in enumerate(lines) if line.startswith(STATE_PREFIX)]
    if len(heads) != 1 or len(states) != 1:
        raise ValueError('NOW.md needs exactly one "## Where it is right now" heading and one state line')
    if states[0] < heads[0] or any(line.strip() for line in lines[heads[0] + 1:states[0]]):
        raise ValueError('the state line must sit directly under "## Where it is right now"')
    return states[0]


def current_state(root=ROOT):
    """The state object NOW.md carries today, as history for the next reading."""
    with open(Path(root) / 'NOW.md', encoding='utf-8', newline='') as handle:
        lines = handle.read().splitlines(True)
    return state_of(lines[_state_index(lines)])


def state_of(line):
    """The JSON object inside one north-star-state line."""
    match = re.match(re.escape(STATE_PREFIX) + r' (\{.*?\}) -->', line)
    if not match:
        raise ValueError('the state line has no readable state')
    try:
        state = json.loads(match.group(1))
    except ValueError:
        raise ValueError('the state line has no readable state') from None
    if not isinstance(state, dict):
        raise ValueError('the state line has no readable state')
    return state


def read_ledger(root=ROOT):
    """Every state written before, oldest first; the history urgency needs."""
    path = Path(root) / LEDGER
    if not path.is_file():
        return []
    out = []
    with open(path, encoding='utf-8') as handle:
        for number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
            except ValueError:
                raise ValueError(str(LEDGER.as_posix()) + ' line ' + str(number) + ' is not readable') from None
            if not isinstance(entry, dict):
                raise ValueError(str(LEDGER.as_posix()) + ' line ' + str(number) + ' is not a state object')
            out.append(entry)
    return out


def append_ledger(root, state):
    """Record one written state, one JSON line, so later runs keep their history."""
    path = Path(root) / LEDGER
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'a', encoding='utf-8', newline='\n') as handle:
        handle.write(json.dumps(dict((k, state.get(k)) for k in STATE_KEYS)) + '\n')


def keeps(existing, state, why=None):
    """Lose nothing: a new state never replaces a newer or a measured reading."""
    if not isinstance(existing, dict) or not existing.get('week_of'):
        return
    old_week = as_date(existing['week_of'], 'existing week_of')
    if as_date(state['week_of']) < old_week:
        raise ValueError('this capture is for an earlier week than NOW.md holds; the reading for the week of '
                         + human_date(old_week) + ' stays')
    if as_date(state['week_of']) != old_week or existing.get('current') is None:
        return
    held = existing.get('current_as_of')
    held = human_date(held) if held else 'an earlier day'
    if state['current'] is None:
        raise ValueError('this capture does not count (' + (why or 'not measured') + '); the existing reading of '
                         + held + ' for this week stays')
    if existing.get('current_as_of') and as_date(state['current_as_of']) < as_date(existing['current_as_of']):
        raise ValueError('this capture is older than the reading of ' + held + ' for this week; that reading stays')


def write_now(root, line, write=False):
    """Replace only the state line; return the unified diff. Writes only when asked."""
    if not isinstance(line, str) or not line.startswith(STATE_PREFIX + ' ') or '\n' in line or '\r' in line:
        raise ValueError('the replacement must be one north-star-state line')
    path = Path(root) / 'NOW.md'
    with open(path, encoding='utf-8', newline='') as handle:
        lines = handle.read().splitlines(True)
    index = _state_index(lines)
    old = lines[index]
    new = lines[:index] + [line + old[len(old.rstrip('\r\n')):]] + lines[index + 1:]
    diff = ''.join(difflib.unified_diff(lines, new, 'a/NOW.md', 'b/NOW.md'))
    if write and new != lines:
        temp = None
        try:
            with tempfile.NamedTemporaryFile('w', encoding='utf-8', newline='', dir=path.parent, delete=False) as handle:
                temp = handle.name
                handle.write(''.join(new))
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp, path)
        finally:
            if temp and os.path.exists(temp):
                os.unlink(temp)
    return diff


def reading(capture, classified, week_of):
    """This week's organic count from one capture, or null with the reason."""
    start, end = as_date(capture['window']['start']), as_date(capture['window']['end'])
    week_of = as_date(week_of)
    organic, every = classified['organic']['value'], classified['all_source']['value']
    if not week_of <= end <= week_of + dt.timedelta(days=6):
        return None, 'the capture window ends outside the week of ' + human_date(week_of)
    if start > week_of:
        return None, 'the capture window starts after Monday and misses part of this week'
    if every == 0:
        return 0, None
    if start < week_of:
        if organic == 0:
            return 0, None
        return None, 'the capture window starts before Monday, so it only bounds this week'
    if organic is None:
        unknown = len([r for r in capture['rows'] if r['source'] in classified['unknown_labels'] and r['new_free'] != 0])
        if classified['approved'] and unknown:  # a count, never the labels: they are page text
            return None, '{} unknown source {} classification'.format(unknown, 'label needs' if unknown == 1 else 'labels need')
        return None, classified['organic']['reason']
    return organic, None


def northstar(capture, today=None, root=ROOT, sources_path='invariants/sources.json', history=None, now=None):
    validate_capture(capture, now)
    day = as_date(today) if today else as_date(ny_today())
    metric = north_star(Path(root) / 'docs' / 'NORTH_STAR.md')
    if metric.get('status') == 'paused':
        raise ValueError('the North Star is paused, so it carries no urgency until Krish revives it')
    week = monday(day)
    ladder = metric['ladder']
    if isinstance(ladder, list) and ladder and week > ladder[-1][0]:
        target = ladder[-1][1]  # after the last row the final target stands; the deadline rule applies
    else:
        target = week_target(week, metric)
    classified = classify(capture, sources_path, root)
    current, why = reading(capture, classified, week)
    read_on = ny_time(capture['captured_at']).date()
    as_of = min(read_on, as_date(capture['window']['end']))  # never fresher than the data it covers
    window = capture['window']
    every = classified['all_source']['value']
    source = ('Substack Growth sources, new subscribers, {} ({} to {}), read {}: all sources {}, organic {}').format(
        window['label'], window['start'], window['end'], read_on.isoformat(),
        'not shown' if every is None else every,
        'not classified' if classified['organic']['value'] is None else classified['organic']['value'])
    if current is None:
        source += '; not counted because ' + why
    level = urgency(current, target, as_of if current is not None else None, day,
                    history if history is not None else [], metric.get('deadline'))
    line = state_line(week, target, current, as_of if current is not None else None, source,
                      level['urgency'], level['urgency_reason'], label=level['label'])
    return {'line': line, 'classification': classified, 'urgency': level, 'week_of': week.isoformat(),
            'week_target': target, 'paid_subscribers': paid_week(capture), 'not_counted_because': why}


# Built to be sent: the snackable lane's primary measure

# Krish, 2026-10-28: snackable posts are built to be sent from one person to
# another. Sends (native shares) per reach and saves per reach are their primary
# measure, a house hypothesis until MYMU's own dated data confirms it; the
# What-Works Analyst judges them with judge() like any other indicator.
SNACKABLE_PRIMARY = ('sends_per_reach', 'saves_per_reach')


def share_fields(channel, rules=None):
    """Which Buffer metric counts as sends, saves and reach on a channel (read 28 Oct 2026; social/share.json)."""
    rules = share_rules_or_default(rules)
    fields = rules['measure']['buffer_fields']['channels'].get(channel)
    if fields is None:
        raise ValueError('no share measurement fields recorded for channel ' + str(channel))
    return fields


def share_rates(channel, metrics, rules=None):
    """Sends and saves per reach for one snackable post, from its exposed metrics.

    metrics maps a Buffer metric type to its value as read. A field the channel
    does not expose, or a post that does not show it, is None ("not shown"),
    never zero; a reach of zero gives no ratio.
    """
    rules = share_rules_or_default(rules)
    if not isinstance(metrics, dict):
        raise ValueError('metrics must map metric types to values')
    fields = share_fields(channel, rules)

    def value(name):
        if fields[name] is None:
            return None
        return count(metrics.get(fields[name]), fields[name])

    reach, sends, saves = value('reach'), value('sends'), value('saves')
    # A repost is public amplification, never a one-to-one send: kept apart, never in sends_per_reach.
    out = {'channel': channel, 'status': rules['measure']['status'], 'fields': fields,
           'reach': reach, 'sends': sends, 'saves': saves,
           'public_reposts': value('public_reposts') if fields.get('public_reposts') else None}
    for key, numerator in (('sends_per_reach', sends), ('saves_per_reach', saves)):
        out[key] = None if numerator is None or not reach else numerator / reach
        out[key.replace('per_reach', 'per_1000_reached')] = (None if out[key] is None
                                                             else round(out[key] * 1000, 1))
    out['not_shown'] = [k for k in ('reach', 'sends', 'saves') if out[k] is None]
    return out


# What-Works verdicts

def _indicator(row, field):
    if not isinstance(row, dict):
        raise ValueError(field + ' must be an object')
    for key in ('channel', 'format', 'indicator'):
        if not isinstance(row.get(key), str) or not row[key].strip():
            raise ValueError(field + ' needs ' + key)
    value = row.get('value')
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError(field + ' needs a finite non-negative value')
    return row


def judge(post, history, window_hours, elapsed_hours):
    """Verdict with its denominator: the median of the post's own channel and format."""
    _indicator(post, 'post')
    for name, value in (('window_hours', window_hours), ('elapsed_hours', elapsed_hours)):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise ValueError(name + ' must be a non-negative number')
    if window_hours <= 0:
        raise ValueError('window_hours must be positive')
    if not isinstance(history, (list, tuple)):
        raise ValueError('history must be a list')
    rows = [_indicator(r, 'history row') for r in history]
    same = [r['value'] for r in rows if all(r[k] == post[k] for k in ('channel', 'format', 'indicator'))]
    out = {'verdict': 'insufficient', 'observations': len(same), 'median': None, 'ratio': None,
           'bands': {'works_at_or_above': WORKS_AT_OR_ABOVE, 'fails_at_or_below': FAILS_AT_OR_BELOW,
                     'zero_median': 'insufficient',
                     'status': "proposed defaults for Krish's approval at G-A"}}
    if elapsed_hours < window_hours:
        out['reason'] = 'the judge window has not elapsed'
        return out
    if len(same) < MIN_HISTORY:
        out['reason'] = 'fewer than {} history points for this channel and format'.format(MIN_HISTORY)
        return out
    values = sorted(same)
    middle = len(values) // 2
    median = values[middle] if len(values) % 2 else (values[middle - 1] + values[middle]) / 2
    out['median'] = median
    if median == 0:
        # Proposed default for Krish at G-A: no ratio exists, so no verdict is given.
        out['reason'] = 'the median is zero, so no ratio can be judged'
        return out
    ratio = post['value'] / median
    out['ratio'] = round(ratio, 4)
    out['verdict'] = 'works' if ratio >= WORKS_AT_OR_ABOVE else 'fails' if ratio <= FAILS_AT_OR_BELOW else 'neutral'
    out['reason'] = 'association, not cause'
    return out


def verdict(post, history, window_hours, elapsed_hours):
    return judge(post, history, window_hours, elapsed_hours)['verdict']


# Judged by subscribers
# Ruling (Krish, 2026-11-12): the engine reads subscribers every week and judges posts by subscribers, not
# engagement. A post's verdict is the sign-ups attributed to it over its first seven days (the subscriber
# judge window, jobs/measurement.md); engagement is kept beside it only as supporting evidence.

SUBSCRIBER_WINDOW_HOURS = 7 * 24
# A post whose own link brought at least this many visits in its seven days and no sign-up fails; with fewer,
# a zero says too little to call. Approved by Krish on 2026-11-12 ("i approve 3, 4, 5"), no longer a proposal.
FAILS_AT_SESSIONS = 30


def judge_subscribers(sign_ups, sessions, elapsed_hours, covered=True, reason=None):
    """works, fails or insufficient from the subscribers a post brought, never from its engagement.

    sign_ups is the attributed count over the post's first seven days, or None with `reason` (no tracked
    link, an unverified event name, an unread source). sessions is the visits its own link brought in the
    same days, or None when not shown. covered says the readings cover all seven days; a zero over days
    nobody read is never a zero. Unknown stays unknown: insufficient, with why."""
    if isinstance(elapsed_hours, bool) or not isinstance(elapsed_hours, (int, float)) \
            or not math.isfinite(elapsed_hours) or elapsed_hours < 0:
        raise ValueError('elapsed_hours must be a non-negative number')
    sign_ups = count(sign_ups, 'sign_ups')
    sessions = count(sessions, 'sessions')
    out = {'verdict': 'insufficient', 'basis': 'subscribers', 'sign_ups': sign_ups, 'sessions': sessions,
           'window_hours': SUBSCRIBER_WINDOW_HOURS,
           'bands': {'works_at_or_above_sign_ups': 1, 'fails_at_or_above_sessions_with_none': FAILS_AT_SESSIONS,
                     'status': 'approved by Krish, 2026-11-12'}}
    if sign_ups is None:
        out['reason'] = reason or 'no sign-up count was attributed to this post'
    elif elapsed_hours < SUBSCRIBER_WINDOW_HOURS:
        out['reason'] = 'its seven days have not passed'
    elif not covered:
        out['reason'] = reason or 'the readings do not cover its seven days'
    elif sign_ups >= 1:
        out.update(verdict='works', reason='association, not cause')
    elif sessions is not None and sessions >= FAILS_AT_SESSIONS:
        out.update(verdict='fails', reason='association, not cause')
    else:
        out['reason'] = 'no sign-up, and too few visits through its link to call it'
    return out


# The keyword ledger (the plan Krish approved on 8 Dec 2026, M2)
#
# The measure job reads the cover counter (makeyourmindup's mym_site_counts: one number per day, event, from and src,
# no id, address or text) through Control Center, joins it to the armed posts in specs/keywords.json and to the sent
# posts it read from Buffer (views and comments) and GA4 (by the DM's utm_content), and keeps one row per armed post
# in the ignored .scratch/measure/keyword-ledger.json. The report gets a counts-only summary. A cell is a dated
# reading or unknown with why, never a zero standing in for a reading nobody took.

COUNTER_FEATURE = 'site_counts'
COUNTER_FILE = 'site-counts.json'
COUNTER_ROW = re.compile(r'^[a-z][a-z0-9:_-]{0,23}$')
COUNTER_SRC = re.compile(r'^[a-z0-9][a-z0-9-]{0,31}$')
DAY = re.compile(r'^[0-9]{4}-[0-9]{2}-[0-9]{2}$')
LEDGER_FILE = Path('.scratch') / 'measure' / 'keyword-ledger.json'
LEDGER_SCHEMA = 'growth-keyword-ledger/1'
ARMED_STATUSES = ('draft', 'proven', 'active', 'retired')
ARMED_KEYS = frozenset({'keyword', 'channel', 'piece_id', 'src', 'utm_content', 'dm_sha256', 'automation', 'status',
                        'buffer_post_id', 'armed_on'})
# One ledger row's cells, in the order the weekly line names them.
LEDGER_CELLS = ('views', 'comments', 'arrivals', 'signups', 'article_visits', 'ga4_sessions', 'ga4_sign_ups',
                'manychat_runs', 'manychat_sent', 'manychat_clicks')
CELL_WORDS = {'views': 'views', 'comments': 'comments', 'arrivals': 'opened Brain Food', 'signups': 'sign-up requests accepted',
              'article_visits': 'article visits', 'ga4_sessions': 'GA4 sessions', 'ga4_sign_ups': 'GA4 sign-ups',
              'manychat_runs': 'ManyChat runs', 'manychat_sent': 'ManyChat sent', 'manychat_clicks': 'ManyChat clicks'}
# The counter's events each cell reads (makeyourmindup apps/cover/lib/tally.ts EVENTS). `signup` is written when Substack
# accepts the site's request (its lib/free-signup.ts), which is not yet a subscriber: on 27 December 2026 one was counted
# and never reached Substack's list. Only Substack's own count says who subscribed, and no verdict or forecast reads this.
COUNTER_CELLS = {'arrivals': 'go:subscribe', 'signups': 'signup', 'article_visits': 'visit'}
# When the site counted no sign-ups: (the day it stopped, the first whole day it counted again, or None), in the counter's
# own UTC days. Every Subscribe button opens Substack's page since 27 December 2026, 13:16 UTC (makeyourmindup #150, on
# Krish's yes), so nothing there writes `signup`. Those days are not measured, never zero.
SIGNUPS_NOT_COUNTED = (('2026-12-27', None),)
COUNTER_OFF = ('Control Center does not serve the cover counter yet (its directive has no features.site_counts), '
               'so no counter reading was taken')
NO_DIRECTIVE = 'no directive was pulled (a dry run), and no kept counter reading was found'
MANYCHAT_UNREAD = ('read in ManyChat\'s own automation stats each Friday by a person; no API this job may call returns '
                   'them')
VIEW_METRICS = ('views', 'impressions', 'reach')
LEDGER_POST_LINES = 6


def _whole(value):
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else None


def counter_block(directive):
    """(the cover counter as Control Center served it, None) or (None, why).

    Read only behind features.site_counts, as `site_counts { from_day, to_day, read_on, complete, reason,
    rows: [{day, event, from (or from_door), src, n}] }`. Read tolerantly: a malformed row is left out and counted in
    dropped, never repaired. A block whose days or rows cannot be read is not a reading."""
    if not isinstance(directive, dict):
        return None, NO_DIRECTIVE
    body = directive.get('directive') if isinstance(directive.get('directive'), dict) else directive
    features = body.get('features') if isinstance(body.get('features'), dict) else {}
    if features.get(COUNTER_FEATURE) is not True:
        return None, COUNTER_OFF
    raw = body.get('site_counts') if isinstance(body.get('site_counts'), dict) else directive.get('site_counts')
    return counter_from(raw)


def counter_from(raw):
    """(block, None) or (None, why) for a site_counts block, as counter_block reads it (also a kept local copy)."""
    if not isinstance(raw, dict):
        return None, 'features.site_counts is on but no site_counts block came with the directive'
    start, end = raw.get('from_day'), raw.get('to_day')
    if not (isinstance(start, str) and isinstance(end, str) and DAY.match(start) and DAY.match(end)) or end < start:
        return None, 'the site_counts block names no readable from_day and to_day'
    try:
        dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    except ValueError:
        return None, 'the site_counts block names no readable from_day and to_day'
    if not isinstance(raw.get('rows'), list):
        return None, 'the site_counts block carries no rows list'
    rows, dropped = [], 0
    for row in raw['rows']:
        door = row.get('from', row.get('from_door')) if isinstance(row, dict) else None
        if (not isinstance(row, dict) or not isinstance(row.get('day'), str) or not start <= row['day'] <= end
                or not isinstance(row.get('event'), str) or not COUNTER_ROW.match(row['event'])
                or not isinstance(door, str) or not COUNTER_ROW.match(door)
                or not isinstance(row.get('src'), str) or not COUNTER_SRC.match(row['src']) or _whole(row.get('n')) is None):
            dropped += 1
            continue
        rows.append({'day': row['day'], 'event': row['event'], 'from': door, 'src': row['src'], 'n': row['n']})
    read_on = raw.get('read_on') if isinstance(raw.get('read_on'), str) and len(raw['read_on']) <= 40 else None
    reason = raw.get('reason') if isinstance(raw.get('reason'), str) else None
    return {'from_day': start, 'to_day': end, 'read_on': read_on, 'complete': raw.get('complete') is True,
            'reason': ' '.join(reason.split())[:200] if reason else None, 'rows': rows, 'dropped': dropped}, None


def signups_stopped(start, end):
    """(the day the site stopped counting sign-ups, whether none of these days was counted) for a read from start to end,
    or None when it counted on every day of it."""
    for stopped, again in SIGNUPS_NOT_COUNTED:
        if stopped <= end and (again is None or start < again):
            return stopped, start > stopped and (again is None or end < again)
    return None


def armed_posts(root=ROOT):
    """specs/keywords.json armed_posts, each row checked (its rule is in the file's armed_posts_rule).
    ValueError when a row is malformed, so a bad row stops the ledger rather than reading as nothing."""
    from .. import route, subscribe_gate
    value = subscribe_gate.keywords(root)
    keywords = {(k['keyword'], k['channel']) for k in value.get('keywords') or []}
    rows = value.get('armed_posts', [])
    if not isinstance(rows, list):
        raise ValueError('specs/keywords.json armed_posts must be a list')
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != ARMED_KEYS:
            raise ValueError('an armed post needs exactly ' + ', '.join(sorted(ARMED_KEYS)))
        channel = row['channel']
        if (row['keyword'], channel) not in keywords and not (channel == 'facebook'
                                                              and (row['keyword'], 'instagram') in keywords):
            raise ValueError('armed post ' + str(row['src']) + ' names a keyword specs/keywords.json does not hold')
        if channel not in route.DM_DOOR or not isinstance(row['src'], str) \
                or not row['src'].startswith(route.DM_DOOR[channel] + '-') or not route.DM_SRC.match(row['src']):
            raise ValueError('an armed post\'s src is ' + route.DM_DOOR.get(channel, 'dmb') + '-MMDD on its channel')
        if not isinstance(row['piece_id'], str) or not re.match(r'^[A-Za-z0-9][A-Za-z0-9:._-]{0,119}$', row['piece_id']):
            raise ValueError('an armed post needs its piece id')
        if row['utm_content'] != route.dm_content(row['piece_id'], row['src']):
            raise ValueError('an armed post\'s utm_content is ' + route.dm_content(row['piece_id'], row['src']))
        if not isinstance(row['dm_sha256'], str) or not re.match(r'^[0-9a-f]{64}$', row['dm_sha256']):
            raise ValueError('an armed post needs the sha256 of its approved DM words')
        if row['status'] not in ARMED_STATUSES:
            raise ValueError('an armed post\'s status is one of ' + ', '.join(ARMED_STATUSES))
        if row['buffer_post_id'] is not None and (not isinstance(row['buffer_post_id'], str)
                                                  or not re.match(r'^[A-Za-z0-9_-]{6,64}$', row['buffer_post_id'])):
            raise ValueError('an armed post\'s buffer_post_id is a Buffer id or null')
        if row['armed_on'] is not None:
            as_date(row['armed_on'], 'armed_on')
        elif row['status'] in ('proven', 'active'):
            raise ValueError('a proven or active armed post names the day it was armed')
        name = row['keyword'] + ' ' + row['piece_id'] + ' '
        if not isinstance(row['automation'], str) or not row['automation'].startswith(name) \
                or not DAY.match(row['automation'][len(name):]):
            raise ValueError('an armed post\'s automation is named \'' + name + '<YYYY-MM-DD>\'')
        key = (channel, row['src'], row['piece_id'])
        if key in seen:
            raise ValueError('armed post ' + row['src'] + ' appears twice')
        seen.add(key)
    return rows


def _cell(value=None, reason=None, read_on=None, window=None):
    return {'value': value, 'reason': None if value is not None else reason, 'read_on': read_on, 'window': window}


def _post_cells(row, posts, buffer_why):
    """views and comments for an armed post from the sent posts Buffer gave this run."""
    if row['buffer_post_id'] is None:
        why = 'the row names no Buffer post id yet (the Reel has not published)'
        return _cell(reason=why), _cell(reason=why)
    if buffer_why:
        return _cell(reason=buffer_why), _cell(reason=buffer_why)
    post = next((p for p in posts or [] if p.get('post_id') == row['buffer_post_id']), None)
    if post is None:
        why = 'its Buffer post was not among the sent posts read this run'
        return _cell(reason=why), _cell(reason=why)
    metrics = post.get('metrics') if isinstance(post.get('metrics'), dict) else None
    if metrics is None:
        why = 'Buffer showed no metrics on its post'
        return _cell(reason=why), _cell(reason=why)

    def whole(value):
        return int(value) if isinstance(value, (int, float)) and not isinstance(value, bool) \
            and float(value).is_integer() and value >= 0 else None
    found = next(((name, whole(metrics.get(name))) for name in VIEW_METRICS if whole(metrics.get(name)) is not None),
                 (None, None))
    views = _cell(found[1], 'Buffer shows no ' + ', '.join(VIEW_METRICS) + ' on its post')
    if found[0]:
        views['metric'] = found[0]
    comments = _cell(whole(metrics.get('comments')), 'Buffer shows no comment count on its post')
    return views, comments


def _counter_cells(row, counter, counter_why, from_value):
    if counter is None:
        return {cell: _cell(reason=counter_why) for cell in COUNTER_CELLS}
    if not counter['complete']:
        why = 'Control Center says its counter read is incomplete' + (
            ' (' + counter['reason'] + ')' if counter['reason'] else '')
        return {cell: _cell(reason=why) for cell in COUNTER_CELLS}
    start = counter['from_day']
    if row['armed_on'] and row['armed_on'] > start:
        start = row['armed_on']
    if start > counter['to_day']:
        why = 'armed after the counter\'s read ends on ' + counter['to_day']
        return {cell: _cell(reason=why) for cell in COUNTER_CELLS}
    window = {'from': start, 'to': counter['to_day']}
    out = {}
    for cell, event in COUNTER_CELLS.items():
        # A count the counter never added to is zero: it only ever adds one, and this read is complete.
        out[cell] = _cell(sum(r['n'] for r in counter['rows'] if r['event'] == event and r['from'] == from_value
                              and r['src'] == row['src'] and start <= r['day'] <= counter['to_day']),
                          read_on=counter['read_on'], window=window)
    stopped = signups_stopped(start, counter['to_day'])
    if stopped:
        out['signups'] = _cell(reason='not measured: the site stopped counting sign-ups on ' + stopped[0])
    return out


def _ga4_cells(row, ga4_block, config):
    from .. import route
    from .ga4 import join_directive
    if ga4_block is None:
        why = "today's directive carried no web_analytics block"
        return _cell(reason=why), _cell(reason=why)
    words = route.dm_subscribe_url(row['channel'], row['src'], row['utm_content'])
    try:
        joined = join_directive(ga4_block, {'slots': [{'slot_id': 'dm:' + row['src'], 'words': words}]}, config)
    except ValueError as exc:
        why = 'GA4 rows could not be joined (' + str(exc)[:120] + ')'
        return _cell(reason=why), _cell(reason=why)
    slot = joined['slots'][0]
    read_on = joined.get('through') if isinstance(joined.get('through'), str) else None
    sessions = _cell(slot.get('sessions'), slot.get('reason') or 'GA4 showed no sessions figure', read_on)
    sign_ups = slot.get('sign_ups') if isinstance(slot.get('sign_ups'), dict) else {}
    return sessions, _cell(sign_ups.get('value'), sign_ups.get('reason') or 'GA4 sign-ups not counted', read_on)


INSTAGRAM_POST = re.compile(r'^https://(?:www\.)?instagram\.com/(?:p|reel|reels|tv)/([A-Za-z0-9_-]{5,64})/?(?:\?.*)?$')


def arm_steps(posts, rows, root=ROOT):
    """The next steps for Krish (the plan Krish approved on 8 Dec 2026, M1): one 'Arm <KEYWORD> on Instagram post
    <id>' for each sent Instagram post whose caption ends on an approved keyword line (subscribe_gate.keyword_for)
    and is not yet a row of specs/keywords.json armed_posts. In Control Center's next_steps shape ({line, waits_on,
    when}), newest first, for the measure report: the public log never sees them. The post is named by its Instagram
    id when Buffer gave its native link, else by when Buffer sent it; a Buffer id is never in the line (its digits
    can read as a phone number there). Nothing is armed or called."""
    from .. import subscribe_gate
    from ..control_center import STATE_LINE_MAX, state_line_errors
    done = {r.get('buffer_post_id') for r in rows if isinstance(r, dict)}
    steps = []
    for post in sorted(posts or [], key=lambda p: str(p.get('sent_at')), reverse=True):
        if post.get('channel') != 'instagram' or post.get('post_id') in done:
            continue
        row = subscribe_gate.keyword_for('instagram', post.get('caption'), root)
        if row is None:
            continue
        sent = post.get('sent_at')
        sent = instant(sent) if isinstance(sent, str) else sent
        when = ny_time(sent) if sent is not None else None
        sent_words = (' sent ' + when.strftime('%a %d %b %H:%M') + ' New York') if when else ''
        found = INSTAGRAM_POST.match(post['external_link']) if isinstance(post.get('external_link'), str) else None
        line = 'Arm ' + row['keyword'] + ' on Instagram post ' + found.group(1) + ' (' + sent_words.strip() + ')' \
            if found else 'Arm ' + row['keyword'] + ' on the Instagram post Buffer' + sent_words
        if found and state_line_errors('next step', line, STATE_LINE_MAX):
            line = 'Arm ' + row['keyword'] + ' on the Instagram post Buffer' + sent_words
        if state_line_errors('next step', line, STATE_LINE_MAX):
            continue
        steps.append({'line': line, 'waits_on': 'krish', 'when': when.date().isoformat() if when else None})
    return steps


def keyword_ledger(rows, counter, counter_why, posts, buffer_why, ga4_block, now, config=None):
    """One ledger row per armed post (engine/run/measure.py armed_posts), each cell a reading or unknown with why.

    counter is counter_block's block or None with counter_why; posts the sent posts Buffer gave (buffer_why when
    Buffer was not read); ga4_block today's web_analytics block or None. Pure: nothing is read or written here."""
    from .. import route
    out = []
    for row in rows:
        if row['status'] == 'retired':
            continue
        views, comments = _post_cells(row, posts, buffer_why)
        cells = {'views': views, 'comments': comments}
        cells.update(_counter_cells(row, counter, counter_why, route.FROM[row['channel']]))
        cells['ga4_sessions'], cells['ga4_sign_ups'] = _ga4_cells(row, ga4_block, config)
        for name in ('manychat_runs', 'manychat_sent', 'manychat_clicks'):
            cells[name] = _cell(reason=MANYCHAT_UNREAD)
        out.append({'piece_id': row['piece_id'], 'keyword': row['keyword'], 'channel': row['channel'],
                    'src': row['src'], 'utm_content': row['utm_content'], 'status': row['status'],
                    'cells': {name: cells[name] for name in LEDGER_CELLS}})
    return {'schema': LEDGER_SCHEMA, 'measured_at': instant(now).isoformat(), 'local_only': True,
            'counter': None if counter is None else {k: counter[k] for k in ('from_day', 'to_day', 'read_on',
                                                                              'complete', 'dropped')},
            'counter_unknown': counter_why if counter is None else None, 'rows': out}


def ledger_line(entry):
    """The weekly line for one armed post, counts only: "<KEYWORD> on <piece>: <views> views, <comments> asked,
    <arrivals> opened Brain Food, <signups> sign-up requests accepted. Unknown: <field> (<why>)." Unknown cells are named once each."""
    cells = entry['cells']

    def show(name):
        value = cells[name]['value']
        return 'unknown' if value is None else str(value)
    line = (entry['keyword'] + ' on ' + entry['piece_id'] + ': ' + show('views') + ' views, ' + show('comments')
            + ' asked, ' + show('arrivals') + ' opened Brain Food, ' + show('signups') + ' sign-up requests accepted.')
    unknown = {}
    for name in ('views', 'comments', 'arrivals', 'signups'):
        if cells[name]['value'] is None:
            unknown.setdefault(cells[name]['reason'], []).append(CELL_WORDS[name])
    if unknown:
        line += ' Unknown: ' + '; '.join(', '.join(names) + ' (' + str(why)[:140] + ')' for why, names in unknown.items())
    return plain_line(line)


def plain_line(text):
    """One line for the report: no line breaks, no em dash."""
    return EM_DASH.sub(',', ' '.join(str(text).split()))[:500]


# A reader who signs up on the site with no post behind them counts under from=mym, and src says where on the page:
# site-sheet, site-end, site-form, site-first or answers (the publication site's own names, 26 December 2026). No
# channel has the from value mym (engine/route.py FROM), so these are never credited to a post.
SITE_DOOR = 'mym'
# Sign-ups that were our own test, not a reader: (day, from, src, how many). The site's counter cannot tell them apart,
# so each is named here and taken out of the line below, which says so. Never a name or an address.
TEST_SIGNUPS = (('2026-12-26', SITE_DOOR, 'site-first', 1), ('2026-12-27', SITE_DOOR, 'site-first', 1))


def our_test_signups(rows):
    """How many of the site's own sign-ups in these counter rows were our tests; never more than the rows hold."""
    found = 0
    for day, door, src, n in TEST_SIGNUPS:
        found += min(n, sum(r['n'] for r in rows
                            if (r['event'], r['day'], r['from'], r['src']) == ('signup', day, door, src)))
    return found


def counter_line(counter, counter_why):
    """The cover counter's counts-only line for the report: go:subscribe and signup in all, by social from value and
    on the keyword DMs' srcs (dmb-, dmf-), or unknown with why."""
    if counter is None:
        return plain_line('Cover counter: unknown, ' + counter_why)
    head = ('Cover counter (Control Center, ' + counter['from_day'] + ' to ' + counter['to_day']
            + (', read ' + counter['read_on'] if counter['read_on'] else '') + ')')
    if not counter['complete']:
        return plain_line(head + ': unknown, the read is incomplete' + (
            ' (' + counter['reason'] + ')' if counter['reason'] else ''))

    def total(event, test=lambda r: True):
        return sum(r['n'] for r in counter['rows'] if r['event'] == event and test(r))
    stopped = signups_stopped(counter['from_day'], counter['to_day'])

    def signups(test=lambda r: True, less=0):
        return 'not measured' if stopped and stopped[1] else str(total('signup', test) - less)
    social = [door for door in ('ig', 'fb', 'yt', 'sn', 'tt', 'li')
              if any(r['from'] == door for r in counter['rows'])]
    by_from = ', '.join(door + ' ' + str(total('go:subscribe', lambda r, d=door: r['from'] == d)) + '/'
                        + signups(lambda r, d=door: r['from'] == d) for door in social) or 'none'
    dm = (lambda r: r['src'].startswith(('dmb-', 'dmf-')))
    ours = our_test_signups(counter['rows'])
    return plain_line(head + ': go:subscribe ' + str(total('go:subscribe')) + ', signup ' + signups(less=ours)
                      + ' (requests Substack accepted, not subscribers'
                      + ('; the site stopped counting them on ' + stopped[0] + ', so later days are not measured, not zero'
                         if stopped else '') + ')'
                      + '; social go:subscribe/signup by from: ' + by_from + '; keyword DMs (src dmb-, dmf-) '
                      + str(total('go:subscribe', dm)) + '/' + signups(dm)
                      + '; signup on the site itself, credited to no post, '
                      + signups(lambda r: r['from'] == SITE_DOOR, ours)
                      + ('; ' + str(ours) + ' of our own test sign-ups left out' if ours else '')
                      + ('; ' + str(counter['dropped']) + ' malformed rows left out' if counter['dropped'] else ''))


def ledger_lines(ledger, budget=LEDGER_POST_LINES):
    """The report's ledger lines: one per armed post up to budget, the rest folded into one line."""
    rows = ledger['rows']
    if not rows:
        return [plain_line('Keyword ledger: no armed post in specs/keywords.json, so no row; nothing is armed until '
                           'the BRIEF proof passes')]
    budget = max(1, budget)
    lines = [ledger_line(entry) for entry in rows[:budget if len(rows) <= budget else budget - 1]]
    if len(rows) > len(lines):
        lines.append(plain_line('Keyword ledger: ' + str(len(rows) - len(lines)) + ' more armed posts in the ignored '
                                'ledger (' + LEDGER_FILE.as_posix() + ')'))
    return lines


def ledger_public_line(ledger):
    """What the public log may say about the ledger: its shape, never a figure."""
    unknown = sum(1 for entry in ledger['rows'] for cell in entry['cells'].values() if cell['value'] is None)
    cells = sum(len(entry['cells']) for entry in ledger['rows'])
    return ('keyword ledger: ' + str(len(ledger['rows'])) + ' armed posts, ' + str(unknown) + ' of ' + str(cells)
            + ' cells unknown; cover counter ' + ('read' if ledger['counter'] else 'unknown'))


# Command line

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:2] == ['measure', 'auto']:
        # The scheduled job reads Buffer and Control Center, so it lives apart from this local module.
        from .measure_auto import main as auto
        return auto(argv[2:])
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='cmd', required=True)
    m = sub.add_parser('measure')
    m.add_argument('what', choices=('sources', 'followers'))
    m.add_argument('file'); m.add_argument('--sources', default='invariants/sources.json'); m.add_argument('--root', default=str(ROOT))
    m.add_argument('--now')
    n = sub.add_parser('northstar')
    n.add_argument('--capture', required=True); n.add_argument('--write', action='store_true'); n.add_argument('--today')
    n.add_argument('--history', help='JSON list of earlier north-star-state objects'); n.add_argument('--root', default=str(ROOT))
    n.add_argument('--sources', default='invariants/sources.json'); n.add_argument('--now')
    v = sub.add_parser('verdict'); v.add_argument('file')
    args = parser.parse_args(argv)
    try:
        if args.cmd == 'measure' and args.what == 'sources':
            capture = validate_capture(read_json(args.file), args.now)
            result = {'local_only': True, 'settled': True, 'window': capture['window'],
                      'classification': classify(capture, args.sources, args.root),
                      'paid_subscribers': paid_week(capture)}
        elif args.cmd == 'measure':
            result = {'local_only': True, 'followers': followers_daily(read_json(args.file))}
        elif args.cmd == 'northstar':
            history = read_json(args.history) if args.history else []
            if not isinstance(history, list):
                raise ValueError('history must be a JSON list')
            existing = current_state(args.root)
            history = history + read_ledger(args.root) + [existing]
            if args.today:
                as_date(args.today, '--today')
            result = northstar(read_json(args.capture), args.today, Path(args.root), args.sources, history, args.now)
            state = state_of(result['line'])
            keeps(existing, state, result['not_counted_because'])
            diff = write_now(args.root, result['line'], args.write)
            if args.write and diff:
                append_ledger(args.root, state)
            print(diff or 'NOW.md state line already current')
            print(('written: NOW.md state line and ' + LEDGER.as_posix() if args.write and diff
                   else 'not written; pass --write to apply')
                  + '. Urgency U' + str(result['urgency']['urgency']) + ', ' + result['urgency']['label'] + '.')
            return 0
        else:
            value = read_json(args.file)
            if not isinstance(value, dict):
                raise ValueError('verdict file must be an object')
            history = value.get('history')
            result = judge(value.get('post'), [] if history is None else history, value.get('window_hours'),
                           value.get('elapsed_hours'))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(json.dumps({'valid': False, 'error': str(exc)}))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
