"""An experiment whose sides take turns by the week: start it, and report each side against new subscribers.

The first is `site-vs-substack-signup` (experiments.json; Ruling, Krish, 2026-12-01: "Yes to all"): Krish points the
Instagram profile link at the site one week and at Substack the next, and the engine reads what each week brought.

    python growth.py experiment start site-vs-substack-signup --on 2027-01-04 --first site [--weeks 2] [--write]

`start` works out the whole weeks, prints the link for each and, with --write, records the dates in experiments.json. It
is run once Krish has set the first link, because setting it is what starts the test. Nothing here changes a profile.

A week's reading is the publication's new organic subscribers for that New York week: the block Control Center serves
(cc_loop.subscribers_block), else NOW.md's North Star line, else lists/northstar-history.jsonl. A week nobody read is
said to be unread, never zero. The rule compares sign-ups per 1,000 bio-link visits. Neither page can count both sides:
the site cannot see people who arrive at Substack. Instagram counts taps on the profile link the same way for both, so
those taps are the visits. Nothing here reads them, so the report gives each side's count and never names a winner.
"""
import argparse
import datetime as dt
import json
from pathlib import Path

from .core import calendar_date, instant, ny_time, read_json, write_json

FILE = 'experiments.json'
HISTORY = Path('lists') / 'northstar-history.jsonl'
STATE_MARK = '<!-- north-star-state '
WEEKS = (2, 4)  # the rule: two weeks, four when the gap is under a fifth


def _midnight(day):
    """Midnight in New York on that day, with its UTC offset."""
    noon = dt.datetime(day.year, day.month, day.day, 17, tzinfo=dt.timezone.utc)
    return dt.datetime(day.year, day.month, day.day, tzinfo=dt.timezone(ny_time(noon).utcoffset()))


def weeks(experiment):
    """[(monday, arm)] for a started experiment with arms: one whole New York week each, taking turns."""
    arms = experiment['arms']
    first, last = ny_time(experiment['start']).date(), ny_time(experiment['end']).date()
    names = [a['arm'] for a in arms]
    offset = names.index(experiment['first_arm'])
    count = (last - first).days // 7
    return [(first + dt.timedelta(days=7 * n), arms[(offset + n) % len(arms)]) for n in range(count)]


def arm_errors(experiment):
    """What stops an experiment that takes turns by the week from being read, as plain lines."""
    arms = experiment.get('arms')
    if arms is None:
        return []
    name = str(experiment.get('experiment_id'))
    if not isinstance(arms, list) or len(arms) < 2 or not all(
            isinstance(a, dict) and set(a) == {'arm', 'what', 'link'} and all(isinstance(v, str) and v.strip()
                                                                             for v in a.values())
            and a['link'].startswith('https://') for a in arms) or len({a['arm'] for a in arms}) != len(arms):
        return [name + ': arms are at least two different sides, each with arm, what and an https link']
    if experiment.get('status') == 'planned' or not experiment.get('start') or not experiment.get('end'):
        return []
    try:
        start, end = instant(experiment['start']), instant(experiment['end'])
    except ValueError:
        return [name + ': its start and end need a time with a UTC offset']
    first, last = ny_time(start).date(), ny_time(end).date()
    span = (last - first).days
    if start != _midnight(first) or end != _midnight(last) or first.weekday() != 0 or span <= 0 or span % (7 * len(arms)):
        return [name + ': runs whole New York weeks from a Monday, as many for each side']
    if experiment.get('first_arm') not in {a['arm'] for a in arms}:
        return [name + ': names the side that goes first in first_arm']
    return []


def readings(root, block=None):
    """{monday: new organic subscribers} from the committed North Star readings, then the block served today."""
    root, out = Path(root), {}
    rows = []
    history = root / HISTORY
    if history.is_file():
        rows = [json.loads(line) for line in history.read_text(encoding='utf-8').splitlines() if line.strip()]
    now_file = root / 'NOW.md'
    if now_file.is_file():
        for line in now_file.read_text(encoding='utf-8').splitlines():
            if line.startswith(STATE_MARK):
                rows.append(json.loads(line[len(STATE_MARK):].split(' -->')[0]))
    for row in rows:
        monday, value, read = row.get('week_of'), row.get('current'), row.get('current_as_of')
        # A reading taken before the week ended is a part of it, never the week.
        if isinstance(value, int) and not isinstance(value, bool) and isinstance(read, str) \
                and calendar_date(read) >= calendar_date(monday) + dt.timedelta(days=6):
            out[monday] = value
    if block and isinstance(block.get('organic'), int):
        out[block['week_of']] = block['organic']
    return out


