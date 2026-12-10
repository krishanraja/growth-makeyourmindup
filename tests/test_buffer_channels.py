"""Decision 20's kept, trial, approval-only and frozen channels (engine/buffer_channels.py), offline only.

Signed by Krish on 10 Dec 2026 (DECISION_20_SIGNED). The unsigned state is still proved by patching it to None; the ids are this engine's own
pinned table, never a person's.
"""
import datetime as dt
import unittest
from unittest import mock

from engine import buffer_channels as bc
from engine.control_center import build_report, objective, v17_errors

SIGNED = mock.patch.object(bc, 'DECISION_20_SIGNED', '2026-12-10')
IN_TRIAL, LAST_DAY, AFTER = '2026-12-20', '2026-12-27', '2026-12-28'
NOW = dt.datetime.fromisoformat('2026-12-20T15:00:00+00:00')


class SignedOn10Dec(unittest.TestCase):
    def test_decision_20_is_signed_and_freezes_only_tiktok(self):
        # Ruling (Krish, 2026-12-10): signed. This test changed in the same commit as the date.
        self.assertEqual(bc.DECISION_20_SIGNED, '2026-12-10')
        self.assertEqual(bc.frozen_channels(), frozenset({'tiktok'}))
        self.assertEqual(bc.write_errors('x', bc.BUFFER_CHANNEL_ID['x'], IN_TRIAL, draft=True), [])
        self.assertTrue(bc.write_errors('x', bc.BUFFER_CHANNEL_ID['x'], IN_TRIAL))
        self.assertEqual(bc.write_errors('threads', bc.BUFFER_CHANNEL_ID['threads'], AFTER), [])


UNSIGNED = mock.patch.object(bc, 'DECISION_20_SIGNED', None)


class UnsignedChangesNothing(unittest.TestCase):
    """What the switch did while it was off: kept as proof that signing alone moved the channels."""
    def setUp(self):
        UNSIGNED.start()
        self.addCleanup(UNSIGNED.stop)

    def test_unsigned_freezes_nothing(self):
        self.assertEqual(bc.frozen_channels(), frozenset())

    def test_every_pinned_channel_is_still_accepted_on_any_day(self):
        for day in (IN_TRIAL, AFTER, '2027-06-01'):
            for channel, cid in bc.BUFFER_CHANNEL_ID.items():
                self.assertEqual(bc.write_errors(channel, cid, day), [], (channel, day))
                self.assertEqual(bc.channel_id_errors(channel, cid), [], channel)
                self.assertEqual(bc.decision_20_errors(channel, day), [], (channel, day))

    def test_the_report_is_what_it_was_before(self):
        for day in (IN_TRIAL, AFTER):
            field = bc.report_field(day)
            self.assertEqual(field['allowed'], dict(sorted(bc.BUFFER_CHANNEL_ID.items())))
            self.assertEqual(field['denied'], sorted(set(bc.DENIED_CHANNELS) | set(bc.HANDED_OFF_CHANNELS)))


class TheProposal(unittest.TestCase):
    def test_kept_trial_approval_only_and_frozen_split_the_pinned_channels_once_each(self):
        # Personal social media plan, locked 10 Dec 2026: Threads kept, X approval-only in 7 slots, TikTok native.
        self.assertEqual(bc.KEPT_CHANNELS, {'instagram', 'youtube', 'substack-notes', 'threads'})
        self.assertEqual(bc.TRIAL_CHANNELS, {'facebook': '2026-12-27'})
        self.assertEqual(bc.APPROVAL_ONLY_CHANNELS, {'x': 7})
        self.assertEqual(bc.PROPOSED_FROZEN, {'tiktok'})
        groups = [set(bc.KEPT_CHANNELS), set(bc.TRIAL_CHANNELS), set(bc.APPROVAL_ONLY_CHANNELS),
                  set(bc.PROPOSED_FROZEN)]
        self.assertEqual(sum(len(g) for g in groups), len(bc.BUFFER_CHANNEL_ID))
        self.assertEqual(set().union(*groups), set(bc.BUFFER_CHANNEL_ID))


