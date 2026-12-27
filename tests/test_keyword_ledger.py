"""The keyword ledger and the keyword DM's links (the plan Krish approved on 8 Dec 2026, M1 and M2).

The cover counter read through Control Center, joined to specs/keywords.json's armed posts, Buffer's sent posts and
GA4; `growth.py link dm <piece id>`. Every post, count and id here is synthetic. No test reaches Buffer, ManyChat,
Control Center or the cover site.
"""
import contextlib
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import growth  # noqa: E402
from engine import route  # noqa: E402
from engine.control_center import validate_report  # noqa: E402
from engine.core import read_json  # noqa: E402
from engine.run import cli, measure, measure_auto  # noqa: E402

FIX = ROOT / 'tests' / 'fixtures' / 'ga4'
NOW = '2026-12-18T18:00:00Z'
PIECE = 'engine:2026-12-14:synthetic'
SRC = 'dmb-1214'
CONTENT = 'engine-2026-12-14-synthetic-dmb-1214'
POST_ID = 'f00000000000000000000001'
SHA = 'a' * 64


def armed(**change):
    row = {'keyword': 'BRIEF', 'channel': 'instagram', 'piece_id': PIECE, 'src': SRC, 'utm_content': CONTENT,
           'dm_sha256': SHA, 'automation': 'BRIEF ' + PIECE + ' 2026-12-14', 'status': 'active',
           'buffer_post_id': POST_ID, 'armed_on': '2026-12-14'}
    row.update(change)
    return row


def counter(rows, complete=True, start='2026-12-12', end='2026-12-18'):
    return {'directive': {'features': {'site_counts': True},
                          'site_counts': {'from_day': start, 'to_day': end, 'read_on': '2026-12-18T17:00:00Z',
                                          'complete': complete, 'reason': None if complete else 'two days not read',
                                          'rows': rows}}}


ROWS = [
    {'day': '2026-12-14', 'event': 'go:subscribe', 'from_door': 'ig', 'src': SRC, 'n': 2},
    {'day': '2026-12-15', 'event': 'go:subscribe', 'from_door': 'ig', 'src': SRC, 'n': 1},
    {'day': '2026-12-15', 'event': 'signup', 'from': 'ig', 'src': SRC, 'n': 1},
    {'day': '2026-12-15', 'event': 'visit', 'from': 'ig', 'src': SRC, 'n': 4},
    {'day': '2026-12-13', 'event': 'go:subscribe', 'from': 'ig', 'src': SRC, 'n': 9},  # before it was armed
    {'day': '2026-12-15', 'event': 'go:subscribe', 'from': 'fb', 'src': 'dmf-1215', 'n': 1},
    {'day': '2026-12-15', 'event': 'go:subscribe', 'from': 'ig', 'src': 'bio', 'n': 5},
    {'day': '2026-12-16', 'event': 'signup', 'from': 'mym', 'src': 'none', 'n': 3},
]


def root_with(rows):
    """A copy of the repository's specs/keywords.json and intensity.json in a temp root, with armed_posts set."""
    tmp = tempfile.mkdtemp()
    (Path(tmp) / 'specs').mkdir()
    value = read_json(ROOT / 'specs' / 'keywords.json')
    value['armed_posts'] = rows
    (Path(tmp) / 'specs' / 'keywords.json').write_text(json.dumps(value), encoding='utf-8')
    shutil.copy(ROOT / 'intensity.json', Path(tmp) / 'intensity.json')
    shutil.copytree(ROOT / 'invariants', Path(tmp) / 'invariants')
    return tmp


def ga4_block():
    block = read_json(FIX / 'directive-block.json')
    block['rows'] = [
        {'date': '2026-12-15', 'dim_type': 'utm_content', 'value': CONTENT + '|ig|page_view', 'sessions': 3,
         'users': 3, 'key_events': 0},
        {'date': '2026-12-15', 'dim_type': 'utm_content', 'value': CONTENT + '|ig|synthetic_sign_up', 'sessions': 1,
         'users': 1, 'key_events': 1}]
    return block


def sent(views=80, comments=4):
    return [{'post_id': POST_ID, 'channel': 'instagram', 'sent_at': '2026-12-14T15:00:00Z', 'words': 'A Reel.',
             'metrics': {'views': views, 'comments': comments}}]