def lines(experiments, read, now):
    """The daily report's line for each such experiment: ready and waiting, or each side with its weeks."""
    out, today = [], ny_time(now).date()
    for exp in experiments:
        if not exp.get('arms') or arm_errors(exp):
            continue
        name = exp['experiment_id']
        if exp.get('status') == 'planned':
            if exp.get('ruling'):
                out.append('Experiment ' + name + ' has its yes and has not started: it starts on the Monday Krish sets '
                           'the ' + str(exp.get('channel')).capitalize() + ' profile link'
                           + ('. ' + exp['before_start'] if exp.get('before_start') else ''))
            continue
        said, missing = {}, False
        for monday, arm in weeks(exp):
            if monday + dt.timedelta(days=7) > today:
                told = 'not finished'
            elif monday.isoformat() in read:
                count = read[monday.isoformat()]
                told = str(count) + ' new subscriber' + ('' if count == 1 else 's')
            else:
                told, missing = 'not read', True
            said.setdefault(arm['arm'], []).append('week of ' + str(monday.day) + ' ' + monday.strftime('%B') + ' ' + told)
        line = 'Experiment ' + name + ': ' + '; '.join(arm + ', ' + ', '.join(rows) for arm, rows in said.items())
        out.append(line + '. No winner is named: taps on the profile link are not read' + (', and a week is missing' if missing else ''))
    return out


def start(experiment, monday, first, count=2, now=None):
    """The experiment with its dates set. It must have his yes, its sides and a Monday that is not already over."""
    if experiment.get('status') != 'planned' or not experiment.get('arms'):
        raise ValueError('only a planned experiment with sides that take turns can be started here')
    if not experiment.get('ruling'):
        raise ValueError('it has no yes from Krish on record')
    if monday.weekday() != 0 or monday < ny_time(now).date() - dt.timedelta(days=1):
        raise ValueError('it starts on a Monday, on the day the link is set')
    if first not in {a['arm'] for a in experiment['arms']} or count not in WEEKS:
        raise ValueError('name the side that goes first, and 2 or 4 weeks')
    started = dict(experiment, status='running', first_arm=first, start=_midnight(monday).isoformat(),
                   end=_midnight(monday + dt.timedelta(days=7 * count)).isoformat())
    problems = arm_errors(started)
    if problems:
        raise ValueError('; '.join(problems))
    return started


def command(argv, root, now=None, out=print):
    from .operations import experiment_errors
    parser = argparse.ArgumentParser(prog='growth.py experiment start',
                                     description='Start an experiment whose sides take turns by the week.')
    parser.add_argument('experiment_id')
    parser.add_argument('--on', required=True, help='the Monday the first link is live, YYYY-MM-DD')
    parser.add_argument('--first', required=True, help='the side that goes first')
    parser.add_argument('--weeks', type=int, choices=WEEKS, default=2)
    parser.add_argument('--write', action='store_true', help='record it in experiments.json')
    args = parser.parse_args(argv)
    path = Path(root) / FILE
    data = read_json(path)
    index = next((i for i, e in enumerate(data['experiments']) if e['experiment_id'] == args.experiment_id), None)
    if index is None:
        raise ValueError('no such experiment: ' + args.experiment_id)
    data['experiments'][index] = started = start(data['experiments'][index], calendar_date(args.on), args.first,
                                                 args.weeks, now)
    problems = experiment_errors(data['experiments'], now)
    if problems:
        raise ValueError('; '.join(problems))
    for monday, arm in weeks(started):
        out('Week of ' + monday.isoformat() + ': ' + arm['arm'] + '. The ' + started['channel'].capitalize() + ' profile link is '
            + arm['link'])
    if args.write:
        write_json(path, data)
        out('recorded in ' + FILE + '; no account was changed')
    else:
        out('nothing recorded: add --write once the first link is live')
    return 0
