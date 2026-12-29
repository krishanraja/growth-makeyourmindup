"""The scheduled measure job (`growth.py run measure auto`), against fakes only.

Every post, metric, channel and GA4 row here is synthetic. No test reaches
Buffer, Control Center or GitHub.
"""
import contextlib
import datetime as dt
import io
import re
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from engine import cc_loop
from engine.core import instant, read_json, write_json
from engine.control_center import CHANNELS_VERSION, validate_report
from engine.run import measure, measure_auto
from engine.run.measure_auto import NEW_CHANNEL, verdicts
from engine.buffer_channels import BUFFER_CHANNEL_ID
from engine.run.release import BUFFER_NAME
from test_control_center import StandIn, TOKEN

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / 'tests' / 'fixtures' / 'ga4'
NOW = '2026-11-05T13:00:00Z'
LINK = ('https://home.makeyourmindup.ai/p/synthetic-piece?utm_source={src}&utm_medium=organic'
        '&utm_campaign=growth&utm_content={content}')
SERVICES = {'substack-notes': 'substack', 'threads': 'threads', 'x': 'twitter', 'instagram': 'instagram',
            'facebook': 'facebook', 'tiktok': 'tiktok', 'youtube': 'youtube', 'linkedin': 'linkedin'}


def channel_id(n):
    return '{:024x}'.format(0xabc000 + n)


# The pinned Buffer channelIds (engine/buffer_channels.py): main's channel lock refuses any other.
CHANNEL_IDS = dict(BUFFER_CHANNEL_ID)


def post(n, cid, days_ago, impressions=None, text='TEST FIXTURE ONLY. A synthetic post.', via='api', with_metrics=True,
         channel=None):
    sent = instant(NOW) - dt.timedelta(days=days_ago)
    item = {'id': '{:024x}'.format(0xf00000 + n), 'status': 'sent', 'via': via, 'text': text,
            'sentAt': sent.strftime('%Y-%m-%dT%H:%M:%S.000Z'),
            'channelId': CHANNEL_IDS.get(cid, channel_id(99)), 'channelService': SERVICES.get(cid, 'threads'),
            'channel': channel or {'id': CHANNEL_IDS[cid], 'name': BUFFER_NAME[cid], 'service': SERVICES[cid],
                                   'isDisconnected': False, 'isLocked': False}}
    if with_metrics:
        item['metrics'] = [] if impressions is None else [
            {'type': 'impressions', 'value': float(impressions), 'unit': 'count'},
            {'type': 'engagementRate', 'value': 3.5, 'unit': 'percentage'}]
    return item


class FakeBuffer:
    """list_posts and get_post, the whole interface the measure job needs."""

    def __init__(self, posts, details=None):
        self.posts, self.details = posts, details or {}
        self.calls = []

    def list_posts(self, status, since):
        self.calls.append(('list_posts', status, since))
        return {'edges': [{'node': p} for p in self.posts]}

    def get_post(self, post_id):
        self.calls.append(('get_post', post_id))
        return self.details[post_id]


def x_history(values, start=20):
    """Settled X posts, one a day, oldest first, more than 14 days into the channel."""
    return [post(100 + i, 'x', start - i, v) for i, v in enumerate(values)]


