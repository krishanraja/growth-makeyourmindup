"""Proposed decision rule, synthetic boundary checks only. No real channels activated or experiments recorded."""
from dataclasses import dataclass, replace
from fractions import Fraction as F
import unittest

from engine.engines.measurement import performance_decision


@dataclass(frozen=True)
class Arm:
    landings: int  # safe aggregate event count
    assessed: int  # same event grain, eligibility observable
    eligible: int  # unique qualified readers, first eligible touch only
    confirmed: int  # publication-confirmed new free identities in eligible
    return_base: int  # confirmed people with independent return consent and full follow-up
    returned: int
    unsubscribed: int  # 30-day aggregate in confirmed


@dataclass(frozen=True)
class Pair:
    piece: int
    threads: Arm
    notes: Arm
    clear: bool = True   # actual sends, source, consent, safety, authorisation and no paid exposure
    mature: bool = True  # all first-seven and D1-30 windows closed with complete evidence


def decision(pairs):
    """Fixed six pre-named pairs. Argument order is immaterial and a repeated pair is never another vote."""
    if any(p.clear is not True for p in pairs):
        return 'stop'
    unique = {}
    for p in pairs:
        if unique.setdefault(p.piece, p) != p:
            return 'stop'
    if len(unique) != 6 or any(p.mature is not True for p in unique.values()):
        return 'inconclusive'
    totals = {}
    for channel in ('threads', 'notes'):
        group = [getattr(p, channel) for p in unique.values()]
        if any(type(v) is not int or v < 0 for r in group for v in vars(r).values()):
            return 'inconclusive'
        for r in group:
            if (not r.landings >= r.assessed >= r.eligible >= r.confirmed >= r.return_base >= r.returned
                    or r.unsubscribed > r.confirmed or not r.eligible):
                return 'inconclusive'
        t = Arm(*(sum(getattr(r, key) for r in group) for key in Arm.__annotations__))
        if t.eligible < 100 or t.return_base < 10:
            return 'inconclusive'
        if F(t.assessed, t.landings) < F(9, 10) or F(t.return_base, t.confirmed) < F(9, 10):
            return 'inconclusive'
        totals[channel] = t
    a, b = totals['threads'], totals['notes']
    if (abs(F(b.assessed, b.landings) - F(a.assessed, a.landings)) > F(5, 100)
            or abs(F(b.return_base, b.confirmed) - F(a.return_base, a.confirmed)) > F(5, 100)):
        return 'inconclusive'
    if (F(b.returned, b.return_base) < F(a.returned, a.return_base)
            or F(b.unsubscribed, b.confirmed) > F(a.unsubscribed, a.confirmed)):
        return 'stop'
    delta = F(b.confirmed, b.eligible) - F(a.confirmed, a.eligible)
    wins = sum(p.notes.confirmed * p.threads.eligible > p.threads.confirmed * p.notes.eligible for p in unique.values())
    if delta < F(1, 100) or wins < 5:
        return 'retain_existing_mix'
    # A sensitivity check, not an estimate of any unobserved reader's status.
    ua, ub = a.landings - a.assessed, b.landings - b.assessed
    if F(b.confirmed, b.eligible + ub) <= F(a.confirmed + ua, a.eligible + ua):
        return 'inconclusive'
    return 'human_review_only'


def six(a=Arm(100, 100, 100, 10, 10, 5, 0), b=Arm(100, 100, 100, 11, 11, 6, 0)):
    return [Pair(k, a, b) for k in range(6)]


class Comparison(unittest.TestCase):
    def test_floor_and_nonpromotion(self):
        rows = six()
        self.assertEqual(decision(rows), 'human_review_only')
        self.assertEqual(decision(rows * 2), 'human_review_only')
        self.assertEqual(decision(rows[:5] * 2), 'inconclusive')
        self.assertEqual(decision(rows + [replace(rows[0], mature=False)]), 'stop')
        self.assertEqual(decision([replace(p, clear=False) for p in rows]), 'stop')
        self.assertEqual(decision([replace(p, mature=False) for p in rows]), 'inconclusive')

    def test_guardrails_can_veto_a_gain(self):
        b = six()[0].notes
        for arm in (replace(b, returned=5), replace(b, unsubscribed=1)):
            self.assertEqual(decision(six(b=arm)), 'stop')
        for arm in (replace(b, return_base=9), replace(b, return_base=None), replace(b, eligible=None),
                    replace(b, confirmed=None), replace(b, confirmed=True), replace(b, eligible=0),
                    replace(b, landings=120), replace(b, landings=106), replace(b, assessed=101)):
            self.assertEqual(decision(six(b=arm)), 'inconclusive')

    def test_unseen_visits_can_reverse_a_one_point_lead(self):
        a = six()[0].threads
        self.assertEqual(decision(six(a=replace(a, landings=102))), 'inconclusive')
        self.assertEqual(decision(six(a=replace(a, landings=101))), 'human_review_only')

    def test_dominant_piece_cannot_overrule_pairs(self):
        a = six()[0].threads
        rows = six(b=a)
        rows[0] = replace(rows[0], notes=Arm(100, 100, 100, 35, 35, 20, 0))
        self.assertEqual(decision(rows), 'retain_existing_mix')

    def test_existing_registry_reviews_counts_only_after_the_window(self):
        # Only temporary fixture input to the real engine floor. No observation or lesson is recorded.
        experiment = dict(status='completed', experiment_id='fixture', hypothesis='Matched placements',
                          primary_metric='new_free', guardrail='Return', decision_rule='Review only',
                          owner='fixture', minimum_observations=6, start='2026-11-02T05:00:00Z',
                          end='2026-11-16T05:00:00Z')
        observations = [dict(experiment_id='fixture', platform='threads', metric='new_free', unit='people',
                             window_kind='interval', source='https://example.org/fixture', timezone='America/New_York',
                             scope='matched', asset_id='test-'+str(n), start='2026-11-02T05:00:00Z',
                             end='2026-11-09T05:00:00Z', captured_at='2026-11-16T06:00:00Z',
                             availability='available', value=1) for n in range(6)]
        now = '2026-12-20T15:00:00Z'
        self.assertTrue(performance_decision(experiment, observations[:5] * 2, now).startswith('collect'))
        self.assertTrue(performance_decision(experiment, observations, now).startswith('review'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