class Signed(unittest.TestCase):
    def setUp(self):
        SIGNED.start()
        self.addCleanup(SIGNED.stop)

    def test_a_frozen_id_is_refused_by_decision_20_even_as_a_draft(self):
        self.assertEqual(bc.frozen_channels(), {'tiktok'})
        cid = bc.BUFFER_CHANNEL_ID['tiktok']
        for draft in (False, True):
            [error] = bc.write_errors('tiktok', cid, IN_TRIAL, draft)
            self.assertIn('frozen by decision 20', error)
            self.assertIn('natively', error)
            self.assertIn(cid, error)

    def test_a_frozen_id_is_refused_under_any_channel_name(self):
        [error] = bc.write_errors('instagram', bc.BUFFER_CHANNEL_ID['tiktok'], IN_TRIAL)
        self.assertIn('tiktok is frozen by decision 20', error)

    def test_x_takes_a_draft_for_krish_to_approve_and_never_a_scheduled_post(self):
        cid = bc.BUFFER_CHANNEL_ID['x']
        for day in (IN_TRIAL, AFTER, None):
            self.assertEqual(bc.write_errors('x', cid, day, draft=True), [], day)
            [error] = bc.write_errors('x', cid, day)
            self.assertIn('approval-only by decision 20', error)
            self.assertIn(cid, error)
        [error] = bc.write_errors('instagram', cid, IN_TRIAL)  # under any name
        self.assertIn('x is approval-only', error)

    def test_threads_is_kept(self):
        cid = bc.BUFFER_CHANNEL_ID['threads']
        for day in (IN_TRIAL, AFTER):
            self.assertEqual(bc.write_errors('threads', cid, day), [])

    def test_kept_channels_post_on_any_day(self):
        for channel in bc.KEPT_CHANNELS:
            for day in (IN_TRIAL, AFTER, '2027-06-01'):
                self.assertEqual(bc.write_errors(channel, bc.BUFFER_CHANNEL_ID[channel], day), [])

    def test_the_trial_is_open_to_its_last_day_and_refused_after(self):
        cid = bc.BUFFER_CHANNEL_ID['facebook']
        for day in (IN_TRIAL, LAST_DAY):
            self.assertTrue(bc.trial_open('facebook', day))
            self.assertEqual(bc.write_errors('facebook', cid, day), [], day)
        self.assertFalse(bc.trial_open('facebook', AFTER))
        [error] = bc.write_errors('facebook', cid, AFTER)
        self.assertIn('trial ended on 2026-12-27', error)
        self.assertIn('unless Krish extends it', error)

    def test_an_extended_trial_is_open_again(self):
        with mock.patch.dict(bc.TRIAL_CHANNELS, {'facebook': '2027-01-10'}):
            self.assertEqual(bc.write_errors('facebook', bc.BUFFER_CHANNEL_ID['facebook'], AFTER), [])

    def test_the_other_refusals_still_come_first(self):
        # A handed-off or another venture's id is refused for what it is, signed or not.
        linkedin = next(iter(bc.HANDED_OFF_CHANNELS))
        self.assertIn("growth-mindmake's", bc.write_errors('x', linkedin, IN_TRIAL)[0])
        denied = next(iter(bc.DENIED_CHANNELS))
        self.assertIn("another venture's", bc.write_errors('youtube', denied, IN_TRIAL)[0])

    def test_reading_a_frozen_channel_is_never_refused(self):
        # Decision 20 stops writes only: the measure and learn jobs, the ledger and the pre-send check pin by id.
        for channel, cid in bc.BUFFER_CHANNEL_ID.items():
            self.assertEqual(bc.channel_id_errors(channel, cid), [], channel)
        self.assertEqual(bc.read_channel(bc.BUFFER_CHANNEL_ID['x']), 'x')

    def test_release_resolves_a_frozen_channel_for_reading_and_refuses_it_for_writing(self):
        from engine.run.release import BUFFER_NAME, CHANNELS, resolve_channel
        listed = [{'id': bc.BUFFER_CHANNEL_ID['tiktok'], 'name': BUFFER_NAME['tiktok'],
                   'service': CHANNELS['tiktok'][0], 'isDisconnected': False, 'isLocked': False}]
        self.assertEqual(resolve_channel({'channel': 'tiktok'}, listed)['id'], bc.BUFFER_CHANNEL_ID['tiktok'])
        with self.assertRaisesRegex(ValueError, 'frozen by decision 20'):
            resolve_channel({'channel': 'tiktok', 'due_at': '2026-12-20T15:00:00Z', 'publish_mode': 'engine'},
                            listed, for_write=True)

    def test_a_write_is_judged_on_the_day_it_goes_out(self):
        from engine.run.release import slot_day
        self.assertEqual(slot_day({'due_at': '2026-12-28T15:00:00Z'}), AFTER)
        self.assertIsNone(slot_day({'due_at': None}))
        self.assertTrue(bc.write_errors('facebook', bc.BUFFER_CHANNEL_ID['facebook'],
                                        slot_day({'due_at': '2026-12-28T15:00:00Z'})))

    def test_control_center_is_told_the_kept_approval_only_and_open_trial_channels(self):
        frozen_ids = {bc.BUFFER_CHANNEL_ID[c] for c in bc.PROPOSED_FROZEN}
        field = bc.report_field(IN_TRIAL)
        self.assertEqual(set(field['allowed']), set(bc.KEPT_CHANNELS) | {'facebook', 'x'})
        self.assertTrue(frozen_ids <= set(field['denied']))
        ended = bc.report_field(AFTER)
        self.assertEqual(set(ended['allowed']), set(bc.KEPT_CHANNELS) | {'x'})
        self.assertIn(bc.BUFFER_CHANNEL_ID['facebook'], ended['denied'])
        for chans in (field, ended):
            self.assertEqual(set(chans), {'allowed', 'denied'})  # the 1.17.0 field takes no other key
            self.assertEqual(v17_errors({'buffer_channels': chans}), [])
            report = build_report('makeyourmindup:test:d20', 'synthetic', NOW, 'abc123', NOW, 'held',
                                  [objective('paid_boosts_usd', reason='Nothing is spent')],
                                  [{'line': 'TEST FIXTURE ONLY.'}], [], [], [{'reason': 'Nothing to do', 'detail': None}],
                                  buffer_channels=chans)
            self.assertEqual(report['buffer_channels'], chans)


if __name__ == '__main__':
    unittest.main()