class VerdictRuleTests(unittest.TestCase):
    def setUp(self):
        self.now = instant(NOW)

    def read(self, posts):
        from engine.run.buffer_reads import sent_posts
        return sent_posts(FakeBuffer(posts), self.now - dt.timedelta(days=56), self.now)['posts']

    def by_id(self, posts):
        """Engagement results by post id: since 12 November they are supporting evidence beside the subscriber
        verdict, which needs Control Center's GA4 rows (SubscriberVerdictTests)."""
        results, channels = verdicts(self.read(posts), NOW)
        return {r['post_id']: r['engagement'] for r in results}, channels

    def test_works_neutral_and_fails_against_the_channels_own_median(self):
        history = x_history([100, 100, 100, 100, 100, 100])
        results, channels = self.by_id(history + [post(1, 'x', 3, 200), post(2, 'x', 4, 100), post(3, 'x', 5, 40)])
        self.assertEqual(results[post(1, 'x', 3)['id']]['verdict'], 'works')
        self.assertEqual(results[post(2, 'x', 4)['id']]['verdict'], 'neutral')
        self.assertEqual(results[post(3, 'x', 5)['id']]['verdict'], 'fails')
        self.assertEqual(results[post(1, 'x', 3)['id']]['reason'], 'association, not cause')
        self.assertEqual(channels['x']['indicator'], 'impressions')

    def test_sends_and_saves_per_reach_reach_the_report_as_a_hypothesis(self):
        """W2.8: the snackable lane's measure is in the report, never a zero for what is not shown."""
        posts = [{'post_id': 'a', 'channel': 'instagram', 'metrics': {'shares': 3, 'saves': 6, 'reach': 1000}},
                 {'post_id': 'b', 'channel': 'instagram', 'metrics': {'shares': 1, 'reach': 1000}},
                 {'post_id': 'c', 'channel': 'youtube', 'metrics': {'views': 900}},
                 {'post_id': 'd', 'channel': 'threads', 'metrics': None}]
        lines, out = measure_auto.share_part(posts)
        self.assertEqual(out['instagram']['sends_per_1000_reached'], 2.0)
        self.assertEqual(out['instagram']['saves_per_1000_reached'], 6.0)
        self.assertEqual(out['instagram']['saves_posts_shown'], 1)
        self.assertIsNone(out['youtube']['sends_per_1000_reached'])
        self.assertIn('youtube: sends not shown; saves not shown', ' '.join(lines))
        self.assertIn('hypothesis', lines[-1])
        self.assertFalse(any('%' in line for line in lines))
        self.assertEqual(measure_auto.share_part([]), ([], {}))

    def test_window_not_elapsed_and_thin_history_are_insufficient(self):
        young = post(1, 'x', 1, 500)  # X is judged at 48 hours
        results, _ = self.by_id(x_history([100] * 6) + [young])
        self.assertEqual(results[young['id']]['verdict'], 'insufficient')
        self.assertIn('window', results[young['id']]['reason'])
        results, _ = self.by_id(x_history([100] * 4) + [post(2, 'x', 3, 500)])
        self.assertEqual(results[post(2, 'x', 3)['id']]['verdict'], 'insufficient')
        self.assertIn('fewer than', results[post(2, 'x', 3)['id']]['reason'])

    def test_a_new_channel_stays_insufficient_for_fourteen_days(self):
        threads = [post(200 + i, 'threads', 13 - i, 100 if i else 900) for i in range(10)]
        results, channels = self.by_id(threads)
        self.assertTrue(channels['threads']['new'])
        self.assertEqual({r['verdict'] for r in results.values()}, {'insufficient'})
        self.assertEqual({r['reason'] for r in results.values()}, {NEW_CHANNEL})
        # Day 15 of the same channel: verdicts are given.
        later = [post(200 + i, 'threads', 15 - i, 100 if i else 900) for i in range(10)]
        results, channels = self.by_id(later)
        self.assertFalse(channels['threads']['new'])
        self.assertEqual(results[later[0]['id']]['verdict'], 'works')

    def test_a_zero_median_gives_no_verdict(self):
        results, _ = self.by_id(x_history([0] * 6) + [post(1, 'x', 3, 5)])
        self.assertEqual(results[post(1, 'x', 3)['id']]['verdict'], 'insufficient')

    def test_only_this_engines_pinned_channels_and_no_imported_posts(self):
        other = {'id': channel_id(77), 'name': 'another-venture', 'service': 'twitter',
                 'isDisconnected': False, 'isLocked': False}
        posts = [post(1, 'x', 3, 10), post(2, 'x', 3, 10, channel=other), post(3, 'x', 3, 10, via='network')]
        from engine.run.buffer_reads import sent_posts
        read = sent_posts(FakeBuffer(posts), self.now - dt.timedelta(days=56), self.now)
        self.assertEqual([p['post_id'] for p in read['posts']], [posts[0]['id']])
        self.assertEqual(read['imported'], 1)
        self.assertIn('threads', [m['channel'] for m in read['missing']])

    def test_metrics_come_from_get_post_only_when_the_list_has_none(self):
        bare = post(1, 'threads', 3, with_metrics=False)
        detail = dict(bare, metrics=[{'type': 'views', 'value': 7.0, 'unit': 'count'}])
        fake = FakeBuffer([bare, post(2, 'threads', 4, 9)], {bare['id']: detail})
        from engine.run.buffer_reads import sent_posts
        read = sent_posts(fake, self.now - dt.timedelta(days=56), self.now)
        self.assertEqual([c for c in fake.calls if c[0] == 'get_post'], [('get_post', bare['id'])])
        self.assertEqual(read['posts'][0]['metrics'], {'views': 7})
        # Percentages are never read as counts.
        self.assertNotIn('engagementRate', read['posts'][1]['metrics'])


