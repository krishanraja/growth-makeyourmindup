"""growth.py run weekplan: next week's plan from content-engine's package, or one hold saying there is none.

The package here is a synthetic fixture: content-engine has not sent a real one. Control Center is the local stand-in.
Every word, id and digest is made up, and nothing leaves this process.
"""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest import mock

try:
    from test_autonomy import CapableStandIn as StandIn
    from test_mix import ideas, inventory_of
except ImportError:  # run as tests.test_run_weekplan
    from tests.test_autonomy import CapableStandIn as StandIn
    from tests.test_mix import ideas, inventory_of

from engine import mix
from engine.run import maker, weekplan
from engine.run.board_tick import Board, BoardError
from engine.run.invariants import check_lanes, load_authority

ROOT = Path(__file__).resolve().parents[1]
WEEK = '2026-11-09'
SATURDAY, SUNDAY = '2026-11-07T15:00:00Z', '2026-11-08T14:23:00Z'
MONDAY = '2026-11-09T19:23:00Z'
MISSING = 'makeyourmindup:mixplan-missing:2026-W46'
LINK = 'https://files.example/week.json'
SECRET = 'Synthetic caption that must never be logged.'


class FakeBoard:
    """content-engine's board: each read takes the next answer, a package or an error, and the last one repeats."""

    def __init__(self, *answers):
        self.answers, self.asked = list(answers), []

    def week_package(self, monday):
        self.asked.append(monday)
        answer = self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
        if isinstance(answer, Exception):
            raise answer
        return answer


