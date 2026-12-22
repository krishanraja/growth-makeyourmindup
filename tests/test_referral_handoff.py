"""Offline referral exercises. Test-only decisions never reach the publish board or the release path."""
import copy
import datetime as dt
import json
import unittest
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from unittest.mock import Mock

from referral_fixture import ARMS, Event, Input, LocalCheck, evaluate, timing, variant
from engine import route
from engine.core import instant, read_json, acquisition
from engine.run import edition, ga4, maker, measure, measure_auto, reconcile

HERE = Path(__file__).resolve().parent
FIX = read_json(HERE / 'fixtures' / 'referral' / 'five_whys.json')
NOW = '2026-12-22T14:02:00Z'
BAD = dict(schema='makeyourmindup-publication/1', publication='makeyourmindup', newsletter='Brain Food',
           checked_at=NOW, max_age_days=7, sending=False, state='stale', last_brain_food_sent=None)
FRESH = dict(BAD, sending=True, state='sending', last_brain_food_sent='2026-12-19T13:00:00Z')


def check(p, approval=None, readback=None, piece=None):
    d = FIX['decisions'][p['channel']]
    return variant(piece or FIX['piece'], p, d if approval is None else approval,
                   readback if readback is not None else ('fixture_sent', d['sha256']))


class Routes(unittest.TestCase):
    def test_fixture_arms(self):
        self.assertEqual(len(FIX['piece']['whys']), 5)
        self.assertEqual({p['channel'] for p in FIX['placements']}, set(ARMS))
        self.assertEqual(len({p['placement'] for p in FIX['placements']}), 2)
        self.assertEqual(len({p['article'].split('?')[0] for p in FIX['placements']}), 1)
        for p in FIX['placements']:
            self.assertEqual(check(p), 'fixture_verified')
            self.assertFalse(route.counted(p['channel']))
            self.assertEqual(p['promise'], 'no_timing')

    def test_missing_declined_or_changed_approval(self):
        a, b = FIX['placements']
        d = FIX['decisions'][a['channel']]
        for bad in ({}, dict(d, decision='declined'), dict(d, scope='anything_else'), FIX['decisions'][b['channel']]):
            self.assertNotEqual(check(a, approval=bad), 'fixture_verified')
        for mutated in (dict(a, subscribe=b['subscribe']), dict(a, article=b['article']),
                        dict(a, field='linkAttachment'), dict(a, organic=False), dict(a, promise='weekly')):
            self.assertEqual(check(mutated), 'payload_changed')
        self.assertEqual(check(a, piece=dict(FIX['piece'], slug='wrong-slug')), 'payload_changed')

    def test_a_schedule_and_a_different_delivery_are_not_evidence(self):
        p = FIX['placements'][0]
        for trial in [('scheduled', FIX['decisions'][p['channel']]['sha256']), ('draft', ''), ('fixture_sent', 'other')]:
            self.assertEqual(check(p, readback=trial), 'delivery_unverified')

    def test_internal_step_preserves_original_consent_scope(self):
        a, b = FIX['placements']
        original = acquisition(a['article'])['original']
        step = acquisition(b['subscribe'], original, internal=True)
        self.assertEqual(step['original']['utm_source'], a['channel'])
        self.assertEqual(step['placement']['utm_source'], b['channel'])
        self.assertIsNone(acquisition(b['subscribe'], None, internal=True)['original'])
        for p in FIX['placements']:
            self.assertFalse(ga4.own_links(p['subscribe'] + '&utm_source=other')[0]['tracked'])
            self.assertFalse(ga4.own_links(route.profile_url(p['channel']))[0]['tracked'])

    def test_freshness_never_waives_release_checks(self):
        self.assertEqual(timing(FRESH, NOW), 'no_timing')
        self.assertEqual(timing(FRESH, NOW, True), 'timing_review_only')
        for stale in (BAD, None, {}, dict(FRESH, checked_at='2026-12-22T13:46:59Z'),
                      dict(FRESH, checked_at='2026-12-23T00:00:00Z'), dict(FRESH, state='unknown'),
                      dict(FRESH, last_brain_food_sent='2026-12-15T14:01:59Z'), dict(FRESH, sending=False),
                      dict(FRESH, last_brain_food_sent=None), dict(FRESH, last_brain_food_sent='2026-12-26T13:00:00Z'),
                      dict(FRESH, publication='other'), dict(FRESH, max_age_days=8)):
            self.assertEqual(timing(stale, NOW, True), 'no_timing')

    def test_held_fallback_does_not_pass_the_fixture_promise_review(self):
        # Read the existing string only. The old route gate alone does not establish cadence.
        held_words = maker.PROFILE_ROUTE
        self.assertEqual(reconcile.route_of({'channel': 'instagram', 'words': held_words}), 'profile_link')
        if 'saturday' in held_words.lower():
            self.assertEqual(promise_review(held_words, BAD), 'reject_and_return')
        self.assertEqual(promise_review('TEST ONLY. No date.', BAD), 'no_timing')
        for claim in ('every Saturday', 'each Saturday', 'weekly', 'on Saturdays', 'this Saturday', 'every week'):
            self.assertEqual(promise_review(claim, None), 'reject_and_return')

    def test_simulated_cadence_promise_is_rejected_even_if_fixture_approved(self):
        for p in FIX['placements']:
            modified = dict(p, promise='weekly')
            digest = sha256(json.dumps([FIX['piece'], modified], separators=(',', ':'), sort_keys=True).encode()).hexdigest()
            decision = dict(FIX['decisions'][p['channel']], sha256=digest)
            args = (FIX['piece'], modified, decision, ('fixture_sent', digest))
            self.assertEqual(variant(*args, BAD, NOW), 'reject_and_return')
            self.assertEqual(variant(*args, FRESH, NOW), 'timing_review_only')

    def test_two_approved_routes_into_the_actual_judge_without_substituting_a_ga4_signal(self):
        config = ga4.load_config()
        days = ['2026-12-' + str(n) for n in range(14, 21)]
        posts, rows = [], []
        for p in FIX['placements']:
            self.assertEqual(check(p), 'fixture_verified')
            source, key = p['channel'], p['placement']
            posts.append(dict(channel=source, post_id=key, words=p['article'] + ' ' + p['subscribe'],
                              sent_at=instant('2026-12-14T15:00:00Z'), metrics={}))
            for day in days:
                rows.append(dict(date=day, dim_type='utm_content', value=key + '|' + source + '|page_view',
                                 users=1, sessions=1, key_events=0))
            rows.append(dict(rows[-1], value=key + '|' + source + '|sign_up'))
        block = dict(through=days[-1], rows=rows * 2, measurement_id=config['measurement_id'],
                     events=[dict(name='sign_up', key_event=False)],
                     coverage=dict(complete=True, dates=dict(utm_content=days, source_medium=days)))
        result = measure_auto.subscriber_verdicts(posts, instant(NOW), block, config)
        self.assertEqual([(r['verdict'], r['sign_ups'], r['sessions']) for r in result.values()],
                         [('works', 1, 7), ('works', 1, 7)])
        self.assertEqual(evaluate(sample())['confirmed'], 1)
        self.assertIsNone(evaluate(replace(sample(), confirmations=None))['confirmed'])

    def test_existing_readiness_and_scheduled_card_do_not_prove_send(self):
        sat = dt.date(2026, 12, 26)
        now = instant(NOW)
        lanes = {'automations': [{'source': 'worker', 'jobs': ['jobs/edition.md'], 'status': 'off-until-krish'}]}
        check = edition.readiness(sat, now, '', lanes, {'automations': []}, None, None, None)
        self.assertEqual((check['ready'], check['of'], check['press']), (0, 4, 'unread'))
        self.assertFalse(check['all_ready'])
        self.assertIsNone(edition.card_sent_at({'state': 'scheduled', 'date': sat.isoformat(),
                                                'sent_at': '2026-12-26T13:00:00Z'}, sat, now))