LATER = '2026-11-20T13:00:00Z'


def covered_block(rows, through='2026-11-19', first='2026-10-23', skip=(), sources=None):
    """A synthetic web_analytics block whose daily capture ran every day from first to through, but skip."""
    start, end = dt.date.fromisoformat(first), dt.date.fromisoformat(through)
    days = [(start + dt.timedelta(days=n)).isoformat() for n in range((end - start).days + 1)]
    days = [d for d in days if d not in skip]
    rows = list(rows) + [(d, 'unrelated', 'page_view', 1) for d in days]
    return {'property': 'mymu', 'measurement_id': 'G-VC5V9LDE17', 'through': through, 'days': 28,
            'events': [{'name': 'synthetic_sign_up', 'key_event': False, 'count_28d': 1}],
            'rows': [{'date': d, 'dim_type': 'utm_content', 'value': '|'.join([c, (sources or {}).get(c, 'threads'), e]), 'sessions': n,
                      'users': n, 'key_events': 0} for d, c, e, n in rows],
            'coverage': {'complete': True, 'reason': None,
                         'dates': {'source_medium': days, 'landing_page': days, 'utm_content': days}}}


def sent(n, content=None, day='2026-11-10', impressions=50):
    words = 'TEST FIXTURE ONLY.' + ('' if content is None else ' ' + LINK.format(src='threads', content=content))
    return {'post_id': 'p%d' % n, 'channel': 'threads', 'sent_at': instant(day + 'T15:00:00Z'), 'words': words,
            'metrics': {'impressions': impressions}}