class DmLinkTests(unittest.TestCase):
    def test_both_links_are_counted_at_from_and_src_and_marked_not_live(self):
        links = route.dm_links(PIECE, 'https://makeyourmindup.ai/p/synthetic', '2026-12-14')
        self.assertEqual((links['from'], links['src'], links['utm_content']), ('ig', SRC, CONTENT))
        self.assertEqual(links['subscribe_link'], 'https://makeyourmindup.ai/go/subscribe?from=ig&src=dmb-1214'
                                                  '&utm_content=' + CONTENT)
        self.assertEqual(links['article_link'], 'https://makeyourmindup.ai/p/synthetic?from=ig&src=dmb-1214')
        self.assertFalse(links['live'])  # counted_route_live is off in the committed intensity.json
        self.assertEqual(links['why'], route.DM_NOT_LIVE)
        self.assertLessEqual(len(links['src']), route.SRC_MAX)

    def test_facebook_takes_its_own_door_and_other_channels_none(self):
        links = route.dm_links(PIECE, 'https://makeyourmindup.ai/p/synthetic', '2026-12-15', channel='facebook')
        self.assertEqual((links['from'], links['src']), ('fb', 'dmf-1215'))
        with self.assertRaises(ValueError):
            route.dm_links(PIECE, 'https://makeyourmindup.ai/p/synthetic', '2026-12-15', channel='threads')

    def test_an_article_off_the_counted_host_or_already_tagged_is_refused(self):
        for bad in ('https://home.makeyourmindup.ai/p/synthetic', 'http://makeyourmindup.ai/p/synthetic',
                    'https://makeyourmindup.ai/', 'https://makeyourmindup.ai/go/subscribe',
                    'https://makeyourmindup.ai/p/synthetic?utm_source=x', 'https://makeyourmindup.ai/p/a?src=bio',
                    'https://user@makeyourmindup.ai/p/a', 'not a url'):
            with self.assertRaises(ValueError, msg=bad):
                route.dm_article_url(bad, 'instagram', SRC)

    def test_a_bad_day_or_piece_id_is_refused(self):
        for piece, day in ((PIECE, '2026-02-30'), (PIECE, '14 Dec'), ('', '2026-12-14'), ('a b', '2026-12-14'),
                           ('x' * 70, '2026-12-14')):
            with self.assertRaises(ValueError, msg=piece + ' ' + day):
                route.dm_links(piece, 'https://makeyourmindup.ai/p/synthetic', day)

    def test_the_verb_prints_both_links_read_only(self):
        lines = []
        code = cli.link(['dm', PIECE, '--article', 'https://makeyourmindup.ai/p/synthetic', '--day', '2026-12-14'],
                        out=lines.append)
        self.assertEqual(code, 0)
        self.assertEqual(lines[0], 'ARTICLE_LINK   https://makeyourmindup.ai/p/synthetic?from=ig&src=dmb-1214')
        self.assertTrue(lines[1].startswith('SUBSCRIBE_LINK https://makeyourmindup.ai/go/subscribe?from=ig&src=dmb-1214'))
        self.assertEqual(lines[-1], route.DM_NOT_LIVE)
        bad = []
        self.assertEqual(cli.link(['dm', PIECE, '--article', 'https://home.makeyourmindup.ai/p/a'], out=bad.append), 1)

    def test_growth_link_dm_reaches_the_verb_and_the_old_link_verb_stays(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = growth.main(['link', 'dm', PIECE, '--article', 'https://makeyourmindup.ai/p/synthetic', '--day',
                                '2026-12-14', '--json'])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out.getvalue())['src'], SRC)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = cli.main(['link', 'dm', PIECE, '--article', 'https://makeyourmindup.ai/p/synthetic'])
        self.assertEqual(code, 0)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                growth.main(['link', 'https://makeyourmindup.ai/p/a', 'nowhere', 'nothing'])  # the old verb's own check


