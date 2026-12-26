"""The weekly forecast, who leaves, and the age of the newest reading (engine/run/forecast.py). Synthetic only."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from engine import cc_loop, control_center, intensity
from engine.run import forecast

ROOT = Path(__file__).resolve().parents[1]
NOW = '2027-02-10T15:00:00Z'  # a Wednesday; its week starts on 8 February


def state(week, count, as_of):
    return {'week_of': week, 'week_target': 100, 'current': count, 'current_as_of': as_of, 'current_source': 'synthetic',
            'urgency': 4, 'urgency_reason': 'synthetic'}


def root_with(folder, ledger, now_state=None, weekly=None):
    root = Path(folder)
    (root / 'docs').mkdir()
    (root / 'docs' / 'NORTH_STAR.md').write_bytes((ROOT / 'docs' / 'NORTH_STAR.md').read_bytes())
    (root / 'lists').mkdir()
    (root / 'lists' / 'northstar-history.jsonl').write_text(
        ''.join(json.dumps(s) + '\n' for s in ledger), encoding='utf-8')
    if now_state:
        (root / 'NOW.md').write_text('## Where it is right now\n\n<!-- north-star-state ' + json.dumps(now_state) + ' -->\n', encoding='utf-8')
    if weekly is not None:
        path = root / forecast.HISTORY
        path.parent.mkdir(parents=True)
        path.write_text(''.join(json.dumps(r) + '\n' for r in weekly), encoding='utf-8')
    return root


THREE = [state('2027-01-18', 4, '2027-01-24'), state('2027-01-25', 10, '2027-01-31')]
LAST = state('2027-02-01', 6, '2027-02-07')


class ForecastTests(unittest.TestCase):
    def test_the_middle_and_the_range_of_the_whole_weeks_read(self):
        with tempfile.TemporaryDirectory() as folder:
            seen = forecast.forecast(root_with(folder, THREE, LAST), NOW)
        self.assertEqual((seen['expected'], seen['low'], seen['high'], seen['weeks']), (6, 4, 10, 3))
        self.assertEqual(seen['target'], 452)

    def test_a_week_nobody_finished_reading_is_unknown_and_never_counted_as_zero(self):
        unread = state('2027-02-01', None, None)
        midweek = state('2027-02-01', 6, '2027-02-04')
        for last in (unread, midweek):
            with tempfile.TemporaryDirectory() as folder:
                root = root_with(folder, THREE, last)
                seen = forecast.forecast(root, NOW)
                self.assertIsNone(seen['expected'], last)
                self.assertIn('2 of the last 8 weeks', seen['reason'])
                self.assertIn('unknown', forecast.lines(root, NOW)[0])

    def test_the_age_joins_the_first_line_after_a_week_and_fails_a_run_after_two(self):
        with tempfile.TemporaryDirectory() as folder:
            root = root_with(folder, THREE, LAST)
            for now, stale, code in (('2027-02-14T15:00:00Z', False, 0), ('2027-02-15T15:00:00Z', True, 0),
                                     ('2027-02-21T15:00:00Z', True, 0), ('2027-02-22T15:00:00Z', True, 1)):
                said = []
                self.assertEqual(forecast.main(['--check', '--now', now], said.append, root), code, now)
                self.assertNotIn(' 6 ', said[0], 'the public log carries the age, never the count')
                first = cc_loop.first_line(intensity.state(root, now), root, now)
                self.assertEqual('days old' in first, stale, first)
            self.assertIn('8 days old', cc_loop.first_line(intensity.state(root, '2027-02-15T15:00:00Z'), root,
                                                           '2027-02-15T15:00:00Z'))

    def test_no_reading_at_all_fails_too(self):
        with tempfile.TemporaryDirectory() as folder:
            said = []
            self.assertEqual(forecast.main(['--check', '--now', NOW], said.append, root_with(folder, [])), 1)
            self.assertIn('never taken', said[0])

    def test_who_leaves_is_unknown_without_the_read_and_a_gap_is_said(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertIn("the machine that took it", forecast.leaving(root_with(folder, []), NOW)['reason'])
        row = {'week_of': '2027-02-01', 'captured_at': '2027-02-08T12:00:00Z', 'read': 'taken',
               'edition': {'read': True, 'unsubscribes': 2}, 'renewals': {'cancelled': None}}
        with tempfile.TemporaryDirectory() as folder:
            line = forecast.lines(root_with(folder, [], weekly=[row]), NOW)[1]
            self.assertIn('2 unsubscribed', line)
            self.assertIn('an unknown number stopped paying', line)
        with tempfile.TemporaryDirectory() as folder:
            old = dict(row, week_of='2027-01-18')
            self.assertEqual(forecast.leaving(root_with(folder, [], weekly=[old]), NOW)['reason'],
                             'last week has not been read')


    def test_renewals_need_two_weeks_and_a_gap_is_never_zero(self):
        def row(week, renewed, cancelled):
            return {'week_of': week, 'captured_at': week + 'T12:00:00Z', 'read': 'taken',
                    'renewals': {'renewed': renewed, 'cancelled': cancelled}}
        for weekly, words in (([row('2027-01-25', None, 1)], 'no week has been read'),
                              ([row('2027-01-25', 3, 1), row('2027-02-01', None, None)], '1 week read'),
                              ([row('2027-01-25', 3, 1), row('2027-02-01', 4, 0)], '2 weeks read, enough'),
                              ([row('2027-02-01', 3, 1), row('2027-02-01', 4, 0)], '1 week read')):
            with tempfile.TemporaryDirectory() as folder:
                renewals, leads = forecast.money(root_with(folder, [], weekly=weekly))
            self.assertIn(words, renewals)
            self.assertIn('unknown', leads, 'nothing serves this yet, so nothing is claimed')

    def test_the_link_to_mindmake_names_its_post_and_stays_on_the_route(self):
        from urllib.parse import parse_qs, urlsplit
        from engine import route
        from engine.run import spec
        parts = urlsplit(route.mindmake_url('Engine-2027-02-01'))
        self.assertEqual(parse_qs(parts.query)['utm_content'], ['engine-2027-02-01'])
        self.assertTrue(spec.on_route(parts, spec.ecosystem()['routes']['mindmake']))
        with self.assertRaises(ValueError):
            route.mindmake_url('reader@example.com')


class ProtocolForecastTests(unittest.TestCase):
    """The 1.62.0 forecast on new_subscribers and the reading_stale hold: sent only when Control Center takes them."""
    MONDAY = '2027-02-08T15:00:00Z'

    def report(self, takes=('forecast', 'reading_stale'), now=MONDAY, so_far=None):
        served = {'features': {'subscriber_sources': True},
                  'subscribers': {'week_of': '2027-02-01', 'organic': 6, 'this_week_so_far': so_far}}
        # A fixed reading, so this never depends on what NOW.md holds by then.
        old = [(forecast.measure.as_date('2027-01-18'), forecast.measure.as_date('2027-01-24'), 4)]
        with mock.patch.object(forecast, 'readings', return_value=old):
            return cc_loop.runner_report(ROOT, 'r1', now, [], 'synthetic', rev='fixture', directive=served,
                                         takes=takes)[0]

    def test_an_unread_number_answers_unknown_and_a_known_answer_is_refused(self):
        for ledger, so_far, reaches in ((THREE, None, 'unknown'), (THREE, {'organic': 1}, 'no'),
                                        (THREE, {'organic': 500}, 'yes'), (THREE[:1], {'organic': 1}, 'unknown')):
            with tempfile.TemporaryDirectory() as folder:
                said = forecast.on_objective(root_with(folder, ledger, LAST), NOW, {'this_week_so_far': so_far})
            self.assertEqual((said['needed'], said['reaches']), (452, reaches), so_far)
            self.assertEqual((said['from'], said['to']), ('2027-02-08', '2027-02-14'))
        with self.assertRaisesRegex(ValueError, 'must be unknown'):
            control_center.build_report('r1', 'synthetic', NOW, 'rev', NOW, 'held', [
                dict(control_center.objective('new_subscribers', reason='unread'),
                     forecast=dict(said, happened=None, reaches='no'))])

    def test_the_report_carries_them_only_when_control_center_takes_them(self):
        full = self.report()
        self.assertEqual(full['schema_version'], '1.62.0')
        self.assertEqual(full['objectives'][0]['forecast']['reaches'], 'unknown')
        hold = [h for h in full['holds'] if h['reason'] == 'reading_stale']
        self.assertEqual([(h['objective_key']) for h in hold], ['new_subscribers'])
        self.assertEqual(hold[0]['age_days'], 15)
        plain = self.report(takes=())
        self.assertNotEqual(plain['schema_version'], '1.62.0')
        self.assertNotIn('forecast', plain['objectives'][0])
        self.assertEqual(control_center.without_forecast(full)['payload_sha256'], plain['payload_sha256'])
        self.assertNotIn('forecast', self.report(now='2027-02-09T15:00:00Z')['objectives'][0], 'once a week')

    def test_an_old_reading_must_name_its_objective_and_age(self):
        for hold in ({'reason': 'reading_stale'}, {'reason': 'reading_stale', 'objective_key': 'new_subscribers'},
                     {'reason': 'other', 'objective_key': 'new_subscribers', 'age_days': 9}):
            with self.assertRaisesRegex(ValueError, 'go together'):
                control_center.build_report('r1', 'synthetic', NOW, 'rev', NOW, 'held', holds=[hold])

    def test_control_center_saying_no_means_a_report_without_them_never_a_lost_run(self):
        flags = {'forecast': True, 'reading_stale': True, 'engine_state': True}

        class Client:
            def __init__(self, versions, features):
                self.served, self.sent = {'schema_versions': versions, 'features': features}, []

            def capabilities(self):
                return self.served

            def post_report(self, report):
                self.sent.append(report)
                if report['schema_version'] == '1.62.0':
                    raise control_center.ProtocolError('schema_version_unsupported')
                return {'conflict': False}

            def directive(self):
                return {'ok': True, 'directive': {}}

            def decisions(self, since):
                return []

            def attempt(self, record):
                return {'ok': True}
        self.assertEqual(cc_loop.forecast_flags(Client(['1.0.0', '1.62.0'], flags)), ('forecast', 'reading_stale'))
        self.assertEqual(cc_loop.forecast_flags(Client(['1.0.0'], flags)), ())
        self.assertEqual(cc_loop.forecast_flags(Client(['1.62.0'], {'forecast': True})), ('forecast',))
        client = Client([], {})
        loop = cc_loop.Loop(client, 'runner', 'r1', lambda: self.MONDAY)
        loop.start()
        outcome = loop.finish(lambda directive: (self.report(), None), None)
        self.assertEqual((outcome['status'], outcome['forecast_dropped']), ('succeeded', 'schema_version_unsupported'))
        self.assertEqual(len(client.sent), 2)
        self.assertNotIn('forecast', client.sent[-1]['objectives'][0])


if __name__ == '__main__':
    unittest.main()
