"""`growth.py run forecast [--now TIME] [--check]`: this week's likely number, who leaves, and how old the reading is.

Three plain answers, each unknown with its reason until something has read it (docs/GET-GOING.md, Y3):

- the forecast: the middle of the last whole weeks read, and their lowest and highest, beside this week's target. It
  needs WEEKS_NEEDED whole weeks from the last WEEKS_BACK. It says what happens if nothing changes. It is not a promise
  and it never moves a target, a cap or the urgency;
- who leaves: people who unsubscribed from the weekly email and paid subscribers who cancelled, from the last weekly
  Substack read. Those figures stay on the machine that read them (engine/run/subscribers.py), so on GitHub they are unknown;
- the age of the newest reading. Over STALE_DAYS it is in the first line of every
  report. Over FAIL_DAYS, --check exits 1: the Monday
  job runs it once a week, so GitHub emails Krish instead of the number going quietly out of date.

It reads committed files and one private local one. It opens no connection, and it writes nothing.
"""
import argparse
import datetime as dt
import json
from pathlib import Path
import statistics
import sys

from ..core import ny_time
from . import measure
from .subscribers import HISTORY, renewals_line

ROOT = Path(__file__).resolve().parents[2]
WEEKS_NEEDED = 3
WEEKS_BACK = 8
STALE_DAYS = measure.STALE_DAYS
FAIL_DAYS = 14


def _states(root):
    """Every reading on file: the ledger's, then NOW.md's. A file that does not read adds nothing."""
    found = []
    try:
        found += measure.read_ledger(root)
    except (ValueError, OSError):
        pass
    try:
        found.append(measure.current_state(root))
    except (ValueError, OSError):
        pass
    return found


def readings(root, today):
    """[(week, as_of, count)] for every dated count, oldest reading first. An unread week is left out, never zero."""
    out = []
    for state in _states(root):
        try:
            week, as_of = measure.as_date(state['week_of']), measure.as_date(state['current_as_of'])
            value = measure.count(state.get('current'), 'current')
        except (ValueError, KeyError, TypeError):
            continue
        if value is not None and as_of <= today:
            out.append((week, as_of, value))
    return sorted(out, key=lambda r: r[1])


def age(root=ROOT, now=None):
    """{as_of, days} of the newest reading, both None when there is none."""
    today = ny_time(now).date()
    found = readings(root, today)
    if not found:
        return {'as_of': None, 'days': None}
    return {'as_of': found[-1][1], 'days': (today - found[-1][1]).days}


def stale_line(root=ROOT, now=None):
    """What the first line of a report adds when the newest reading is over a week old, or None."""
    held = age(root, now)
    if held['days'] is None:
        return 'No subscriber reading is on file'
    if held['days'] <= STALE_DAYS:
        return None
    return ('The newest subscriber reading is ' + str(held['days']) + ' days old (' + measure.human_date(held['as_of'])
            + '), so this week is unknown until someone reads Substack')


def forecast(root=ROOT, now=None):
    """{week_of, target, expected, low, high, weeks, reason}. expected is None with a reason, never a guess."""
    today = ny_time(now).date()
    week = measure.monday(today)
    out = {'week_of': week, 'target': None, 'expected': None, 'low': None, 'high': None, 'weeks': 0, 'reason': None}
    try:
        # This week's own rung: intensity.state gives last week's when last week is the newest reading.
        out['target'] = measure.week_target(week, measure.north_star(Path(root) / 'docs' / 'NORTH_STAR.md'))
    except (ValueError, KeyError, TypeError, OSError):
        pass
    # A mid-week count is not the week, so only a reading on or after the week's Sunday stands for it.
    whole = {w: n for w, as_of, n in readings(root, today)
             if as_of >= w + dt.timedelta(days=6) and week - dt.timedelta(days=7 * WEEKS_BACK) <= w < week}
    out['weeks'] = len(whole)
    if len(whole) < WEEKS_NEEDED:
        out['reason'] = (str(len(whole)) + ' of the last ' + str(WEEKS_BACK) + ' weeks '
                         + ('was' if len(whole) == 1 else 'were') + ' read in full, and it needs '
                         + str(WEEKS_NEEDED))
        return out
    counts = [whole[w] for w in sorted(whole)]
    out.update(expected=int(statistics.median_low(counts)), low=min(counts), high=max(counts))
    return out


def on_objective(root=ROOT, now=None, served=None):
    """The forecast as Control Center takes it on new_subscribers (protocol 1.62.0), or None with no target this week.

    needed is this week's target. happened is the week so far, from the subscribers block Control Center serves, else
    unknown. It reaches only when the middle of the last whole weeks does, and it is unknown while any number is."""
    seen = forecast(root, now)
    if seen['target'] is None:
        return None
    so_far = served.get('this_week_so_far') if isinstance(served, dict) else None
    happened = so_far.get('organic') if isinstance(so_far, dict) else None
    if seen['expected'] is None:
        basis = 'Unknown: ' + seen['reason'] + '.'
    else:
        basis = ('The middle of the last ' + str(seen['weeks']) + ' whole weeks read is ' + format(seen['expected'], ',')
                 + ' new subscribers, from ' + format(seen['low'], ',') + ' to ' + format(seen['high'], ',')
                 + '. It says what happens if nothing changes.')
    if happened is None:
        basis += ' This week so far has not been read.'
        reaches = 'unknown'
    elif happened >= seen['target']:
        reaches = 'yes'
    elif seen['expected'] is None:
        reaches = 'unknown'
    else:
        reaches = 'yes' if seen['expected'] >= seen['target'] else 'no'
    return {'from': seen['week_of'].isoformat(), 'to': (seen['week_of'] + dt.timedelta(days=6)).isoformat(),
            'needed': seen['target'], 'happened': happened, 'reaches': reaches, 'basis': basis}