def promise_review(text, status):
    # Fixture vocabulary, not a production natural-language classifier. Content Engine must review every claim.
    timing_claim = any(word in text.casefold() for word in ('saturday', 'weekly', 'every week'))
    if timing_claim and timing(status, NOW, True) == 'no_timing':
        return 'reject_and_return'
    return 'no_timing'


def permitted(events, confirmations, total):
    # These flags model independent permission and coverage receipts, all explicitly synthetic.
    return Input(events, confirmations, total, join_permitted=True, clean_paid_check=True,
                 delivery_verified=True, sources_complete=True, return_coverage=True)


def sample():
    """Four unique eligible arrivals, one click only, one refusal, one open request, one confirmation and return."""
    note = {'channel': 'substack-notes', 'source': 'notes'}
    return permitted((
        Event(1, 1, 'click'),
        Event(2, 2, 'landing', consent=True), Event(3, 2, 'refused', tick=2),
        Event(4, 3, 'landing', consent=True), Event(5, 3, 'pending', consent=True, tick=2),
        Event(6, 4, 'landing', consent=True, **note), Event(7, 4, 'pending', consent=True, tick=2, **note),
        Event(8, 4, 'returned', consent=True, day=5, **note),
        Event(9, 5, 'landing', consent=True, **note), Event(10, 5, 'ga4', tick=2, **note)
    ), (Event(11, 4, 'confirmed', consent=True, day=1, **note, publication_key=101, allow_return=True),), 1)


