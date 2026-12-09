"""Decision 20's kept, trial and frozen channels (engine/buffer_channels.py), offline only.

Built and off: until Krish signs decision 20, nothing here changes which posts can go out or what Control
Center is told. The signed state is proved by patching DECISION_20_SIGNED; the ids are this engine's own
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


class ShippedOff(unittest.TestCase):
    def test_decision_20_is_unsigned_and_freezes_nothing(self):
        # Signing is one reviewed change: this test changes in the same commit as the date.
        self.assertIsNone(bc.DECISION_20_SIGNED)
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
    def test_kept_trial_and_frozen_split_the_pinned_channels_once_each(self):
        self.assertEqual(bc.KEPT_CHANNELS, {'instagram', 'youtube', 'substack-notes'})
        self.assertEqual(bc.TRIAL_CHANNELS, {'facebook': '2026-12-27'})
        self.assertEqual(bc.PROPOSED_FROZEN, {'x', 'threads', 'tiktok'})
        groups = [set(bc.KEPT_CHANNELS), set(bc.TRIAL_CHANNELS), set(bc.PROPOSED_FROZEN)]
        self.assertEqual(sum(len(g) for g in groups), len(bc.BUFFER_CHANNEL_ID))
        self.assertEqual(set().union(*groups), set(bc.BUFFER_CHANNEL_ID))


class Signed(unittest.TestCase):
    def setUp(self):
        SIGNED.start()
        self.addCleanup(SIGNED.stop)

    def test_a_frozen_id_is_refused_by_decision_20(self):
        self.assertEqual(bc.frozen_channels(), {'x', 'threads', 'tiktok'})
        for channel in ('x', 'threads', 'tiktok'):
            cid = bc.BUFFER_CHANNEL_ID[channel]
            [error] = bc.write_errors(channel, cid, IN_TRIAL)
            self.assertIn('frozen by decision 20', error)
            self.assertIn(cid, error)

    def test_a_frozen_id_is_refused_under_any_channel_name(self):
        [error] = bc.write_errors('instagram', bc.BUFFER_CHANNEL_ID['x'], IN_TRIAL)
        self.assertIn('x is frozen by decision 20', error)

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
        listed = [{'id': bc.BUFFER_CHANNEL_ID['x'], 'name': BUFFER_NAME['x'], 'service': CHANNELS['x'][0],
                   'isDisconnected': False, 'isLocked': False}]
        self.assertEqual(resolve_channel({'channel': 'x'}, listed)['id'], bc.BUFFER_CHANNEL_ID['x'])
        with self.assertRaisesRegex(ValueError, 'frozen by decision 20'):
            resolve_channel({'channel': 'x', 'due_at': '2026-12-20T15:00:00Z'}, listed, for_write=True)

    def test_a_write_is_judged_on_the_day_it_goes_out(self):
        from engine.run.release import slot_day
        self.assertEqual(slot_day({'due_at': '2026-12-28T15:00:00Z'}), AFTER)
        self.assertIsNone(slot_day({'due_at': None}))
        self.assertTrue(bc.write_errors('facebook', bc.BUFFER_CHANNEL_ID['facebook'],
                                        slot_day({'due_at': '2026-12-28T15:00:00Z'})))

    def test_control_center_is_told_the_kept_and_open_trial_channels(self):
        frozen_ids = {bc.BUFFER_CHANNEL_ID[c] for c in bc.PROPOSED_FROZEN}
        field = bc.report_field(IN_TRIAL)
        self.assertEqual(set(field['allowed']), set(bc.KEPT_CHANNELS) | {'facebook'})
        self.assertTrue(frozen_ids <= set(field['denied']))
        ended = bc.report_field(AFTER)
        self.assertEqual(set(ended['allowed']), set(bc.KEPT_CHANNELS))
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