class CounterTests(unittest.TestCase):
    def test_not_served_is_unknown_with_why(self):
        self.assertEqual(measure.counter_block({'directive': {'features': {}}}), (None, measure.COUNTER_OFF))
        self.assertEqual(measure.counter_block(None), (None, measure.NO_DIRECTIVE))
        block, why = measure.counter_block({'directive': {'features': {'site_counts': True}}})
        self.assertIsNone(block)
        self.assertIn('no site_counts block', why)

    def test_a_served_block_is_read_and_malformed_rows_left_out(self):
        rows = ROWS + [{'day': '2027-01-01', 'event': 'signup', 'from': 'ig', 'src': SRC, 'n': 1},
                       {'day': '2026-12-15', 'event': 'signup', 'from': 'ig', 'src': SRC, 'n': -1},
                       {'day': '2026-12-15', 'event': 'signup', 'from': 'ig', 'src': 'Bad Src', 'n': 1}, 'junk']
        block, why = measure.counter_block(counter(rows))
        self.assertIsNone(why)
        self.assertEqual((len(block['rows']), block['dropped'], block['complete']), (len(ROWS), 4, True))
        for broken in ({'from_day': '2026-12-18', 'to_day': '2026-12-12', 'rows': []},
                       {'from_day': '2026-02-30', 'to_day': '2026-12-12', 'rows': []},
                       {'from_day': '2026-12-12', 'to_day': '2026-12-18'}):
            self.assertIsNone(measure.counter_from(broken)[0])

    def test_sign_ups_on_the_site_itself_are_said_apart_and_credited_to_no_post(self):
        from engine import route
        rows = ROWS + [{'day': '2026-12-16', 'event': 'signup', 'from': 'mym', 'src': 'site-sheet', 'n': 2}]
        line = measure.counter_line(measure.counter_block(counter(rows))[0], None)
        self.assertIn('signup on the site itself, credited to no post, 5', line)
        self.assertNotIn('mym', line.split('by from: ')[1].split(';')[0])
        self.assertNotIn(measure.SITE_DOOR, route.CHANNEL_BY_FROM)

    def test_our_own_test_sign_up_is_left_out_and_said(self):
        # The site's counter recorded one test of the first-screen box on 26 December 2026 as a reader.
        def line(rows):
            block, why = measure.counter_from({'from_day': '2026-12-20', 'to_day': '2026-12-27', 'complete': True,
                                               'rows': rows})
            self.assertIsNone(why)
            with mock.patch.object(measure, 'SIGNUPS_NOT_COUNTED', ()):
                return measure.counter_line(block, None)
        row = {'day': '2026-12-26', 'event': 'signup', 'from': 'mym', 'src': 'site-first', 'n': 3}
        self.assertIn('signup 2 (requests Substack accepted, not subscribers);', line([row]))
        self.assertIn('credited to no post, 2; 1 of our own test sign-ups left out', line([row]))
        self.assertIn('credited to no post, 4; 2 of our own test sign-ups left out', line([row, dict(row, day='2026-12-27')]))
        # A day the test is not in, another place on the page and an empty read all stay as they are, never below zero.
        for other in ([dict(row, day='2026-12-25')], [dict(row, src='site-sheet')], []):
            self.assertNotIn('left out', line(other))
        self.assertIn('credited to no post, 0', line([]))
        self.assertIn('credited to no post, 0; 1 of', line([dict(row, n=1)]))

    def test_days_the_site_counted_no_sign_ups_are_not_measured_and_never_zero(self):
        # Every Subscribe button has opened Substack's own page since 27 December 2026 at 13:16 UTC.
        def read(start, end, rows=()):
            return measure.counter_from({'from_day': start, 'to_day': end, 'complete': True, 'rows': list(rows)})[0]
        self.assertEqual([measure.signups_stopped(*days) for days in (
            ('2026-12-20', '2026-12-26'), ('2026-12-21', '2026-12-28'), ('2026-12-27', '2026-12-30'),
            ('2026-12-28', '2027-01-03'))],
            [None, ('2026-12-27', False), ('2026-12-27', False), ('2026-12-27', True)])
        clicks = {'day': '2026-12-29', 'event': 'go:subscribe', 'from': 'ig', 'src': SRC, 'n': 2}
        before = {'day': '2026-12-25', 'event': 'signup', 'from': 'ig', 'src': SRC, 'n': 1}
        after = measure.counter_line(read('2026-12-28', '2027-01-03', [clicks]), None)
        self.assertIn('go:subscribe 2, signup not measured (', after)
        self.assertIn('ig 2/not measured;', after)
        self.assertIn('credited to no post, not measured', after)
        across = measure.counter_line(read('2026-12-24', '2026-12-30', [clicks, before]), None)
        self.assertIn('signup 1 (requests Substack accepted, not subscribers; the site stopped counting them on '
                      '2026-12-27, so later days are not measured, not zero)', across)
        self.assertLess(max(len(after), len(across)), 500, 'the line is cut at 500')
        cells = measure._counter_cells({'src': SRC, 'armed_on': '2026-12-24'}, read('2026-12-24', '2026-12-30', [clicks, before]),
                                       None, 'ig')
        self.assertEqual((cells['arrivals']['value'], cells['signups']['value']), (2, None))
        self.assertIn('not measured', cells['signups']['reason'])
        with mock.patch.object(measure, 'SIGNUPS_NOT_COUNTED', (('2026-12-27', '2027-01-06'),)):
            self.assertIsNone(measure.signups_stopped('2027-01-06', '2027-01-12'))
            self.assertEqual(measure.signups_stopped('2027-01-01', '2027-01-07'), ('2026-12-27', False))

    def test_the_counter_line_is_counts_only(self):
        block, _ = measure.counter_block(counter(ROWS))
        line = measure.counter_line(block, None)
        self.assertIn('go:subscribe 18, signup 4', line)
        self.assertIn('ig 17/1', line)
        self.assertIn('keyword DMs (src dmb-, dmf-) 13/1', line)
        self.assertEqual(measure.counter_line(None, measure.COUNTER_OFF), 'Cover counter: unknown, ' + measure.COUNTER_OFF)
        incomplete, _ = measure.counter_block(counter(ROWS, complete=False))
        self.assertIn('unknown, the read is incomplete (two days not read)', measure.counter_line(incomplete, None))