class SubscriberVerdictTests(unittest.TestCase):
    """Ruling (Krish, 2026-11-12): the engine judges posts by subscribers, not engagement."""

    def judge(self, posts, block, verified=True, now=LATER):
        config = read_json(FIX / 'config-verified.json')
        if not verified:
            config['events'] = {k: {'name': None, 'verified': False} for k in config['events']}
            config['verified_at'] = config['verified_from'] = None
        results, _ = verdicts(posts, now, block, config)
        return {r['post_id']: r for r in results}

    def test_a_sign_up_in_its_seven_days_works_and_engagement_never_decides(self):
        block = covered_block([('2026-11-11', 'placement_a', 'page_view', 4),
                               ('2026-11-11', 'placement_a', 'synthetic_sign_up', 1),
                               ('2026-11-12', 'placement_b', 'page_view', 40),
                               ('2026-11-18', 'placement_c', 'synthetic_sign_up', 1)])
        loud = sent(2, 'placement_b', impressions=90000)  # the most engagement, no sign-up
        late = sent(3, 'placement_c', day='2026-11-10')    # its sign-up came on day 9, outside its seven days
        results = self.judge([sent(1, 'placement_a', impressions=1), loud, late], block)
        self.assertEqual((results['p1']['verdict'], results['p1']['sign_ups'], results['p1']['basis']),
                         ('works', 1, 'subscribers'))
        self.assertEqual((results['p2']['verdict'], results['p2']['sessions']), ('fails', 40))
        self.assertEqual((results['p3']['verdict'], results['p3']['code']), ('insufficient', 'too_few_visits'))
        self.assertEqual(results['p3']['sign_ups'], 0)
        self.assertIn('engagement', results['p2'])

    def test_too_little_data_stays_insufficient_with_why(self):
        block = covered_block([('2026-11-11', 'placement_a', 'page_view', 3)])
        results = self.judge([sent(1, 'placement_a'), sent(2), sent(3, 'placement_s'), sent(4, 'placement_s'),
                              sent(5, 'placement_y', day='2026-11-18')], block)
        self.assertEqual(results['p1']['code'], 'too_few_visits')
        self.assertEqual(results['p2']['code'], 'no_tracked_link')
        self.assertEqual({results['p3']['code'], results['p4']['code']}, {'shared_link'})
        self.assertEqual(results['p5']['code'], 'not_seven_days')
        self.assertEqual({r['verdict'] for r in results.values()}, {'insufficient'})
        self.assertEqual(self.judge([sent(1, 'placement_a')], block, verified=False)['p1']['code'], 'event_unverified')
        self.assertEqual(self.judge([sent(1, 'placement_a')], None)['p1']['code'], 'ga4_unread')
        unread = covered_block([('2026-11-11', 'placement_a', 'page_view', 99)], skip=('2026-11-13',))
        self.assertEqual(self.judge([sent(1, 'placement_a')], unread)['p1']['code'], 'days_not_read')
        short = covered_block([('2026-11-11', 'placement_a', 'page_view', 99)], through='2026-11-14')
        self.assertEqual(self.judge([sent(1, 'placement_a')], short)['p1']['code'], 'days_not_read')
        started_late = covered_block([('2026-11-11', 'placement_a', 'page_view', 99)])
        started_late['coverage']['dates']['utm_content'] = ['2026-11-12']
        self.assertEqual(self.judge([sent(1, 'placement_a')], started_late)['p1']['code'], 'days_not_read')

    def test_instagram_gets_one_verdict_a_week_through_its_profile_link(self):
        from engine.run.measure_auto import profile_line, profile_verdict
        config = read_json(FIX / 'config-verified.json')
        reel = dict(sent(1), channel='instagram')  # 10 November; the week of 9 November, judged on the 20th

        def week(rows, posts=(reel,), sources={'bio': 'instagram'}, **kw):
            return profile_verdict(list(posts), kw.pop('now', LATER), covered_block(rows, sources=sources, **kw), config)
        came = [('2026-11-12', 'bio', 'synthetic_sign_up', 2), ('2026-11-12', 'bio', 'page_view', 9)]
        found = week(came)
        self.assertEqual((found['week_of'], found['posts'], found['verdict'], found['sign_ups']),
                         ('2026-11-09', 1, 'works', 2))
        self.assertIn('Instagram as a whole, week of 2026-11-09: works', profile_line(found))
        self.assertEqual(week([('2026-11-12', 'bio', 'page_view', 40)])['verdict'], 'fails')
        # Another channel's profile link, or a sign-up from the week before, is never Instagram's week.
        self.assertEqual(week(came, sources={'bio': 'tiktok'})['sign_ups'], 0)
        self.assertEqual(week([('2026-11-08', 'bio', 'synthetic_sign_up', 2)])['sign_ups'], 0)
        # A day nobody read is unknown, never zero; and a week with no post has nothing to judge.
        gap = week(came, skip=('2026-11-13',))
        self.assertEqual((gap['verdict'], gap['sign_ups']), ('insufficient', None))
        self.assertIn('no GA4 capture', gap['reason'])
        self.assertEqual(week(came, posts=(sent(1),))['reason'], 'no post went out that week')
        self.assertIsNone(profile_verdict([reel], LATER, None, config)['sign_ups'])

    def test_the_judge_rule_itself(self):
        from engine.run.measure import FAILS_AT_SESSIONS, judge_subscribers
        self.assertEqual(judge_subscribers(1, 0, 200)['verdict'], 'works')
        self.assertEqual(judge_subscribers(0, FAILS_AT_SESSIONS, 200)['verdict'], 'fails')
        self.assertEqual(judge_subscribers(0, FAILS_AT_SESSIONS - 1, 200)['verdict'], 'insufficient')
        self.assertEqual(judge_subscribers(0, None, 200)['verdict'], 'insufficient')
        self.assertEqual(judge_subscribers(5, 100, 100)['verdict'], 'insufficient')  # before its seven days
        self.assertEqual(judge_subscribers(5, 100, 200, covered=False)['verdict'], 'insufficient')
        self.assertEqual(judge_subscribers(None, None, 500, reason='why')['reason'], 'why')
        with self.assertRaises(ValueError):
            judge_subscribers(-1, 0, 200)


