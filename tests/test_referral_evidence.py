"""Offline evidence at the same join used by Measurement and Sunday's learner."""
import copy
import datetime as dt
import random
import unittest
from pathlib import Path

from engine import route
from engine.core import instant, read_json
from engine.run import ga4, learn, measure_auto

ROOT = Path(__file__).resolve().parents[1]
CONFIG = read_json(ROOT / 'tests/fixtures/ga4/config-verified.json')
START = dt.date(2026, 11, 9)
NOW = instant('2026-11-22T10:30:00Z')
KEY = route.item_content('fixture:five-whys', 'threads')
POST = {'post_id': 'fixture-thread', 'channel': 'threads', 'sent_at': instant('2026-11-09T15:00:00Z'),
        'words': route.item_url('fixture:five-whys', 'threads'), 'metrics': {}}


def block():
    days = [(START + dt.timedelta(days=n)).isoformat() for n in range(13)]
    rows = [{'date': day, 'dim_type': 'utm_content', 'value': KEY + '|threads|page_view', 'sessions': 5,
             'users': 4, 'key_events': 0} for day in days]
    rows.append(dict(rows[0], value=KEY + '|threads|synthetic_sign_up', sessions=1, users=1))
    return {'property': 'mymu', 'measurement_id': CONFIG['measurement_id'], 'through': days[-1],
            'days': len(days), 'rows': rows, 'events': [{'name': 'synthetic_sign_up', 'key_event': False}],
            'coverage': {'complete': True, 'reason': None,
                         'dates': {k: list(days) for k in ('source_medium', 'utm_content', 'landing_page')}}}