class ArmedPostTests(unittest.TestCase):
    def test_the_committed_file_arms_nothing(self):
        self.assertEqual(measure.armed_posts(), [])

    def test_a_good_row_is_read_and_a_bad_one_refused(self):
        tmp = root_with([armed()])
        self.addCleanup(shutil.rmtree, tmp)
        self.assertEqual(measure.armed_posts(tmp), [armed()])
        for bad in (armed(src='dmf-1214'), armed(src='dmb-12'), armed(utm_content='engine-other'),
                    armed(status='live'), armed(automation='BRIEF other 2026-12-14'), armed(keyword='SAVE'),
                    armed(dm_sha256='abc'), armed(armed_on=None), armed(buffer_post_id='x y'),
                    {k: v for k, v in armed().items() if k != 'status'}, dict(armed(), extra=1)):
            bad_root = root_with([bad])
            self.addCleanup(shutil.rmtree, bad_root)
            with self.assertRaises(ValueError, msg=str(bad)):
                measure.armed_posts(bad_root)
        twice = root_with([armed(), armed()])
        self.addCleanup(shutil.rmtree, twice)
        with self.assertRaises(ValueError):
            measure.armed_posts(twice)


class LedgerTests(unittest.TestCase):
    def config(self):
        return read_json(FIX / 'config-verified.json')

    def test_a_row_joins_the_counter_buffer_and_ga4(self):
        block, _ = measure.counter_block(counter(ROWS))
        ledger = measure.keyword_ledger([armed()], block, None, sent(), None, ga4_block(), NOW, self.config())
        [entry] = ledger['rows']
        cells = entry['cells']
        self.assertEqual(tuple(cells), measure.LEDGER_CELLS)
        values = {name: cells[name]['value'] for name in cells}
        # The day before it was armed is not counted; the Facebook DM, the bio and other doors are not its.
        self.assertEqual((values['views'], values['comments'], values['arrivals'], values['signups'],
                          values['article_visits']), (80, 4, 3, 1, 4))
        self.assertEqual(cells['arrivals']['window'], {'from': '2026-12-14', 'to': '2026-12-18'})
        self.assertEqual((values['ga4_sessions'], values['ga4_sign_ups']), (3, 1))  # sessions: a lower bound across events
        for name in ('manychat_runs', 'manychat_sent', 'manychat_clicks'):
            self.assertIsNone(values[name])
            self.assertEqual(cells[name]['reason'], measure.MANYCHAT_UNREAD)
        self.assertEqual(measure.ledger_line(entry),
                         'BRIEF on ' + PIECE + ': 80 views, 4 asked, 3 opened Brain Food, 1 sign-up requests accepted.')

    def test_a_count_the_counter_never_added_to_is_zero_only_on_a_complete_read(self):
        block, _ = measure.counter_block(counter([]))
        [entry] = measure.keyword_ledger([armed()], block, None, sent(), None, None, NOW)['rows']
        self.assertEqual((entry['cells']['arrivals']['value'], entry['cells']['signups']['value']), (0, 0))
        incomplete, _ = measure.counter_block(counter([], complete=False))
        [entry] = measure.keyword_ledger([armed()], incomplete, None, sent(), None, None, NOW)['rows']
        self.assertIsNone(entry['cells']['arrivals']['value'])
        self.assertIn('incomplete', entry['cells']['arrivals']['reason'])

    def test_every_missing_reading_is_unknown_with_why_never_zero(self):
        [entry] = measure.keyword_ledger([armed(buffer_post_id=None)], None, measure.COUNTER_OFF, [], None, None,
                                         NOW)['rows']
        for name, cell in entry['cells'].items():
            self.assertIsNone(cell['value'], name)
            self.assertTrue(cell['reason'], name)
        line = measure.ledger_line(entry)
        self.assertTrue(line.startswith('BRIEF on ' + PIECE + ': unknown views, unknown asked, unknown opened Brain '
                                        'Food, unknown sign-up requests accepted. Unknown: views, comments (the row names no Buffer post'))
        self.assertIn('opened Brain Food, sign-up requests accepted (' + measure.COUNTER_OFF[:40], line)
        [entry] = measure.keyword_ledger([armed()], None, measure.COUNTER_OFF, [], 'Buffer was not read this run (x)',
                                         None, NOW)['rows']
        self.assertEqual(entry['cells']['views']['reason'], 'Buffer was not read this run (x)')
        [entry] = measure.keyword_ledger([armed()], None, measure.COUNTER_OFF, sent(views=None, comments=None), None,
                                         None, NOW)['rows']
        self.assertIsNone(entry['cells']['views']['value'])
        self.assertIn('Buffer shows no', entry['cells']['views']['reason'])

    def test_a_retired_row_leaves_the_ledger_and_many_rows_fold(self):
        rows = [armed(status='retired')] + [armed(src='dmb-12%02d' % d, utm_content=route.dm_content(PIECE, 'dmb-12%02d' % d),
                                                  automation='BRIEF ' + PIECE + ' 2026-12-%02d' % d,
                                                  armed_on='2026-12-%02d' % d) for d in range(10, 19)]
        ledger = measure.keyword_ledger(rows, None, measure.COUNTER_OFF, [], None, None, NOW)
        self.assertEqual(len(ledger['rows']), 9)
        lines = measure.ledger_lines(ledger, 4)
        self.assertEqual(len(lines), 4)
        self.assertTrue(lines[-1].startswith('Keyword ledger: 6 more armed posts'))
        self.assertEqual(measure.ledger_public_line(ledger), 'keyword ledger: 9 armed posts, 90 of 90 cells unknown; '
                                                             'cover counter unknown')