class MeasureJobTests(unittest.TestCase):
    def workspace(self, folder, block=True, verified=True):
        (Path(folder) / 'invariants').mkdir()
        config = read_json(FIX / 'config-verified.json')
        if not verified:
            config['events'] = {k: {'name': None, 'verified': False} for k in config['events']}
            config['verified_at'] = config['verified_from'] = None
        write_json(Path(folder) / 'invariants' / 'ga4.json', config)
        if block:
            write_json(Path(folder) / '.scratch/cc/web-analytics.json', read_json(FIX / 'directive-block.json'))

    def posts(self):
        threads = [post(300 + i, 'threads', 20 - i, 100) for i in range(7)]
        tracked = post(1, 'threads', 3, 400, text='TEST FIXTURE ONLY. ' + LINK.format(
            src='threads', content='placement_bdc6f7e80a42d61ec2b6'))
        note = post(2, 'substack-notes', 2, 50, text='TEST FIXTURE ONLY. ' + LINK.format(
            src='notes', content='placement_0a24e3f622234d0f452c'))
        return threads + [tracked, note]

    def run_main(self, argv, folder, buffer, make_client=None):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = measure_auto.main(argv, make_client=make_client, buffer=buffer, root=folder, out=print)
        return code, out.getvalue()

    def test_dry_run_reads_fakes_reports_locally_and_logs_only_counts(self):
        with tempfile.TemporaryDirectory() as folder:
            self.workspace(folder)
            fake = FakeBuffer(self.posts())
            code, text = self.run_main(['--now', NOW, '--mode', 'synthetic'], folder, (fake, None))
            self.assertEqual(code, 0, text)
            # By subscribers (Ruling, Krish, 2026-11-12): none of these posts has had its seven days yet.
            self.assertIn('measure: works=0 neutral=0 fails=0 insufficient=9', text)
            self.assertIn('no Control Center call', text)
            # Numbers stay in the report: no metric, session or sign-up figure reaches the log.
            # A figure is matched as a whole number: the report's sha256 is hex and may hold the digits by chance.
            # The cost line counts seconds of run time, which on a slow runner can itself read 400 (Windows CI,
            # 14 Nov 2026), so it is left out of this search.
            counted = '\n'.join(l for l in text.split('\n') if not l.startswith('Cost '))
            self.assertIsNone(re.search(r'\b400\b', counted))
            for private in ('impressions', 'sessions', 'placement_'):
                self.assertNotIn(private, text)
            report = validate_report(read_json(Path(folder) / '.scratch/cc/report-measure.json'))
            lines = ' | '.join(a['line'] for a in report['activity'])
            self.assertIn('Read 9 sent posts from Buffer on 2 of 7 pinned channels', lines)
            self.assertIn('GA4 joined on utm_content: 2 of 9 posts carry a tracked own link; 12 sessions on them; '
                          'sign-ups 3; paid subscriptions 1; coverage incomplete', lines)
            self.assertIn('Cost before this report:', lines)
            self.assertIn('threads: 8 posts; by sign-up signals works 0, neutral 0, fails 0, insufficient 8; engagement, '
                          'supporting only, on impressions at 48 hours, channel median 100 over 8 settled posts', lines)
            self.assertIn('Insufficient by sign-up signals because: no tracked own link 7, seven days not passed 2', lines)
            self.assertIn("Engagement against each post's own channel median, supporting evidence only: works 1, "
                          'neutral 7, fails 0, insufficient 1', lines)
            self.assertEqual(report['status'], 'ready')
            self.assertEqual(report['run_id'], 'makeyourmindup:2026-11-05:measure-1300Z')
            # The sent posts, then the scheduled ones (before they go out, engine/run/reconcile.py presend).
            self.assertEqual([c[:2] for c in fake.calls], [('list_posts', 'sent'), ('list_posts', 'scheduled')])

    def test_a_scheduled_post_with_no_route_is_held_before_it_goes_out(self):
        # gmymu-1 and gmymu-2 (audit, 14 Nov 2026): a session outside this repository scheduled X and Threads posts
        # with no route; the measure report holds each one, by channel and due time, before it goes out.
        scheduled = []
        for n, (cid, text) in enumerate((('x', 'TEST FIXTURE ONLY. No link.'),
                                         ('threads', 'TEST FIXTURE ONLY. ' + LINK.format(src='threads', content='s1')
                                          .replace('/p/synthetic-piece', '/subscribe').replace('organic', 'social')))):
            item = post(900 + n, cid, 0, with_metrics=False, text=text)
            item.update(status='scheduled', dueAt='2026-11-05T20:00:00.000Z')
            scheduled.append(item)
        with tempfile.TemporaryDirectory() as folder:
            self.workspace(folder)
            (Path(folder) / 'docs').mkdir()
            shutil.copy(ROOT / 'docs' / 'NORTH_STAR.md', Path(folder) / 'docs' / 'NORTH_STAR.md')
            shutil.copy(ROOT / 'intensity.json', Path(folder) / 'intensity.json')
            code, text = self.run_main(['--now', NOW, '--mode', 'synthetic'], folder,
                                       (FakeBuffer(self.posts() + scheduled), None))
            self.assertEqual(code, 0, text)
            report = validate_report(read_json(Path(folder) / '.scratch/cc/report-measure.json'))
            held = [h for h in report['holds'] if h['reason'].startswith('Scheduled post with no tracked')]
            self.assertEqual(len(held), 1, report['holds'])
            self.assertIn('x post due Thu 05 Nov 15:00 New York (20:00 UTC)', held[0]['detail'])
            lines = ' | '.join(a['line'] for a in report['activity'])
            self.assertIn('Before it goes out: 2 posts Buffer has scheduled', lines)
            self.assertNotIn('TEST FIXTURE', json.dumps(report['holds']))

    def test_signing_decision_20_never_stops_reading_a_frozen_channel(self):
        # Defect 1 of the 8 Dec review: decision 20 stops writes only. Signed, the measure job still reads and judges
        # threads (frozen) history, and the pre-send check still holds an X post scheduled with no route.
        from engine import buffer_channels
        scheduled = post(900, 'x', 0, with_metrics=False, text='TEST FIXTURE ONLY. No link.')
        scheduled.update(status='scheduled', dueAt='2026-11-05T20:00:00.000Z')
        with patch.object(buffer_channels, 'DECISION_20_SIGNED', '2026-11-01'), \
                tempfile.TemporaryDirectory() as folder:
            self.workspace(folder)
            (Path(folder) / 'docs').mkdir()
            shutil.copy(ROOT / 'docs' / 'NORTH_STAR.md', Path(folder) / 'docs' / 'NORTH_STAR.md')
            shutil.copy(ROOT / 'intensity.json', Path(folder) / 'intensity.json')
            code, text = self.run_main(['--now', NOW, '--mode', 'synthetic'], folder,
                                       (FakeBuffer(self.posts() + [scheduled]), None))
            self.assertEqual(code, 0, text)
            self.assertIn('measure: works=0 neutral=0 fails=0 insufficient=9', text)
            report = validate_report(read_json(Path(folder) / '.scratch/cc/report-measure.json'))
            lines = ' | '.join(a['line'] for a in report['activity'])
            self.assertIn('Read 9 sent posts from Buffer on 2 of 7 pinned channels', lines)
            self.assertNotIn('Buffer channel not pinned', json.dumps(report['holds']))
            held = [h for h in report['holds'] if h['reason'].startswith('Scheduled post with no tracked')]
            self.assertEqual(len(held), 1, report['holds'])

    def test_channel_recovery_is_distinct_from_wrong_account(self):
        instagram, facebook, wrong = (post(i, cid, 3, 5) for i, cid in enumerate(
            ['instagram', 'facebook', 'x'], start=600))
        instagram['channel']['isDisconnected'] = True
        facebook['channel']['isLocked'] = True
        wrong['channel']['id'] = channel_id(77)
        with tempfile.TemporaryDirectory() as folder:
            self.workspace(folder)
            fake = FakeBuffer(self.posts() + [instagram, facebook, wrong])
            code, text = self.run_main(['--now', NOW, '--mode', 'synthetic'], folder, (fake, None))
            self.assertEqual(code, 0, text)
            report = validate_report(read_json(Path(folder) / '.scratch/cc/report-measure.json'))
            holds = {h['reason']: h['detail'] for h in report['holds']}
            self.assertIn('instagram', holds['Buffer channel disconnected'])
            self.assertIn('facebook', holds['Buffer channel locked'])
            self.assertIn('x:', holds['Buffer channel not pinned'])
            self.assertIn('insufficient=9', text)
            self.assertNotIn(CHANNEL_IDS['facebook'], text)

    def test_without_buffer_it_still_runs_the_ga4_part(self):
        with tempfile.TemporaryDirectory() as folder:
            self.workspace(folder)
            code, text = self.run_main(['--now', NOW], folder, (None, 'Buffer not configured'))
            self.assertEqual(code, 0, text)
            self.assertIn('Buffer not configured', text)
            report = read_json(Path(folder) / '.scratch/cc/report-measure.json')
            self.assertIn('Buffer not configured', [h['reason'] for h in report['holds']])
            self.assertTrue(any(a['line'].startswith('GA4 per-post rows: 3 utm_content values') for a in report['activity']))

    def test_unverified_event_names_are_not_counted(self):
        with tempfile.TemporaryDirectory() as folder:
            self.workspace(folder, verified=False)
            self.run_main(['--now', NOW], folder, (FakeBuffer(self.posts()), None))
            lines = ' | '.join(a['line'] for a in read_json(Path(folder) / '.scratch/cc/report-measure.json')['activity'])
            self.assertIn('sign-ups not counted (refused: the sign_up event name is not verified', lines)

    def test_a_buffer_failure_is_held_by_name_and_fails_the_run(self):
        class Broken(FakeBuffer):
            def list_posts(self, status, since):
                raise RuntimeError('synthetic body that must not be printed')

        with tempfile.TemporaryDirectory() as folder:
            self.workspace(folder)
            code, text = self.run_main(['--now', NOW], folder, (Broken([]), None))
            self.assertEqual(code, 1)
            report = read_json(Path(folder) / '.scratch/cc/report-measure.json')
            self.assertEqual(report['status'], 'degraded')
            self.assertIn({'reason': 'Buffer could not be read', 'detail': 'RuntimeError'}, report['holds'])
            self.assertNotIn('synthetic body', json.dumps(report) + text)

    def test_deliver_reports_by_the_existing_path_with_a_readback(self):
        with StandIn() as stand, tempfile.TemporaryDirectory() as folder:
            self.workspace(folder, block=False)
            stand.directive_extra = {'web_analytics': read_json(FIX / 'directive-block.json')}
            # The report carries post_metrics (1.17.0), confirmed in capabilities before it is sent.
            stand.capabilities = {'schema_versions': ['1.0.0', CHANNELS_VERSION]}
            code, text = self.run_main(['--now', NOW, '--deliver', '--mode', 'synthetic'], folder,
                                       (FakeBuffer(self.posts()), None), make_client=lambda: stand.client())
            self.assertEqual(code, 0, text)
            self.assertIn('readback digest matches', text)
            self.assertIn('attempt succeeded', text)
            self.assertNotIn(TOKEN, text)
            attempts = [c['body'] for c in stand.posts('attempts')]
            self.assertEqual({a['command'] for a in attempts}, {'measure'})
            report = stand.posts('reports')[0]['body']
            self.assertIn('sign-ups 3', ' '.join(a['line'] for a in report['activity']))
            self.assertEqual(report['schema_version'], CHANNELS_VERSION)
            rows = report['post_metrics']
            self.assertTrue(rows and len(rows) <= 60)
            for row in rows:
                self.assertTrue(row['slot_id'].startswith('buffer:'))
                self.assertIsNone(row['proposal_id'])
                for key in ('reach', 'sends', 'saves', 'likes', 'comments'):
                    self.assertTrue(row[key] is None or (isinstance(row[key], int) and row[key] >= 0), row)
            # The directive's block is kept for the next local step too.
            self.assertTrue((Path(folder) / '.scratch/cc/web-analytics.json').is_file())

    def test_deliver_keeps_the_source_clock_after_the_measure_report(self):
        from engine.run import cc_records, source_clock
        with StandIn() as stand, tempfile.TemporaryDirectory() as folder:
            self.workspace(folder, block=False)
            stand.capabilities = {'schema_versions': ['1.0.0', CHANNELS_VERSION]}
            note = post(900, 'substack-notes', 9)
            note['metrics'] = [{'type': 'impressions', 'value': 208.0, 'unit': 'count'},
                               {'type': 'freeSubscriptions', 'value': 1.0, 'unit': 'count'},
                               {'type': 'reposts', 'value': 2.0, 'unit': 'count'}]
            code, text = self.run_main(['--now', NOW, '--deliver', '--mode', 'synthetic'], folder,
                                       (FakeBuffer(self.posts() + [note]), None), make_client=lambda: stand.client())
            self.assertEqual(code, 0, text)
            bodies = [c['body'] for c in stand.posts('reports')]
            self.assertTrue(bodies[0]['run_id'].endswith('measure-1300Z'))
            clock = [b for b in bodies if ':sourceclock:' in b['run_id']]
            self.assertEqual(len(clock), 1)
            value = cc_records.record_of(clock[0], source_clock.SCHEMA)
            mine = next(e for e in value['posts'] if e['post_id'] == note['id'])
            self.assertEqual(mine['counts'], {'freeSubscriptions': 1, 'reposts': 2, 'impressions': 208})
            self.assertEqual(value['totals']['substack-notes']['freeSubscriptions'], 1)
            self.assertIn('1 free subscriptions', ' '.join(a['line'] for a in bodies[0]['activity']))
            self.assertIn('source clock: recorded', text)
            self.assertNotIn('@', json.dumps(clock[0]))

    def test_existing_measure_commands_still_route(self):
        with patch.object(measure_auto, 'main', return_value=7) as auto:
            self.assertEqual(measure.main(['measure', 'auto', '--deliver']), 7)
            auto.assert_called_once_with(['--deliver'])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(measure.main(['measure', 'sources', '/nonexistent.json']), 1)