class ReferralEvidence(unittest.TestCase):
    def read(self, data, post=POST):
        signal = measure_auto.subscriber_verdicts([post], NOW, data, CONFIG)[post['post_id']]
        [learned] = learn.verdict_rows([post], data, CONFIG, [], START, NOW)
        self.assertEqual((learned['verdict'], learned['code']), (signal['verdict'], signal['code']))
        return signal['verdict'], signal['sign_ups'], signal['sessions']

    def test_every_seven_day_coverage_pattern_with_and_without_a_signal(self):
        for positive in (True, False):
            for mask in range(128):
                with self.subTest(positive=positive, mask=mask):
                    data = block()
                    if not positive:
                        data['rows'].pop()
                    dates = data['coverage']['dates']
                    week = dates['utm_content'][:7]
                    dates['utm_content'] = [d for i, d in enumerate(week) if mask & (1 << i)]
                    data['coverage']['complete'] = False
                    expected = ('works' if positive else 'fails', int(positive), 35)
                    self.assertEqual(self.read(data), expected if mask == 127 else ('insufficient', None, None))

    def test_replays_are_order_independent_and_never_mutate_the_reading(self):
        rng = random.Random(1729)
        for trial in range(100):
            data = block()
            rows = []
            visits = events = 0
            for page in data['rows'][:7]:
                n = rng.randint(1, 25)
                hits = rng.randint(0, n)
                visits += n
                events += hits
                page = dict(page, sessions=n, users=n)
                event = dict(data['rows'][-1], date=page['date'], sessions=hits, users=hits)
                rows.extend([page] * rng.randint(1, 6) + [event] * rng.randint(1, 6))
            data['rows'] = rows
            verdict = 'works' if events else 'fails' if visits >= 30 else 'insufficient'
            for order in range(3):
                with self.subTest(trial=trial, order=order):
                    rng.shuffle(rows)
                    before = copy.deepcopy(data)
                    self.assertEqual(self.read(data), (verdict, events, visits))
                    self.assertEqual(data, before)
            rows.append(dict(event, sessions=hits + 1))
            rng.shuffle(rows)
            self.assertEqual(self.read(data), ('insufficient', None, None))

    def test_one_daily_total_once_with_both_event_bases(self):
        for key_event in (False, True):
            data = block()
            data['events'][0]['key_event'] = key_event
            data['rows'][-1]['key_events'] = int(key_event)
            data['rows'] += copy.deepcopy(data['rows'])
            self.assertEqual(self.read(data), ('works', 1, 35))
            slots = [{'slot_id': 't', 'words': POST['words']}]
            self.assertEqual(ga4.join_directive(data, {'slots': slots}, CONFIG)['slots'][0]['sign_ups']['value'], 1)
            data['rows'].append(dict(data['rows'][-1], date='2026-11-10'))
            self.assertEqual(self.read(data), ('works', 2, 35))

    def test_a_conflicting_replay_cannot_be_summed_or_resolved_by_order(self):
        data = block()
        data['rows'].append(dict(data['rows'][-1], sessions=2))
        for order in (data['rows'], list(reversed(data['rows']))):
            self.assertEqual(self.read(dict(data, rows=order)), ('insufficient', None, None))

    def test_different_day_outside_this_post_does_not_void_its_verified_window(self):
        data = block()
        other = dict(data['rows'][-1], date='2026-11-19')
        data['rows'].extend([other, dict(other, sessions=2)])
        self.assertEqual(self.read(data), ('works', 1, 35))
        with self.assertRaisesRegex(ValueError, 'conflicting GA4'):
            ga4.join_directive(data, {'slots': []}, CONFIG)

    def test_gaps_in_either_the_declared_or_observed_breakdown_are_unknown(self):
        day = '2026-11-11'
        missing_rows = block()
        missing_rows['rows'] = [r for r in missing_rows['rows'] if r['date'] != day]
        missing_metadata = block()
        missing_metadata['coverage']['dates']['utm_content'].remove(day)
        malformed = block()
        malformed['coverage']['dates']['utm_content'] = True
        for data in (missing_rows, missing_metadata, malformed, dict(block(), through='invalid')):
            self.assertEqual(self.read(data), ('insufficient', None, None))

    def test_unknown_event_basis_must_not_be_guessed(self):
        flag = block()['events'][0]
        for bad in (None, [], [dict(flag, key_event='false')], [flag, dict(flag, key_event=True)],
                    [dict(flag, name=[])], [{'name': 'page_view', 'key_event': False}]):
            data = dict(block(), events=bad)
            self.assertEqual(self.read(data), ('insufficient', None, None))
            slots = [{'slot_id': 't', 'channel': 'threads', 'words': POST['words']}]
            self.assertIsNone(ga4.join_directive(data, {'slots': slots}, CONFIG)['slots'][0]['sign_ups']['value'])

    def test_positive_key_count_cannot_silently_be_treated_as_non_key_sessions(self):
        data = block()
        data['rows'][-1]['key_events'] = 2
        self.assertEqual(self.read(data), ('insufficient', None, None))

    def test_report_preserves_the_analytics_failure_when_the_ledger_is_healthy(self):
        data = block()
        data['rows'].append(dict(data['rows'][-1], sessions=3))
        report, error, counts = measure_auto.build({'posts': [POST]}, data, NOW, ROOT, 'synthetic', CONFIG, False)
        self.assertIsNone(error)
        self.assertEqual((report['status'], counts['insufficient']), ('degraded', 1))
        self.assertIn('conflicting GA4 daily totals', report['holds'][0]['detail'])
        self.assertNotIn(KEY, str(report['holds']))
        self.assertTrue(any('held_below_bar' in a['line'] for a in report['activity']))
        clean, _, _ = measure_auto.build({'posts': [POST]}, block(), NOW, ROOT, 'synthetic', CONFIG, False)
        self.assertEqual(clean['status'], 'ready')

    def test_bad_metadata_never_decides_a_post(self):
        for changes in ({'users': True}, {'date': 'bad'}, {'sessions': -1}, {'key_events': None},
                        {'value': KEY + '|threads|'}):
            data = block()
            data['rows'][-1].update(changes)
            self.assertEqual(self.read(data), ('insufficient', None, None))

    def test_direct_capture_checks_its_richer_dimensions_and_leaves_other_slots_alone(self):
        folder = ROOT / 'tests/fixtures/ga4'
        spec = read_json(folder / 'spec.json')
        for change in ({'session_source': 'unknown'}, {'session_medium': 'cpc'}, {'campaign': 'other'}):
            capture = read_json(folder / 'capture.json')
            capture['rows'][0].update(change)
            a, b = ga4.join(capture, spec, CONFIG, NOW)['slots'][:2]
            self.assertIsNone(a['sign_ups']['value'])
            self.assertEqual(b['sign_ups']['value'], 2)

    def test_missing_day_is_neither_a_win_nor_a_loss(self):
        for signups in (True, False):
            data = block()
            if not signups:
                data['rows'].pop()
            # All the source reports ran. One day has no placement breakdown.
            data['coverage']['complete'] = False
            data['coverage']['dates']['utm_content'].remove('2026-11-12')
            data['rows'] = [r for r in data['rows'] if r['date'] != '2026-11-12']
            self.assertEqual(self.read(data), ('insufficient', None, None))
            # This other day's absence is outside the seven-day window.
            clean = block()
            clean['coverage']['complete'] = False
            clean['coverage']['dates']['utm_content'].pop()
            self.assertEqual(self.read(clean), ('works', 1, 35))

    def test_a_matching_content_key_is_not_enough(self):
        for source in ('paid', '(direct)', 'youtube', 'newsletter', ''):
            data = block()
            data['rows'][-1]['value'] = KEY + '|' + source + '|synthetic_sign_up'
            self.assertEqual(self.read(data), ('insufficient', None, None), source)
        self.assertEqual(self.read(block(), dict(POST, channel='youtube')), ('insufficient', None, None))

    def test_ambiguous_and_nonorganic_links_do_not_own_a_join(self):
        url = POST['words']
        for unsafe in (url + '&utm_content=other', url + '&UTM_SOURCE=threads', url + '&utm_medium=',
                       url.replace('medium=social', 'medium=cpc'), url.replace('https:', 'http:'),
                       url.replace('https://', 'https://invalid@'), url.replace('/subscribe?', ':81/subscribe?')):
            self.assertEqual(self.read(block(), dict(POST, words=unsafe)), ('insufficient', None, None))
        for suffix in ('&from=fb', '&src=copy', '&utm_content=other'):
            self.assertFalse(ga4.own_links('https://makeyourmindup.ai/go/subscribe?from=ig&src=asset'
                                            '&utm_content=asset-ig' + suffix)[0]['tracked'])

    def test_unread_recovery_and_another_clean_capture(self):
        original = block()
        self.assertEqual(self.read(original), ('works', 1, 35))
        for missing in (None, dict(original, rows=[]), dict(original, rows=None),
                        dict(original, rows=[{'dim_type': 'landing_page'}])):
            self.assertEqual(self.read(missing), ('insufficient', None, None))
        self.assertEqual(original, block())
        self.assertEqual(self.read(block()), ('works', 1, 35))
        other = block()
        other['rows'].pop()
        self.assertEqual(self.read(other), ('fails', 0, 35))

    def test_invalid_claims_and_shared_profile_keys_cannot_own_a_post(self):
        counted = 'https://www.makeyourmindup.ai/go/subscribe?from=ig&src=item&utm_content=item-ig'
        for bad in (counted.replace('src=item', 'src=bio'), counted.replace('from=ig', 'from=wrong'),
                    counted.replace('src=item', 'src=BAD'), counted + '&utm_medium=cpc',
                    POST['words'].replace(KEY, 'bio'), POST['words'].replace(KEY, 'bad%7Ckey'),
                    POST['words'].replace('utm_source=threads', 'utm_source=paid')):
            self.assertFalse(ga4.own_links(bad)[0]['tracked'])
        another = POST['words'].replace('campaign=growth', 'campaign=another')
        self.assertEqual(self.read(block(), dict(POST, words=POST['words'] + ' ' + another)),
                         ('insufficient', None, None))

    def test_shared_post_keys_do_not_split_credit(self):
        posts = [POST, dict(POST, post_id='other-post')]
        results = measure_auto.subscriber_verdicts(posts, NOW, block(), CONFIG)
        self.assertEqual({(r['code'], r['sign_ups']) for r in results.values()}, {('shared_link', None)})

    def test_next_weeks_post_can_still_share_the_judged_weeks_key(self):
        later = dict(POST, post_id='next-post', sent_at=instant('2026-11-16T11:00:00Z'))
        for posts in ([POST, later], [later, POST]):
            [row] = learn.verdict_rows(posts, block(), CONFIG, [], START, NOW)
            self.assertEqual((row['post_id'], row['verdict'], row['code']),
                             (POST['post_id'], 'insufficient', 'shared_link'))

    def test_a_native_post_can_veto_a_shared_key_without_receiving_a_verdict(self):
        # The native post has no usable metrics. Its link still makes the source ambiguous.
        native = dict(POST, post_id='network', metrics=None)
        read = {'posts': [POST], 'native': [native]}
        report, _, counts = measure_auto.build(read, block(), NOW, ROOT, 'synthetic', CONFIG, False)
        self.assertEqual((counts['works'], counts['insufficient']), (0, 1))
        self.assertTrue(any('unknown sessions' in line['line'] for line in report['activity']))
        data = block()
        data['rows'][-1]['value'] = KEY + '|threads|sign_up'
        data['events'] = [{'name': 'sign_up', 'key_event': False}]
        result = learn.build(read, {'web_analytics': data}, [], NOW)
        self.assertEqual(result['counts']['posts_in_week'], 1)
        self.assertEqual(result['counts']['verdicts_by_channel']['threads']['insufficient'], 1)

    def test_incomplete_or_invalid_event_names_cannot_supply_a_false_zero(self):
        for name in ('', ' ', 'synthetic_sign_up ', 'synthetic sign up'):
            data = block()
            data['rows'][-1]['value'] = KEY + '|threads|' + name
            self.assertEqual(self.read(data), ('insufficient', None, None))

    def test_a_future_coverage_date_is_never_evidence(self):
        self.assertEqual(self.read(dict(block(), through='2099-11-21')), ('insufficient', None, None))

    def test_a_foreign_property_cannot_supply_even_a_raw_report_total(self):
        for changes in ({'measurement_id': 'G-OTHER'}, {'property': 'foreign'}):
            data = dict(block(), **changes)
            self.assertEqual(self.read(data), ('insufficient', None, None))
            for posts in ([POST], []):
                report, _, counts = measure_auto.build({'posts': posts}, data, NOW, ROOT, 'synthetic', CONFIG, False)
                self.assertEqual(report['status'], 'degraded')
                self.assertEqual(counts['insufficient'], len(posts))
                self.assertNotIn('GA4 per-post rows', str(report))
                self.assertNotIn('foreign', str(report))
                self.assertNotIn('G-OTHER', str(report))

    def test_counted_route_matches_the_publishers_redirect_dimensions(self):
        url = 'https://makeyourmindup.ai/go/subscribe?from=ig&src=fixture-123&utm_content=fixture-ig'
        spec = {'slots': [{'slot_id': 'one', 'words': url, 'channel': 'instagram'}]}
        data = read_json(ROOT / 'tests/fixtures/ga4/capture.json')
        hit = dict(data['rows'][2], session_source='ig', session_medium='fixture-123',
                   campaign='go-subscribe', content='fixture-ig')
        for changes in ({}, {'campaign': 'other'}, {'session_medium': 'cpc'}, {'session_medium': 'social'},
                        {'session_medium': 'other-post'}, {'session_source': 'ig-other'}, {'session_source': 'fb'}):
            with self.subTest(changes=changes):
                [slot] = ga4.join(dict(data, rows=[dict(hit, **changes)]), spec, CONFIG, NOW)['slots']
                self.assertEqual(slot['sign_ups']['value'], None if changes else hit['event_count'])
        daily = block()
        for row in daily['rows']:
            row['value'] = row['value'].replace(KEY + '|threads|', 'fixture-ig|ig|')
        self.assertEqual(self.read(daily, dict(POST, channel='instagram', words=url)), ('works', 1, 35))

    def test_an_invalid_link_with_the_same_key_cannot_hide_behind_a_valid_one(self):
        for bad in (POST['words'].replace('medium=social', 'medium=cpc'), POST['words'] + '&utm_content=other'):
            for posts in ([dict(POST, words=POST['words'] + ' ' + bad)], [POST, dict(POST, post_id='b', words=bad)]):
                results = measure_auto.subscriber_verdicts(posts, NOW, block(), CONFIG)
                self.assertIsNone(results[POST['post_id']]['sign_ups'])
                spec = {'slots': [dict(p, slot_id=p['post_id']) for p in posts]}
                self.assertIsNone(ga4.join_directive(block(), spec, CONFIG)['slots'][0]['sign_ups']['value'])
        # A profile link with no post key leaves a valid placement alone.
        self.assertEqual(self.read(block(), dict(POST, words=POST['words'] + ' ' + route.profile_url('threads'))),
                         ('works', 1, 35))

    def test_no_match_in_a_partial_directive_is_unknown_even_in_the_raw_join(self):
        data = block()
        data['coverage']['complete'] = False
        data['rows'] = [dict(r, value=r['value'].replace(KEY, 'another-post')) for r in data['rows']]
        slot = {'slot_id': 'test', 'channel': 'threads', 'words': POST['words']}
        [result] = ga4.join_directive(data, {'slots': [slot]}, CONFIG)['slots']
        self.assertIsNone(result['sessions'])
        self.assertIsNone(result['sign_ups']['value'])
        self.assertIsNotNone(result['reason'])

    def test_a_report_keeps_the_approved_signal_apart_from_confirmation(self):
        report, error, counts = measure_auto.build({'posts': [POST]}, block(), NOW, ROOT, 'synthetic', CONFIG, False)
        self.assertIsNone(error)
        self.assertEqual(counts['works'], 1)
        lines = ' '.join(r['line'] for r in report['activity'])
        self.assertIn('Confirmed organic subscriptions per eligible referred reader', lines)
        self.assertIn('unknown', lines)
        self.assertNotIn(KEY, lines)
        lines, hold, joined = measure_auto.ga4_part(dict(block(), rows=[]), [POST], CONFIG)
        self.assertIsNone(hold)
        self.assertIn('unknown sessions', ' '.join(lines))
        self.assertIsNone(joined['slots'][0]['sign_ups']['value'])


if __name__ == '__main__':
    unittest.main()