def stale_hold(root=ROOT, now=None):
    """[the reading_stale hold] once the newest reading is over a week old or was never taken, else []."""
    said = stale_line(root, now)
    if said is None:
        return []
    return [{'reason': 'reading_stale', 'objective_key': 'new_subscribers', 'age_days': age(root, now)['days'],
             'detail': said + '. jobs/subscribers.md reads it.'}]


def leaving(root=ROOT, now=None):
    """{week_of, unsubscribed, cancelled, reason} from the newest weekly Substack read kept on this machine."""
    out = {'week_of': None, 'unsubscribed': None, 'cancelled': None, 'reason': None}
    path = Path(root) / HISTORY
    try:
        rows = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
        newest = max((r for r in rows if r.get('read') == 'taken'), key=lambda r: (r['week_of'], r['captured_at']),
                     default=None)
    except OSError:
        out['reason'] = 'the weekly Substack read is kept on the machine that took it, not here'
        return out
    except (ValueError, KeyError, TypeError, AttributeError):
        out['reason'] = 'the weekly Substack record did not read'
        return out
    if newest is None:
        out['reason'] = 'no weekly Substack read has been taken'
        return out
    week = measure.as_date(newest['week_of'])
    if (measure.monday(ny_time(now).date()) - week).days > 7:
        out['reason'] = 'last week has not been read'
        return out
    out['week_of'] = week
    for key, block, field in (('unsubscribed', 'edition', 'unsubscribes'), ('cancelled', 'renewals', 'cancelled')):
        part = newest.get(block)
        try:
            out[key] = measure.count(part.get(field) if isinstance(part, dict) else None, field)
        except ValueError:
            pass
    return out


LEADS = ('Readers who became a Mindmake lead: unknown, because Control Center does not serve leads by where they came '
         'from yet')


def money(root=ROOT):
    """The money lines: renewals from the weekly read on this machine, and readers who became a Mindmake lead."""
    try:
        text = (Path(root) / HISTORY).read_text(encoding='utf-8')
        renewals = renewals_line([json.loads(line) for line in text.splitlines() if line.strip()])
    except OSError:
        renewals = "Renewals: unknown, because the weekly Substack read is kept on the machine that took it, not here"
    except (ValueError, KeyError):
        renewals = 'Renewals: unknown, because the weekly Substack record did not read'
    return [renewals, LEADS]


def lines(root=ROOT, now=None):
    """The Monday lines for Control Center's report."""
    seen, gone = forecast(root, now), leaving(root, now)
    if seen['expected'] is None:
        first = 'Forecast for this week: unknown, because ' + seen['reason']
    else:
        first = ('Forecast for this week if nothing changes: ' + format(seen['expected'], ',') + ' new subscribers ('
                 + format(seen['low'], ',') + ' to ' + format(seen['high'], ',') + ' over the ' + str(seen['weeks'])
                 + ' weeks read)')
        if seen['target'] is not None:
            first += ', against a target of ' + format(seen['target'], ',')

    def shown(value):
        return 'an unknown number' if value is None else format(value, ',')
    second = ('Who left last week: unknown, because ' + gone['reason'] if gone['reason'] else
              'Who left last week: ' + shown(gone['unsubscribed']) + ' unsubscribed from the weekly email and '
              + shown(gone['cancelled']) + ' stopped paying')
    return [first, second] + money(root)


def main(argv=None, out=print, root=ROOT):
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(prog='growth.py run forecast', description=__doc__.split('\n')[0])
    parser.add_argument('--now')
    parser.add_argument('--root', default=str(root))
    parser.add_argument('--check', action='store_true',
                        help='print only the age, and exit 1 when the newest reading is over fourteen days old')
    args = parser.parse_args(argv[1:] if argv and argv[0] == 'forecast' else argv)
    held = age(args.root, args.now)
    if args.check:
        # A public log: the age and a code, never a figure.
        late = held['days'] is None or held['days'] > FAIL_DAYS
        out(('::error::' if late else '') + 'forecast: newest subscriber reading '
            + ('never taken' if held['days'] is None else str(held['days']) + ' days old')
            + (', reading_stale: run jobs/subscribers.md' if late else ', in date'))
        return 1 if late else 0
    for line in [stale_line(args.root, args.now)] + lines(args.root, args.now):
        if line:
            out(line)
    return 0


if __name__ == '__main__':
    sys.exit(main())
