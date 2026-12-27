"""An experiment whose sides take turns by the week. Every count here is made up."""
import json
from pathlib import Path
import tempfile
import unittest

from engine import experiment_arms as arms
from engine.cc_loop import runner_report
from engine.core import calendar_date, read_json
from engine.operations import experiment_errors

ROOT = Path(__file__).resolve().parents[1]
NAME = 'site-vs-substack-signup'
NOW = '2027-01-04T15:00:00Z'


def registered():
    return next(e for e in read_json(ROOT / 'experiments.json')['experiments'] if e['experiment_id'] == NAME)


def started(first='site', count=2):
    # Start from the committed entry whatever its state, so the day the test really starts turns nothing red.
    planned = dict(registered(), status='planned', start=None, end=None)
    return arms.start(planned, calendar_date('2027-01-04'), first, count, NOW)


class ExperimentArmTests(unittest.TestCase):
    def test_a_start_is_whole_new_york_weeks_and_can_be_decided(self):
        exp = started()
        self.assertEqual((exp['start'], exp['end']), ('2027-01-04T00:00:00-05:00', '2027-01-18T00:00:00-05:00'))
        self.assertEqual([(d.isoformat(), a['arm']) for d, a in arms.weeks(exp)],
                         [('2027-01-04', 'site'), ('2027-01-11', 'substack')])
        self.assertEqual(experiment_errors([exp], NOW), [])
        self.assertEqual([a['arm'] for _, a in arms.weeks(started('substack', 4))], ['substack', 'site'] * 2)

    def test_a_window_across_the_clock_change_still_ends_at_midnight(self):
        planned = dict(registered(), status='planned', start=None, end=None)
        exp = arms.start(planned, calendar_date('2027-03-08'), 'site', 2, NOW)
        self.assertEqual((exp['start'][-6:], exp['end']), ('-05:00', '2027-03-22T00:00:00-04:00'))
        self.assertEqual(len(arms.weeks(exp)), 2)

    def test_what_cannot_be_started_or_read_is_refused(self):
        planned = dict(registered(), status='planned', start=None, end=None)
        monday = calendar_date('2027-01-04')
        for exp, day, first, count in ((dict(planned, ruling=None), monday, 'site', 2), (planned, monday, 'nobody', 2),
                                       (planned, calendar_date('2027-01-05'), 'site', 2),
                                       (planned, calendar_date('2026-12-28'), 'site', 2), (planned, monday, 'site', 3),
                                       (started(), monday, 'site', 2)):
            with self.assertRaises(ValueError):
                arms.start(exp, day, first, count, NOW)
        for change in ({'end': '2027-01-11T00:00:00-05:00'}, {'start': '2027-01-04T09:00:00-05:00'},
                       {'first_arm': 'nobody'}, {'arms': []}, {'arms': registered()['arms'][:1]}):
            self.assertTrue(experiment_errors([dict(started(), **change)], NOW), change)

    def test_the_waiting_line_says_what_must_be_seen_first(self):
        planned = dict(registered(), status='planned', start=None, end=None)
        self.assertIn("until a sign-up made on the site has been seen on Substack's own subscriber list",
                      arms.lines([planned], {}, NOW)[0])
        self.assertTrue(arms.lines([dict(planned, before_start=None)], {}, NOW)[0].endswith('profile link'))

    def test_each_side_is_reported_and_an_unread_week_is_never_zero(self):
        said = arms.lines([started()], {'2027-01-04': 3}, '2027-01-19T15:00:00Z')
        self.assertEqual(said, ['Experiment ' + NAME + ': site, week of 4 January 3 new subscribers; substack, week of '
                                '11 January not read. No winner is named: taps on the profile link are not read, and a week is missing'])
        said = arms.lines([started()], {'2027-01-04': 1}, '2027-01-12T15:00:00Z')[0]
        self.assertIn('week of 4 January 1 new subscriber;', said)
        self.assertIn('week of 11 January not finished', said)
        # A zero that was read is a zero.
        self.assertIn('week of 4 January 0 new subscribers', arms.lines([started()], {'2027-01-04': 0}, '2027-01-12T15:00:00Z')[0])

    def test_a_reading_taken_before_the_week_ended_is_not_the_week(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / arms.HISTORY
            path.parent.mkdir()
            rows = [{'week_of': '2027-01-04', 'current': 2, 'current_as_of': '2027-01-07'},
                    {'week_of': '2027-01-11', 'current': 4, 'current_as_of': '2027-01-18'},
                    {'week_of': '2027-01-18', 'current': None, 'current_as_of': None}]
            path.write_text('\n\n'.join(json.dumps(r) for r in rows), encoding='utf-8')
            self.assertEqual(arms.readings(folder), {'2027-01-11': 4})
            self.assertEqual(arms.readings(folder, {'week_of': '2027-01-04', 'organic': 5}),
                             {'2027-01-04': 5, '2027-01-11': 4})
            self.assertEqual(arms.readings(folder, {'week_of': '2027-01-04', 'organic': None}), {'2027-01-11': 4})

    def test_the_daily_report_carries_the_line(self):
        report, _ = runner_report(ROOT, 'fixture', '2026-12-26T15:00:00Z', [])
        said = [a['line'] for a in report['activity'] if NAME in a['line']]
        self.assertEqual(len(said), 1, 'one line for the experiment, whatever its state')

    def test_the_command_writes_only_when_told_and_the_links_are_the_tagged_ones(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'experiments.json'
            before = json.dumps({'experiments': [dict(registered(), status='planned', start=None, end=None)]})
            path.write_text(before, encoding='utf-8')
            said = []
            args = [NAME, '--on', '2027-01-04', '--first', 'substack']
            self.assertEqual(arms.command(args, folder, NOW, said.append), 0)
            self.assertEqual(path.read_text(encoding='utf-8'), before)
            self.assertIn('nothing recorded', said[-1])
            arms.command(args + ['--write'], folder, NOW, said.append)
            self.assertEqual(read_json(path)['experiments'][0]['status'], 'running')
        links = {a['arm']: a['link'] for a in registered()['arms']}
        self.assertEqual(links['substack'],
                         'https://home.makeyourmindup.ai/subscribe?utm_source=instagram&utm_medium=social&utm_content=bio')
        # The site counts a visitor by from and src alone. Without them this side reads as any untagged visitor.
        self.assertEqual(links['site'], 'https://www.makeyourmindup.ai/?from=ig&src=bio-home&'
                         + links['substack'].split('?')[1],
                         'the page with the one-step sheet, counted on its own, with the same utm tags as the other side')
        from urllib.parse import parse_qs, urlsplit
        from engine import route
        from engine.run import measure
        tags = {k: v[0] for k, v in parse_qs(urlsplit(links['site']).query).items()}
        self.assertEqual(route.CHANNEL_BY_FROM[tags['from']], registered()['channel'], 'a source the counter knows')
        self.assertRegex(tags['src'], measure.COUNTER_SRC, 'a door the counter accepts')


if __name__ == '__main__':
    unittest.main()
