"""growth.py run weekplan: next week's plan from content-engine's package, or one hold saying there is none.

The package here is a synthetic fixture: content-engine has not sent a real one. Control Center is the local stand-in.
Every word, id and digest is made up, and nothing leaves this process.
"""
import json
from pathlib import Path
import re
import tempfile
import unittest

try:
    from test_autonomy import CapableStandIn as StandIn
    from test_mix import ideas, inventory_of
except ImportError:  # run as tests.test_run_weekplan
    from tests.test_autonomy import CapableStandIn as StandIn
    from tests.test_mix import ideas, inventory_of

from engine import mix
from engine.run import maker, weekplan
from engine.run.invariants import check_lanes, load_authority

ROOT = Path(__file__).resolve().parents[1]
WEEK = '2026-11-09'
SATURDAY, SUNDAY = '2026-11-07T15:00:00Z', '2026-11-08T14:23:00Z'
MISSING = 'makeyourmindup:mixplan-missing:2026-W46'
SECRET = 'Synthetic caption that must never be logged.'


def package(finished=6, **extra):
    """content-engine's weekly package, synthetic: the first `finished` concepts of the week have their files."""
    first = mix.plan(inventory_of(0), WEEK, ideas(), urgency=4)
    mocks, files, captions = {}, {}, {}
    for n, concept in enumerate(first['concepts'][:finished]):
        digest = '%064x' % (5000 + n)
        mocks[concept['concept_id']] = {'claim': concept['claim'], 'mock_sha256': [digest]}
        files[digest] = 'SyntheticDriveFile%04d' % n
        captions[concept['concept_id']] = {p['channel']: {'words': SECRET} for p in concept['placements']}
    return dict({'schema': weekplan.SCHEMA, 'week_of': WEEK, 'ideas': ideas(), 'mocks': mocks, 'mock_files': files,
                 'mock_captions': captions}, **extra)


class WeekPlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cc = StandIn().__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.cc.__exit__()

    def setUp(self):
        self.cc.reports, self.cc.calls, self.cc.decisions = {}, [], []
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def run_it(self, given=None, now=SATURDAY, deliver=True):
        summary, code = weekplan.weekplan(given, self.cc.client(), now, deliver, ROOT, inventory_of(0),
                                          out_path=self.tmp / 'payload.json')
        self.assertNotIn(SECRET, json.dumps(summary), 'counts and codes only')
        self.assertNotIn('SyntheticDriveFile', json.dumps(summary))
        return summary, code

    def proposed(self):
        return [p for r in self.cc.reports.values() for p in r['proposals']]

    def test_a_package_becomes_the_plan_krish_reads_and_the_handoff_carries(self):
        summary, code = self.run_it(package())
        self.assertEqual((code, summary['plan'], summary['week']), (0, 'handed_off', '2026-W46'), summary)
        self.assertEqual(summary['concepts']['ready'], 6)
        self.assertTrue(self.proposed())
        self.assertEqual({(p['stage'], p['wall']) for p in self.proposed()}, {('plan', 'strategy')}, 'a yes stays his')
        body = json.loads((self.tmp / 'payload.json').read_text(encoding='utf-8'))
        self.assertEqual(len(body['mock_files']), 6)
        # The Sunday check then finds the week planned and says nothing.
        before = len(self.cc.reports)
        summary, code = self.run_it(now=SUNDAY)
        self.assertEqual((code, summary['plan'], len(self.cc.reports)), (0, 'already_reported', before), summary)

    def test_no_package_by_sunday_is_one_hold_naming_content_engine_and_a_failed_run(self):
        summary, code = self.run_it(now=SUNDAY)
        self.assertEqual((code, summary['error'], summary['notice']), (1, 'no_package', 'told'), summary)
        report = self.cc.reports[MISSING]
        self.assertEqual((report['status'], report['proposals']), ('held', []), 'Krish has nothing to press')
        self.assertEqual(len(report['holds']), 1)
        self.assertIn('content-engine', report['holds'][0]['detail'])
        summary, code = self.run_it(now=SUNDAY)
        self.assertEqual((code, summary['notice'], len(self.cc.reports)), (1, 'already_told', 1), summary)

    def test_a_package_with_no_finished_asset_is_the_same_hold_and_proposes_nothing(self):
        summary, code = self.run_it(package(finished=0, mock_files={}, mock_captions={}))
        self.assertEqual((code, summary['error']), (1, 'no_finished_assets'), summary)
        self.assertEqual(self.proposed(), [])
        self.assertIn('no finished asset', self.cc.reports[MISSING]['holds'][0]['detail'])

    def test_the_maker_does_not_say_the_same_thing_twice(self):
        self.run_it(now=SUNDAY)
        self.assertIsNotNone(maker.cc_records.read_report(self.cc.client(), maker.no_plan_run_id('2026-W46')))

    def test_a_malformed_package_is_refused_with_a_code_and_nothing_is_reported(self):
        for given, code in ((package(schema='growth-week-package/2'), 'package_schema'),
                            (package(week_of='2026-11-10'), 'package_week_of'),
                            (package(captions=SECRET), 'package_fields'),
                            (package(ideas=[SECRET]), 'package_ideas'),
                            (package(mocks={'meme-meme-0': {'files': SECRET}}), 'package_mocks')):
            summary, exit_code = self.run_it(given)
            self.assertEqual((exit_code, summary['error']), (1, code), summary)
        self.assertEqual(self.cc.reports, {})

    def test_a_week_that_is_over_is_refused_by_the_handoff(self):
        summary, code = self.run_it(package(), now='2026-11-17T12:00:00Z')
        self.assertEqual((code, summary['error']), (1, 'payload_rejected_week_over'), summary)
        self.assertEqual(self.proposed(), [])

    def test_a_dry_run_reports_nothing(self):
        for given, now in ((package(), SATURDAY), (None, SUNDAY)):
            self.run_it(given, now, deliver=False)
        self.assertEqual(self.cc.reports, {})

    def test_the_week_it_checks_is_always_the_next_one(self):
        for now, monday in (('2026-12-27T14:23:00Z', '2026-12-28'), ('2027-01-03T14:23:00Z', '2027-01-04'),
                            ('2026-12-28T14:23:00Z', '2027-01-04')):
            self.assertEqual(weekplan.next_monday(weekplan.instant(now)).isoformat(), monday)

    def test_the_command_refuses_a_missing_key_and_an_unreadable_file(self):
        said = []

        def no_key():
            raise weekplan.ProtocolError('missing_token')
        self.assertEqual(weekplan.main(['weekplan', '--deliver'], make_cc=no_key, out=said.append), 1)
        self.assertEqual(json.loads(said[-1])['error'], 'control_center_missing_token')
        self.assertEqual(weekplan.main(['weekplan', '--package', str(self.tmp / 'none.json')], out=said.append), 1)
        self.assertEqual(json.loads(said[-1])['error'], 'package_payload_unreadable')
        (self.tmp / 'null.json').write_text('null', encoding='utf-8')
        self.assertEqual(weekplan.main(['weekplan', '--package', str(self.tmp / 'null.json')], out=said.append), 1,
                         'an empty package is never the Sunday check')

    def test_the_workflow_holds_one_key_reads_only_and_logs_nothing_private(self):
        text = (ROOT / '.github' / 'workflows' / 'mix-plan.yml').read_text(encoding='utf-8')
        for needle in ("cron: '23 14 * * 0'", 'types: [growth-week-package]', 'contents: read', 'group: mix-plan',
                       'persist-credentials: false', 'python growth.py run weekplan "$@"'):
            self.assertIn(needle, text)
        self.assertEqual(set(re.findall(r'secrets\.(\w+)', text)), {'CONTROL_CENTER_ENGINE_TOKEN'})
        for banned in ('upload-artifact', 'set -x', 'contents: write', 'client_payload }}', 'anthropic', 'claude'):
            self.assertNotIn(banned, text.lower())
        lanes = json.loads((ROOT / 'lanes.json').read_text(encoding='utf-8'))
        job = next(j for j in lanes['jobs'] if j['id'] == 'mix-plan')
        self.assertEqual((job['lane'], job['secrets']), ('L0_code', ['CONTROL_CENTER_ENGINE_TOKEN']))
        self.assertEqual(check_lanes(lanes, load_authority(), ROOT), [])


if __name__ == '__main__':
    unittest.main()