class MeasureJobTests(unittest.TestCase):
    def test_the_report_carries_the_summary_and_validates(self):
        tmp = root_with([armed()])
        self.addCleanup(shutil.rmtree, tmp)
        block = measure.counter_block(counter(ROWS))
        keep = {}
        posts_read = {'listed': True, 'posts': [], 'imported': 0, 'get_post_reads': 0}
        report, error, _ = measure_auto.build(posts_read, None, NOW, tmp, 'synthetic', None, True, None, block, keep)
        self.assertIsNone(error)
        validate_report(report)
        lines = [a['line'] for a in report['activity']]
        self.assertTrue(any(line.startswith('Cover counter (Control Center, 2026-12-12 to 2026-12-18') for line in lines))
        self.assertIn('BRIEF on ' + PIECE + ': unknown views, unknown asked, 3 opened Brain Food, 1 sign-up requests accepted.'
                      ' Unknown: views, comments (its Buffer post was not among the sent posts read this run)', lines)
        self.assertEqual(len(keep['ledger']['rows']), 1)
        self.assertLessEqual(len(report['activity']), measure_auto.MAX_ACTIVITY)

    def test_the_dry_run_keeps_the_ledger_and_logs_no_figure(self):
        tmp = root_with([armed()])
        self.addCleanup(shutil.rmtree, tmp)
        kept = measure.counter_block(counter(ROWS))[0]
        (Path(tmp) / '.scratch' / 'cc').mkdir(parents=True)
        (Path(tmp) / '.scratch' / 'cc' / measure.COUNTER_FILE).write_text(json.dumps(kept), encoding='utf-8')
        out = []
        code = measure_auto.main(['--now', NOW], buffer=(None, 'Buffer not configured'), out=out.append, root=tmp,
                                 environ={})
        self.assertIn(code, (0, 1))
        ledger = read_json(Path(tmp) / measure.LEDGER_FILE)
        self.assertEqual(ledger['rows'][0]['cells']['arrivals']['value'], 3)
        self.assertIn('keyword ledger: 1 armed posts, 7 of 10 cells unknown; cover counter read', out)
        log = '\n'.join(out)
        self.assertNotIn('opened Brain Food', log)  # the figures go to the report and the ignored file only

    def test_a_keyword_post_to_arm_reaches_krish_through_the_report(self):
        # Defect 4 of the 8 Dec review: the step reaches Control Center (first in next_steps, 1.20.0), never only a log.
        import datetime as dt
        from engine.core import instant
        caption = ('TEST FIXTURE ONLY. A synthetic reel.\nWant the three things to do about this tomorrow? Comment BRIEF '
                   "and we\u2019ll send them to you.")
        sent = {'post_id': 'f00000000000000000000009', 'channel': 'instagram', 'sent_at': instant(NOW) - dt.timedelta(
            hours=5), 'external_link': None, 'caption': caption, 'words': caption, 'metrics': None}
        other = dict(sent, post_id='f0000000000000000000000a', caption='TEST FIXTURE ONLY. No keyword.')
        already = dict(sent, post_id=POST_ID)  # a row of armed_posts already: no step
        tmp = root_with([armed()])
        self.addCleanup(shutil.rmtree, tmp)
        steps = measure.arm_steps([sent, other, already], measure.armed_posts(tmp), tmp)
        self.assertEqual(steps, [{'line': 'Arm BRIEF on the Instagram post Buffer sent Fri 18 Dec 08:00 New York',
                                  'waits_on': 'krish', 'when': '2026-12-18'}])
        linked = dict(sent, external_link='https://www.instagram.com/reel/SynthReel01/')
        self.assertEqual(measure.arm_steps([linked], [], tmp)[0]['line'],
                         'Arm BRIEF on Instagram post SynthReel01 (sent Fri 18 Dec 08:00 New York)')
        posts_read = {'listed': True, 'posts': [sent, other], 'imported': 0, 'get_post_reads': 0}
        state = {'priorities': [], 'obsessions': [], 'instruction_acks': [],
                 'next_steps': [{'line': 'An older step', 'waits_on': 'engine', 'when': None}]}
        report, error, _ = measure_auto.build(posts_read, None, NOW, tmp, 'synthetic', None, True, state,
                                              measure.counter_block(counter(ROWS)), {})
        self.assertIsNone(error)
        validate_report(report)
        self.assertEqual([s['line'] for s in report['next_steps']],
                         ['Arm BRIEF on the Instagram post Buffer sent Fri 18 Dec 08:00 New York', 'An older step'])
        self.assertNotIn('f00000000000000000000009', json.dumps(report['next_steps']))  # never a Buffer id in a line
        # With no state to ride on, it is a hold on his list.
        report, _, _ = measure_auto.build(posts_read, None, NOW, tmp, 'synthetic', None, False, None, None, None)
        validate_report(report)
        self.assertIn('A keyword post waits for Krish to arm in ManyChat', [h['reason'] for h in report['holds']])

    def test_the_experiment_names_its_measures(self):
        [exp] = [e for e in read_json(ROOT / 'experiments.json')['experiments'] if e['experiment_id'] == 'keyword-dm']
        self.assertEqual(exp['subscriber_source'], 'from=ig src=dmb-*')
        self.assertIn('commenters', exp['measures'])
        self.assertIn('counted_arrivals', exp['measures'])


if __name__ == '__main__':
    unittest.main()