def add(data, *events):
    return replace(data, events=data.events + events)


class Handoff(unittest.TestCase):
    def test_absence_of_permission_is_never_an_opt_in(self):
        self.assertEqual(evaluate(Input((), (), 0))['status'], 'blocked')
        no_landing_consent = permitted((Event(1, 1, 'landing'),), (), 0)
        self.assertEqual(evaluate(no_landing_consent)['eligible'], 0)
        no_subscription_consent = permitted((Event(1, 1, 'landing', consent=True),
                                              Event(2, 1, 'pending', tick=2)), (), 0)
        self.assertEqual(evaluate(no_subscription_consent)['pending'], 0)
        no_return_consent = replace(sample(), confirmations=(replace(sample().confirmations[0], allow_return=False),))
        self.assertIsNone(evaluate(no_return_consent)['return_rate'])

    def test_counts_have_distinct_meanings(self):
        r = evaluate(sample())
        self.assertEqual((r['clicks'], r['eligible'], r['refused'], r['pending'], r['confirmed']), (1, 4, 1, 1, 1))
        self.assertEqual((r['rate'], r['return_rate']), (1/4, 1))
        self.assertEqual([r['arms'][arm]['rate'] for arm in ARMS], [0, 1/2])
        self.assertNotIn('publication_key', json.dumps(r))
        self.assertNotIn('person', json.dumps(r))

    def test_trusted_zero_is_distinct_from_removed_confirmations(self):
        d = sample()
        for unclear in (replace(d, confirmations=None), replace(d, receipt_total=None),
                        replace(d, confirmations=()), replace(d, receipt_total=False),
                        replace(d, confirmations=(), receipt_total=None)):
            r = evaluate(unclear)
            self.assertEqual(r['eligible'], 4)
            self.assertTrue(all(r[k] is None for k in ('rate', 'confirmed', 'return_rate')))
        known = evaluate(replace(d, confirmations=(), receipt_total=0))
        self.assertEqual((known['confirmed'], known['rate'], known['pending']), (0, 0, 2))
        self.assertIsNone(known['return_rate'])
        self.assertIsNone(evaluate(permitted((), (), 0))['rate'])

    def test_click_alone_redirect_and_analytics_never_confirm(self):
        for kind in ('refused', 'fallback', 'redirect', 'accepted_http', 'pending', 'ga4', 'mail_open', 'timeout'):
            d = permitted((Event(1, 1, 'landing', consent=True), Event(2, 1, kind, tick=2, consent=True)), (), 0)
            r = evaluate(d)
            self.assertEqual((r['confirmed'], r['rate']), (0, 0), kind)
        self.assertIsNone(evaluate(permitted((Event(1, 1, 'click'),), (), 0))['rate'])

    def test_eligibility_and_subscription_consent_are_separate(self):
        d = permitted((Event(1, 1, 'landing', consent=False), Event(2, 2, 'landing', consent=True),
                   Event(3, 2, 'pending', tick=2, consent=False), Event(4, 3, 'suppressed'),
                   Event(5, 3, 'landing', consent=True, tick=2), Event(6, 4, 'excluded_existing'),
                   Event(7, 5, 'excluded_bot'), Event(8, 6, 'excluded_paid'),
                   Event(9, 7, 'excluded_import'), Event(10, 8, 'excluded_resubscribe')), (), 0)
        r = evaluate(d)
        self.assertEqual((r['eligible'], r['pending'], r['confirmed']), (1, 0, 0))
        for who in (1, 2, 3):
            unclear = replace(d, confirmations=(Event(12, who, 'confirmed', day=1, publication_key=10),), receipt_total=1)
            self.assertIsNone(evaluate(unclear)['confirmed'])
        # Refusal is terminal for this request and an invented confirmation cannot repair it.
        no = add(sample(), Event(12, 2, 'pending', consent=True, tick=3))
        self.assertEqual(evaluate(no)['pending'], 1)

    def test_receipt_order_cannot_be_inferred_from_an_event_id(self):
        landing = Event(1, 1, 'landing', consent=True)
        request = Event(2, 1, 'pending', consent=True, tick=2)
        confirmation = Event(3, 1, 'confirmed', consent=True, tick=3, publication_key=112)
        for tick in (1, 3):
            data = permitted((landing, replace(request, tick=tick)), (confirmation,), 1)
            self.assertIsNone(evaluate(data)['rate'])
        self.assertEqual(evaluate(permitted((request, landing), (confirmation,), 1))['rate'], 1)

    def test_one_signup_survives_repeated_events_different_receipt_ids_and_reordered_feed(self):
        a = sample()
        dupe = replace(a, events=tuple(reversed(a.events + a.events)),
                       confirmations=a.confirmations * 2 + (replace(a.confirmations[0], seq=12),))
        self.assertEqual(evaluate(dupe), evaluate(a))
        mismatch = replace(a.confirmations[0], seq=12, publication_key=202)
        self.assertIsNone(evaluate(replace(a, confirmations=a.confirmations+(mismatch,)))['rate'])
        shared = Event(13, 3, 'confirmed', consent=True, day=2, publication_key=101)
        self.assertIsNone(evaluate(replace(a, confirmations=a.confirmations+(shared,)))['rate'])
        with self.assertRaises(ValueError):
            evaluate(add(a, Event(1, 7, 'landing', consent=True)))

    def test_first_eligible_touch_once_and_ambiguity_blocks(self):
        a = sample()
        extra = Event(12, 4, 'landing', consent=True, day=1)
        r = evaluate(add(a, extra))
        self.assertEqual((r['eligible'], r['repeat_visits'], r['arms'][ARMS[1]]['confirmed']), (4, 1, 1))
        self.assertIsNone(evaluate(add(a, replace(extra, day=0)))['rate'])
        for suspect in ('direct', 'email', 'paid', 'cover_site', 'reader referral', 'unknown'):
            self.assertIsNone(evaluate(add(a, Event(12, 7, 'landing', consent=True, source=suspect)))['rate'])
        receipt = replace(a.confirmations[0], source='threads')
        self.assertIsNone(evaluate(replace(a, confirmations=(receipt,)))['rate'])

    def test_return_needs_distinct_day_maturity_and_permission(self):
        a = sample()
        for data in (replace(a, return_coverage=False), replace(a, as_of=36),
                     replace(a, confirmations=(replace(a.confirmations[0], allow_return=False),))):
            r = evaluate(data)
            self.assertEqual(r['confirmed'], 1)
            self.assertIsNone(r['return_rate'])
        for day, expected in [(1, 0), (2, 1), (31, 1), (32, 0)]:
            events = tuple(replace(e, day=day) if e.kind == 'returned' else e for e in a.events)
            self.assertEqual(evaluate(replace(a, events=events))['returned'], expected)
        no_permission = tuple(replace(e, consent=False) if e.kind == 'returned' else e for e in a.events)
        self.assertEqual(evaluate(replace(a, events=no_permission))['returned'], 0)
        self.assertEqual(evaluate(add(a, Event(23, 4, 'returned', consent=True, day=8)))['returned'], 1)

    def test_unsubscribe_and_suppression_prevent_further_tracking_or_reactivation(self):
        for event in ('withdrawn', 'unsubscribed', 'suppressed'):
            a = add(sample(), Event(12, 4, event, day=2), Event(13, 4, 'pending', consent=True, day=3),
                    Event(14, 4, 'click', day=4))
            r = evaluate(a)
            self.assertEqual((r['confirmed'], r['pending'], r['return_n'], r['returned']), (1, 1, 0, 0))
            self.assertEqual(r['clicks'], 1)
            self.assertEqual(r['unsubscribed'], int(event == 'unsubscribed'))
            self.assertIsNone(r['return_rate'])

    def test_no_measured_result_without_maturity_delivery_and_paid_clearance(self):
        a = sample()
        for data in (replace(a, as_of=6), replace(a, delivery_verified=False), replace(a, clean_paid_check=None),
                     replace(a, sources_complete=False), replace(a, join_permitted=False)):
            self.assertIsNone(evaluate(data)['confirmed'])
        for day, expected in [(6, 1), (7, 0)]:
            receipt = replace(a.confirmations[0], day=day)
            self.assertEqual(evaluate(replace(a, confirmations=(receipt,), receipt_total=expected))['confirmed'], expected)