class WebAnalyticsSummaryTests(unittest.TestCase):
    def block(self):
        return read_json(FIX / 'directive-block.json')

    def test_summary_line_is_shape_only(self):
        line = cc_loop.web_analytics_line(cc_loop.web_analytics_summary(self.block()))
        self.assertEqual(line, 'web_analytics: rows source_medium=1 landing_page=0 utm_content=7; '
                               'coverage=incomplete (Per-post rows on 2 of 28 days, from 2026-11-03.); '
                               'events=page_view,synthetic_sign_up(key),synthetic_paid_subscription')
        for value in ('threads / organic', 'placement_', 'count_28d'):
            self.assertNotIn(value, line)
        activity = cc_loop.web_analytics_activity(cc_loop.web_analytics_summary(self.block()))
        self.assertTrue(activity.startswith('web_analytics for property mymu through 2026-11-04 over 28 days: rows'))

    def test_absent_and_unread_parts_are_said(self):
        self.assertEqual(cc_loop.web_analytics_line(cc_loop.web_analytics_summary(None)),
                         "web_analytics: not in today's directive")
        unread = dict(self.block(), rows=None, events=None, coverage={'complete': True, 'reason': None})
        self.assertEqual(cc_loop.web_analytics_line(cc_loop.web_analytics_summary(unread)),
                         'web_analytics: rows not read; coverage=complete; events=not read')

    def test_block_is_found_beside_or_inside_the_directive(self):
        block = self.block()
        self.assertEqual(cc_loop.web_analytics_block({'ok': True, 'web_analytics': block}), block)
        self.assertEqual(cc_loop.web_analytics_block({'ok': True, 'directive': {'web_analytics': block}}), block)
        self.assertIsNone(cc_loop.web_analytics_block({'ok': True, 'directive': {}}))

    def test_runner_keeps_the_block_and_logs_its_shape(self):
        from test_control_center import CliTests, NOW as CC_NOW
        helper = CliTests()
        with StandIn() as stand, tempfile.TemporaryDirectory() as folder:
            helper.workspace(folder)
            stand.directive_extra = {'web_analytics': self.block()}
            code, text = helper.capture(['cc', 'runner', '--deliver', '--mode', 'synthetic', '--now', CC_NOW], stand, folder)
            self.assertEqual(code, 0, text)
            self.assertIn('web_analytics: rows source_medium=1 landing_page=0 utm_content=7; coverage=incomplete', text)
            self.assertIn('Cost in all:', text)
            self.assertNotIn('threads / organic', text)
            self.assertEqual(read_json(Path(folder) / '.scratch/cc/web-analytics.json'), self.block())
            report = stand.posts('reports')[0]['body']
            lines = [a['line'] for a in report['activity']]
            self.assertTrue(any(line.startswith('Kept for the measure job: web_analytics for property mymu') for line in lines))
            self.assertTrue(any(line.startswith('Cost before this report:') for line in lines))

    def test_backup_runner_reports_under_its_own_run_id(self):
        from test_control_center import CliTests, NOW as CC_NOW
        helper = CliTests()
        with StandIn() as stand, tempfile.TemporaryDirectory() as folder:
            helper.workspace(folder)
            code, text = helper.capture(['cc', 'runner', '--deliver', '--backup', '--mode', 'synthetic', '--now', CC_NOW],
                                        stand, folder)
            self.assertEqual(code, 0, text)
            self.assertIn("web_analytics: not in today's directive", text)
            self.assertEqual(stand.posts('reports')[0]['body']['run_id'], 'makeyourmindup:2026-10-17:runner-backup')


if __name__ == '__main__':
    unittest.main()