def package(finished=6, **extra):
    """content-engine's weekly package, synthetic: the first `finished` concepts of the week have their files,
    each one video with its cover time."""
    first = mix.plan(inventory_of(0), WEEK, ideas(), urgency=4)
    mocks, files, captions, covers = {}, {}, {}, {}
    for n, concept in enumerate(first['concepts'][:finished]):
        digest = '%064x' % (5000 + n)
        mocks[concept['concept_id']] = {'claim': concept['claim'], 'mock_sha256': [digest]}
        files[digest], covers[digest] = 'SyntheticDriveFile%04d' % n, 1000
        captions[concept['concept_id']] = {p['channel']: {'words': SECRET} for p in concept['placements']}
    return dict({'schema': weekplan.SCHEMA, 'week_of': WEEK, 'ideas': ideas(), 'mocks': mocks, 'mock_files': files,
                 'mock_captions': captions, 'mock_covers': covers}, **extra)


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

    def run_it(self, given=None, now=SATURDAY, deliver=True, fetch_bytes=None, **more):
        summary, code = weekplan.weekplan(given, self.cc.client(), now, deliver, ROOT, inventory_of(0),
                                          out_path=self.tmp / 'payload.json', fetch_bytes=fetch_bytes, **more)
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

    def test_sunday_reads_the_board_and_monday_reads_the_same_week_again(self):
        board = FakeBoard(package(finished=1), package())
        summary, code = self.run_it(now=SUNDAY, board=board)
        self.assertEqual((code, summary['plan'], summary['board'], summary['concepts']['ready']),
                         (0, 'handed_off', 'read', 1), summary)
        first = json.loads((self.tmp / 'payload.json').read_text(encoding='utf-8'))
        summary, code = self.run_it(now=MONDAY, board=board, again=True)
        self.assertEqual((code, summary['plan'], summary['concepts']['ready']), (0, 'handed_off', 6), summary)
        self.assertEqual(board.asked, [WEEK, WEEK], 'Monday reads the week that has begun, not the next one')
        second = json.loads((self.tmp / 'payload.json').read_text(encoding='utf-8'))
        self.assertEqual([(s['slot_id'], s['concept_id']) for s in first['slots']],
                         [(s['slot_id'], s['concept_id']) for s in second['slots']], 'no post moves between the reads')
        self.assertIn('makeyourmindup:mixplan:2026-W46:2', self.cc.reports)
        before = len(self.cc.reports)
        summary, code = self.run_it(now=MONDAY, board=board, again=True)
        self.assertEqual((code, len(self.cc.reports)), (0, before), 'the same package changes nothing')

    def test_no_package_on_the_board_is_the_sunday_hold_and_never_a_second_one_on_monday(self):
        for name in weekplan.NO_PACKAGE_CODES:
            self.cc.reports = {}
            board = FakeBoard(BoardError(name, 404))
            summary, code = self.run_it(now=SUNDAY, board=board)
            self.assertEqual((code, summary['error'], summary['notice'], len(board.asked)), (1, name, 'told', 1), summary)
            detail = self.cc.reports[MISSING]['holds'][0]['detail']
            self.assertIn(weekplan.WHY[name], detail)
            self.assertIn(weekplan.NEXT[name], detail)
            self.assertNotIn('nothing to press', detail, 'approving ideas, or turning it on, is his step')
            summary, code = self.run_it(now=MONDAY, board=board, again=True)
            self.assertEqual((code, summary['plan'], len(self.cc.reports)), (0, 'missing', 1), summary)

    def test_a_plan_already_made_stands_when_the_board_has_none_or_nothing_finished(self):
        self.run_it(package())
        before = len(self.cc.reports)
        for answer in (BoardError('week_package_not_found', 404), package(finished=0, mock_files={}, mock_captions={})):
            summary, code = self.run_it(now=SUNDAY, board=FakeBoard(answer))
            self.assertEqual((code, summary['plan'], len(self.cc.reports)), (0, 'already_reported', before), summary)

    def test_a_board_that_could_not_be_read_is_never_told_as_no_package(self):
        waits = []
        board = FakeBoard(BoardError('ideas_unavailable', 503), BoardError('board_timeout'), package())
        summary, code = self.run_it(now=SUNDAY, board=board, sleep=waits.append)
        self.assertEqual((code, summary['plan'], tuple(waits)), (0, 'handed_off', weekplan.READ_WAITS), summary)
        self.cc.reports = {}
        for error, reads in ((BoardError('board_store_unavailable', 503), 3), (BoardError('unauthorized', 401), 1),
                             (BoardError('board_not_found', 404), 1), (BoardError('week_package_too_large', 500), 1)):
            board = FakeBoard(error)
            summary, code = self.run_it(now=SUNDAY, board=board, sleep=waits.append)
            self.assertEqual((code, summary['error'], len(board.asked)), (1, error.code, reads), summary)
        summary, code = self.run_it(now=SUNDAY, board=FakeBoard(package(week_of='2026-11-16')))
        self.assertEqual((code, summary['error']), (1, 'package_week_of'), 'another week is never built as this one')
        self.assertEqual(self.cc.reports, {}, 'a failed read says nothing to Krish about a missing package')

    def test_the_board_read_is_one_get_of_the_week(self):
        asked, board = [], Board('synthetic-token')
        board._request = lambda *call: asked.append(call) or {}
        board.week_package(WEEK)
        self.assertEqual(asked, [('GET', '/api/board/' + WEEK + '/week-package')])

    def test_the_command_reads_the_board_only_when_no_package_is_given(self):
        said, board = [], FakeBoard(BoardError('week_package_off', 404))
        weekplan.main(['weekplan', '--again', '--now', MONDAY], make_board=lambda: board, out=said.append)
        self.assertEqual((board.asked, json.loads(said[-1])['board']), ([WEEK], 'week_package_off'))
        path = self.tmp / 'given.json'
        path.write_text(json.dumps(package(schema='x')), encoding='utf-8')
        weekplan.main(['weekplan', '--package', str(path)], make_board=lambda: board, out=said.append)
        self.assertEqual(len(board.asked), 1)

    def test_the_monday_read_keeps_its_week_when_github_starts_it_late(self):
        for now in ('2026-12-28T19:23:00Z', '2026-12-29T03:00:00Z', '2026-12-29T09:00:00Z'):
            self.assertEqual(weekplan.this_monday(weekplan.instant(now)).isoformat(), '2026-12-28')

    def test_a_malformed_package_is_refused_with_a_code_and_nothing_is_reported(self):
        for given, code in ((package(schema='growth-week-package/2'), 'package_schema'),
                            (package(week_of='2026-11-10'), 'package_week_of'),
                            (package(captions=SECRET), 'package_fields'),
                            (package(mock_captions=[SECRET]), 'package_maps'),
                            (package(ideas=[SECRET]), 'package_ideas'),
                            (package(mocks={'meme-meme-0': {'files': SECRET}}), 'package_mocks')):
            summary, exit_code = self.run_it(given)
            self.assertEqual((exit_code, summary['error']), (1, code), summary)
        self.assertEqual(self.cc.reports, {})

    def linked(self, value, digest=None, **change):
        """The wake that names value by link, and the read that answers it."""
        data = json.dumps(value).encode('utf-8')
        wake = {'schema': weekplan.SCHEMA, 'week_of': WEEK,
                'package': {'url': LINK, 'sha256': digest or hashlib.sha256(data).hexdigest()}}

        def read(url, cap):
            self.assertEqual((url, cap), (LINK, weekplan.MAX_PACKAGE_BYTES))
            return data
        return dict(wake, **change), read

    def test_a_full_week_comes_by_link_and_makes_the_same_plan(self):
        whole = package()
        for by_channel in whole['mock_captions'].values():
            by_channel['tiktok'] = {}  # content-engine may still write one; the plan has no TikTok slot to put it in
            for entry in by_channel.values():
                entry['words'] = (SECRET + ' ') * 100
        self.run_it(whole)
        first = json.loads((self.tmp / 'payload.json').read_text(encoding='utf-8'))
        self.cc.reports = {}
        wake, read = self.linked(whole)
        self.assertGreater(len(json.dumps(whole)), 65535, 'too big for one wake')
        self.assertLess(len(json.dumps(wake)), 400)
        summary, code = self.run_it(wake, fetch_bytes=read)
        self.assertEqual((code, summary['plan']), (0, 'handed_off'), summary)
        self.assertEqual(json.loads((self.tmp / 'payload.json').read_text(encoding='utf-8')), first)

    def test_no_drive_id_or_address_reaches_the_public_log(self):
        """The whole command, on a good week, a broken one and an error nobody foresaw: codes only, no traceback."""
        good = package()
        wake, read = self.linked(good)
        broken = dict(good, mock_files={h: LINK for h in good['mock_files']})
        listed = dict(good, mock_covers=list(good['mock_files'].values()))

        def surprise(url, cap):
            raise RuntimeError('could not open ' + url)
        for given, reader in ((good, None), (wake, read), (broken, None), (listed, None), (wake, surprise)):
            path, out, err, said = self.tmp / 'p.json', io.StringIO(), io.StringIO(), []
            path.write_text(json.dumps(given), encoding='utf-8')
            self.cc.reports = {}
            with mock.patch.object(weekplan.buffer_api, 'download_bytes', reader or read), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                weekplan.main(['--package', str(path), '--now', SATURDAY, '--deliver', '--out', str(self.tmp / 'o.json')],
                              make_cc=self.cc.client, out=said.append, root=ROOT, inventory=inventory_of(0))
            log = out.getvalue() + err.getvalue() + ' '.join(said)
            self.assertEqual(len(said), 1, 'one line, whatever went wrong')
            for private in ('SyntheticDriveFile', 'files.example', SECRET):
                self.assertNotIn(private, log)
            self.assertNotIn('files.example', json.dumps(list(self.cc.reports.values())), 'no report keeps the address')

    def test_a_link_is_refused_with_a_code_and_never_guessed_at(self):
        def broken(code):
            def read(url, cap):
                raise weekplan.BufferError(code)
            return read
        good, read = self.linked(package())
        ref = good['package']
        for wake, reader, code in (
                (self.linked(package(), digest='0' * 64)[0], read, 'package_sha256_mismatch'),
                (dict(good, package=dict(ref, url='http://files.example/week.json')), read, 'package_url'),
                (dict(good, package=dict(ref, sha256='abc')), read, 'package_sha256'),
                (dict(good, ideas=[]), read, 'package_fields'),
                (dict(good, schema='growth-week-package/2'), read, 'package_schema'),
                (good, broken('asset_too_large'), 'package_too_large'),
                (good, broken('asset_download_failed'), 'package_unreadable'),
                (*self.linked(package(week_of='2026-11-16')), 'package_week_of'),
                (*self.linked([SECRET]), 'package_week_of'),
                # A file that is itself a link is not followed.
                (*self.linked(good), 'package_fields')):
            summary, exit_code = self.run_it(wake, fetch_bytes=reader)
            self.assertEqual((exit_code, summary['error']), (1, code), summary)
            self.assertNotIn('files.example', json.dumps(summary))
        self.assertEqual(self.cc.reports, {})

    def test_each_idea_is_planned_only_on_the_day_he_approved_it_for(self):
        days = {'meme-0': 'tue', 'meme-1': 'tue', 'meme-2': 'thu', 'news-0': 'sat', 'move-0': 'tue'}
        listed = [dict(i, day=days[i['idea_id']]) for i in ideas() if i['idea_id'] in days]
        past = inventory_of(3)
        carousel = mix.plan(past, WEEK, [])['concepts'][0]['concept_id']
        mocks = {carousel: {'claim': 'Synthetic claim.', 'mock_sha256': ['a' * 64], 'day': 'thu'}}
        planned = mix.plan(past, WEEK, listed, mocks)
        where = {}
        for slot in planned['slots']:
            if slot['concept_id']:
                where.setdefault(slot['concept_id'], []).append((slot['day'], slot['channel']))
        full = dict(zip(mix.ON_DAYS, mix.DAYS))
        for idea in listed:
            cid = mix.idea_pool([idea], idea['lane'], mix.load()['lanes'][idea['lane']], mix.week_days(WEEK))[0][0]['concept_id']
            self.assertEqual({day for day, _ in where[cid]}, {full[idea['day']]}, cid)
            self.assertEqual(len(where[cid]), len(set(where[cid])), 'once a channel')
        self.assertEqual({day for day, _ in where[carousel]}, {'Thursday'})
        # One slot a day on X: the first idea he approved for Tuesday has it, and the others are left off X.
        self.assertEqual([s['concept_id'] for s in planned['slots'] if s['channel'] == 'x' and s['day'] == 'Tuesday'],
                         ['meme-meme-0'])
        given = package(ideas=listed, mocks={'meme-meme-0': {'claim': 'Synthetic meme line 0.', 'mock_sha256': ['b' * 64],
                                                             'day': 'tue'}}, mock_files={}, mock_captions={})
        summary, code = self.run_it(given)
        self.assertEqual((code, summary['concepts']['ready']), (0, 1), 'the handoff takes the plan it makes: ' + str(summary))

    def test_a_day_that_is_not_a_posting_day_is_refused(self):
        planned = mix.plan(inventory_of(0), WEEK, [dict(ideas()[0], day='sun'), dict(ideas()[1], day=['tue'])])
        self.assertEqual([r['why'][:10] for r in planned['refused_ideas']], ['day is one'] * 2)
        for day in ('sun', None, 3):
            bad = package(mocks={'meme-meme-0': {'claim': 'x', 'mock_sha256': [], 'day': day}})
            self.assertEqual(self.run_it(bad)[0]['error'], 'package_mocks')

    def test_a_finished_idea_is_placed_only_where_its_files_can_go_and_a_video_goes_to_instagram_as_one(self):
        sha = lambda n: '%064x' % (7000 + n)
        said = lambda *channels: {c: {'words': SECRET} for c in channels}
        every = ('instagram', 'youtube', 'x')
        listed = [dict(i, day='tue') for i in ideas() if i['idea_id'] in ('meme-0', 'news-0', 'move-0', 'move-1')]
        mocks = {'level-up-move-0': [sha(1), sha(2)],  # a voiceover: one video and its cover picture
                 'level-up-move-1': [sha(n) for n in range(10, 15)],  # an explainer: five pictures
                 'positive-news-news-0': [sha(3)],  # a video whose caption for YouTube is missing
                 'meme-meme-0': [sha(4)]}  # a still
        given = package(ideas=listed, mocks={c: {'claim': 'Synthetic claim.', 'mock_sha256': m, 'day': 'tue'} for c, m in mocks.items()},
                        mock_files={s: 'SyntheticDriveFile' + s[-4:] for m in mocks.values() for s in m},
                        mock_covers={sha(1): 1000, sha(3): 1000},
                        mock_captions=dict({c: said(*every) for c in mocks}, **{'positive-news-news-0': said('instagram', 'x')}))
        self.assertEqual(weekplan.placements_that_fit(given), {
            'level-up-move-0': {'instagram': 'short-video', 'youtube': 'short-video', 'x': 'text'},
            'level-up-move-1': {'instagram': 'carousel', 'x': 'text'},
            'positive-news-news-0': {'instagram': 'short-video'},
            'meme-meme-0': {'instagram': 'meme', 'x': 'meme'}})
        summary, code = self.run_it(given)
        self.assertEqual((code, summary['plan'], summary['concepts']['ready']), (0, 'handed_off', 4), summary)
        body = json.loads((self.tmp / 'payload.json').read_text())
        placed = {c['concept_id']: {p['channel']: p['format'] for p in c['placements']} for c in body['concepts'] if c['mock_sha256']}
        self.assertEqual(placed['level-up-move-0'], {'instagram': 'short-video', 'youtube': 'short-video'}, 'X has one slot that day')
        self.assertEqual((placed['level-up-move-1'], placed['positive-news-news-0']), ({'instagram': 'carousel'}, {'instagram': 'short-video'}))
        line = 'Made as a video, so posted as one: Instagram short-video level-up-move-0; Instagram short-video positive-news-news-0.'
        self.assertIn(line, json.dumps(self.cc.reports), 'the plan he reads says so')
        self.assertNotIn('Made as a video', json.dumps(mix.plan(inventory_of(0), WEEK, ideas())), 'any other plan reads as before')
        # The same swap is refused where it is not one: a past piece's carousel, or a format that is no lane's.
        lanes = mix.load()['lanes']
        self.assertEqual(mix.lane_formats(lanes['repurposed_carousel'], 'instagram'), ('carousel',))
        self.assertEqual(mix.lane_formats(lanes['meme'], 'instagram'), ('meme',))
        self.assertEqual(mix.lane_formats(lanes['level_up'], 'x'), ('text',))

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
        for needle in ("cron: '23 14 * * 0'", "cron: '23 19 * * 1'", "github.event.schedule == '23 19 * * 1'", 'types: [growth-week-package]', 'contents: read', 'group: mix-plan',
                       'persist-credentials: false', 'python growth.py run weekplan "$@"'):
            self.assertIn(needle, text)
        self.assertEqual(set(re.findall(r'secrets\.(\w+)', text)), {'CONTROL_CENTER_ENGINE_TOKEN', 'GROWTH_WRITEBACK_TOKEN'})
        for banned in ('upload-artifact', 'set -x', 'contents: write', 'client_payload }}', 'anthropic', 'claude'):
            self.assertNotIn(banned, text.lower())
        lanes = json.loads((ROOT / 'lanes.json').read_text(encoding='utf-8'))
        job = next(j for j in lanes['jobs'] if j['id'] == 'mix-plan')
        self.assertEqual((job['lane'], job['secrets']), ('L0_code', ['CONTROL_CENTER_ENGINE_TOKEN', 'GROWTH_WRITEBACK_TOKEN']))
        self.assertEqual(check_lanes(lanes, load_authority(), ROOT), [])


if __name__ == '__main__':
    unittest.main()