class Resilience(unittest.TestCase):
    def test_stop_default_and_retry_bound(self):
        checker = LocalCheck()
        read = Mock(side_effect=TimeoutError)
        for disabled in (False, 0, None, 'true', 1):
            self.assertEqual(checker.run(read, enabled=disabled)['status'], 'stopped')
        checker.run(read)
        read.assert_not_called()
        self.assertEqual(checker.run(read, enabled=True)['status'], 'unreadable')
        read.assert_called_once()
        self.assertEqual(checker.attempts, 1)
        self.assertIsNone(checker.last)

    def test_outage_replay_recovery_two_clean_cycles_and_old_snapshots(self):
        checker = LocalCheck()
        first = sample()
        initial = checker.run(lambda: first, enabled=True)
        kept = copy.deepcopy(checker.last)
        initial['confirmed'] = -1
        self.assertEqual(checker.last, kept)
        for read in (Mock(side_effect=OSError), lambda: replace(first, confirmations=None),
                     lambda: replace(first, confirmations=(), receipt_total=0), lambda: replace(first, as_of=39),
                     lambda: add(first, Event(1, 8, 'landing', consent=True)), lambda: None):
            self.assertIsNone(checker.run(read, enabled=True)['rate'])
            self.assertEqual(checker.last, kept)
        self.assertIsNone(checker.run(lambda: first)['confirmed'])
        self.assertEqual(checker.last, kept)
        self.assertEqual(checker.run(lambda: first, enabled=True), kept[1])
        self.assertEqual(checker.run(lambda: replace(first, as_of=41), enabled=True)['confirmed'], 1)
        next_receipt = Event(12, 3, 'confirmed', consent=True, day=4, publication_key=200)
        second = replace(first, cycle=2, as_of=40, confirmations=first.confirmations+(next_receipt,), receipt_total=2)
        self.assertEqual(checker.run(lambda: second, enabled=True)['confirmed'], 2)
        self.assertEqual(checker.run(lambda: second, enabled=True)['confirmed'], 2)
        self.assertEqual(checker.last[0], (2, 40))
        self.assertIsNone(checker.run(lambda: replace(first, as_of=43), enabled=True)['rate'])
        self.assertEqual(checker.last[1]['confirmed'], 2)

    def test_existing_north_star_keeps_measured_and_newer_history(self):
        old = dict(week_of='2026-12-14', current=2, current_as_of='2026-12-20')
        initial = dict(old)
        for change in (dict(old, current=None), dict(old, week_of='2026-12-07'), dict(old, current_as_of='2026-12-19')):
            with self.assertRaises(ValueError):
                measure.keeps(old, change)
            self.assertEqual(old, initial)


if __name__ == '__main__':
    unittest.main(verbosity=2)
