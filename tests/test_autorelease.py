"""The week's signed set, the edition gate and the keyword next step (engine/run/autorelease.py week_schedule_lane,
arm_step; engine/run/edition.py edition_sent_at), against the local Buffer stand-in only.

The plan Krish approved on 8 Dec 2026 (B3, B4 and M1): a week_schedule press is bound to the sha256 of the set it
pressed; a rebuilt line whose digest differs, and a line on a channel that is neither kept nor on trial, is refused;
the week holds while the previous Saturday did not send; the Saturday Note releases only once that day's edition has
sent; a released post with a keywords.json row puts 'Arm BRIEF on Instagram post <id>' in the next steps.

No test reaches Control Center, api.buffer.com, ManyChat, Substack or any media host. Every word, id, digest and
byte here is synthetic.
"""
import datetime as dt
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

try:
    from test_run_autorelease import BufferStandIn, account, fetch, line_digest, sha
except ImportError:  # run as tests.test_autorelease
    from tests.test_run_autorelease import BufferStandIn, account, fetch, line_digest, sha

from engine import buffer_channels, subscribe_gate
from engine.control_center import ProtocolError
from engine.buffer_channels import BUFFER_CHANNEL_ID
from engine.run import autorelease, board_tick, buffer_api, edition

class ClaimStore:
    """Control Center's report store, as the week's line claims use it: post a report, read it back by run_id."""

    def __init__(self):
        self.reports, self.posted = {}, []

    def post_report(self, report):
        self.posted.append(report['run_id'])
        if report['run_id'] in self.reports:
            return {'accepted': False}
        self.reports[report['run_id']] = {'report': report, 'mode': 'live', 'payload_sha256': report['payload_sha256']}
        return {'accepted': True}

    def read_report(self, run_id):
        if run_id not in self.reports:
            raise ProtocolError('not_found')
        return self.reports[run_id]


MONDAY = '2026-12-14'
PREVIOUS_SATURDAY = dt.date(2026, 12, 12)
SATURDAY = dt.date(2026, 12, 19)
NOW = '2026-12-15T14:00:00Z'  # Tuesday 09:00 New York: an hour before the Instagram line
DUE_IG = '2026-12-15T15:00:00Z'
DUE_FB = '2026-12-15T15:30:00Z'
NOTE_NOW = '2026-12-19T14:00:00Z'  # Saturday 09:00 New York, an hour after Brain Food's 08:00 send
DUE_NOTE = '2026-12-19T15:00:00Z'
P_IG, P_NOTE, P_X, P_FB = ('bbbbbbbbbbbbbbbbbbbbbb01', 'bbbbbbbbbbbbbbbbbbbbbb02', 'bbbbbbbbbbbbbbbbbbbbbb03',
                           'bbbbbbbbbbbbbbbbbbbbbb04')
BRIEF_LINE = next(k['line'] for k in subscribe_gate.keywords()['keywords'] if k['keyword'] == 'BRIEF')
WORDS_IG = 'Synthetic fixture words for the Instagram reel.\n\n' + BRIEF_LINE
WORDS_NOTE = 'Synthetic fixture question for the Saturday Note?'
WORDS_X = 'Synthetic fixture words for an x post.'
WORDS_FB = 'Synthetic fixture words for the Facebook mirror.'
IMAGE = b'synthetic week schedule image bytes\n'
SENT = {PREVIOUS_SATURDAY: dt.datetime(2026, 12, 12, 13, 0, tzinfo=dt.timezone.utc),
        SATURDAY: dt.datetime(2026, 12, 19, 13, 0, tzinfo=dt.timezone.utc)}


def week_line(slot_id, channel, words, draft, due, kind='post', assets=(), meta=None, channel_id=None,
              fmt='text'):
    item = {'slot_id': slot_id, 'channel': channel, 'format': fmt, 'due_at': due, 'link_placement': None,
            'publish_mode': 'engine', 'buffer_draft_id': draft, 'words': words, 'assets': list(assets),
            'meta': meta, 'buffer_channel_id': channel_id or BUFFER_CHANNEL_ID[channel], 'payload_sha256': None}
    item['payload_sha256'] = line_digest(item)
    return dict(item, kind=kind)


def week_set(lines, week_of=MONDAY):
    return json.dumps({'schema': autorelease.WEEK_SCHEDULE_SCHEMA, 'week_of': week_of, 'lines': lines},
                      sort_keys=True, separators=(',', ':'))


def press(text, decision='approved', at='2026-12-13T20:00:00Z', week_of=MONDAY):
    return {'proposal_id': 'makeyourmindup:week_schedule:' + week_of, 'stage': autorelease.WEEK_SCHEDULE_STAGE,
            'decision': decision, 'decided_at': at, 'week_of': week_of, 'exact_payload': text,
            'payload_sha256': hashlib.sha256(text.encode('utf-8')).hexdigest()}


class Week:
    """Buffer drafts for an Instagram post, the Saturday Note, an x post and a Facebook mirror, and the lines that sign
    them exactly as the drafts stand."""

    def __init__(self, buf):
        self.buf = buf
        buf.media['ig1.png'] = IMAGE
        common = {'status': 'draft', 'dueAt': None, 'schedulingType': 'automatic', 'via': 'api'}
        image = {'type': 'image', 'source': buf.base + '/media/ig1.png', 'mimeType': 'image/png',
                 'image': {'altText': 'Synthetic alt text', 'userTags': None}}
        buf.posts = {
            P_IG: dict(common, id=P_IG, text=WORDS_IG, channelId=BUFFER_CHANNEL_ID['instagram'],
                       channelService='instagram', channel=account('instagram', BUFFER_CHANNEL_ID['instagram']),
                       assets=[image],
                       metadata={'__typename': 'InstagramPostMetadata', 'type': 'post', 'shouldShareToFeed': True,
                                 'isAiGenerated': None, 'firstComment': None, 'link': None, 'stickerFields': None,
                                 'geolocation': None}),
            P_NOTE: dict(common, id=P_NOTE, text=WORDS_NOTE, channelId=BUFFER_CHANNEL_ID['substack-notes'],
                         channelService='substack',
                         channel=account('substack-notes', BUFFER_CHANNEL_ID['substack-notes']), assets=[],
                         metadata={'__typename': 'SubstackPostMetadata', 'type': 'post', 'linkAttachment': None}),
            P_X: dict(common, id=P_X, text=WORDS_X, channelId=BUFFER_CHANNEL_ID['x'], channelService='twitter',
                      channel=account('x', BUFFER_CHANNEL_ID['x']), assets=[],
                      metadata={'__typename': 'TwitterPostMetadata', 'type': 'post', 'isAiGenerated': False,
                                'threadCount': 0, 'retweet': None}),
            P_FB: dict(common, id=P_FB, text=WORDS_FB, channelId=BUFFER_CHANNEL_ID['facebook'],
                       channelService='facebook', channel=account('facebook', BUFFER_CHANNEL_ID['facebook']),
                       assets=[], metadata={'__typename': 'FacebookPostMetadata', 'type': 'post',
                                            'firstComment': None, 'linkAttachment': None})}

    def ig(self, **extra):
        post = self.buf.posts[P_IG]
        args = dict(assets=[sha(IMAGE)], meta=buffer_api.signed_meta(post, [sha(IMAGE)]), fmt='single-image')
        args.update(extra)
        return week_line('ig-tue', 'instagram', post['text'], P_IG, DUE_IG, **args)

    def note(self, due=DUE_NOTE):
        post = self.buf.posts[P_NOTE]
        return week_line('note-sat', 'substack-notes', post['text'], P_NOTE, due, kind='question',
                         meta=buffer_api.signed_meta(post, []))

    def x(self):
        post = self.buf.posts[P_X]
        return week_line('x-tue', 'x', post['text'], P_X, DUE_IG, meta=buffer_api.signed_meta(post, []))

    def fb(self):
        post = self.buf.posts[P_FB]
        return week_line('fb-tue', 'facebook', post['text'], P_FB, DUE_FB, meta=buffer_api.signed_meta(post, []))


class WeekScheduleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.buf = BufferStandIn().__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.buf.__exit__()

    def setUp(self):
        self.buf.reset()
        self.claims = ClaimStore()
        self.week = Week(self.buf)
        self.sent = dict(SENT)
        # Every route stands as recorded passed here; the release tests prove the real record holds.
        for patcher in (mock.patch.object(autorelease, 'route_holds', lambda slot, as_of: ([], True, '2026-12-01')),
                        mock.patch.object(autorelease, 'WEEK_SCHEDULE_LIVE', True)):
            patcher.start()
            self.addCleanup(patcher.stop)

    def sent_at(self, saturday):
        return self.sent.get(saturday)

    def run_lane(self, presses, now=NOW, deliver=True, urgency=1):
        run = autorelease.Run(self.buf.client(), now, deliver, fetch)
        run.cc = self.claims
        # Below U4 no subscribe route is required (intensity.json conversion); test_the_gate_still_runs_at_u5 proves
        # the gate is code on this path too.
        run.urgency = urgency
        summary = {}
        autorelease.week_schedule_lane(run, presses, now, summary, sent_at=self.sent_at)
        return run, summary

    def reads(self, post_id=None):
        return [c for c in self.buf.calls if c['op'] == 'GetPost'
                and (post_id is None or c['variables']['input']['id'] == post_id)]

    # Built and off

    def test_off_by_default_it_reads_nothing_and_schedules_nothing(self):
        self.assertIs(autorelease.week_schedule_live(), True)  # the patch above
        mock.patch.stopall()
        self.assertIs(autorelease.WEEK_SCHEDULE_LIVE, False, 'turning it on starts real posting: decision 20 first')
        self.assertIs(autorelease.week_schedule_live(), False)
        run, summary = self.run_lane([press(week_set([self.week.ig()]))])
        self.assertEqual(summary['week_schedule'], {'live': False, 'presses': 1, 'weeks': {MONDAY: 'off'}})
        self.assertEqual((run.slots, run.holds, self.buf.calls), ({}, {}, []))

    # content-engine's own press (its contract 1.40.0), on a card its own code printed

    def card(self):
        path = Path(__file__).resolve().parent / 'fixtures' / 'content-engine-week-schedule.json'
        return json.loads(path.read_text(encoding='utf-8'))

    def board(self, view):
        class View(board_tick.Board):
            asked = []

            def _request(self, method, route, body=None):
                self.asked.append(route)
                return view if MONDAY in route else {'ok': True, 'model': {}}
        View.asked = []
        return View('synthetic-key')

    def test_the_board_press_is_read_in_content_engines_shape_and_bound_to_its_own_digest(self):
        view = self.card()
        card = view['model']['week_schedule']
        got = board_tick.board_week_schedule(view, MONDAY)
        self.assertEqual((got['decision'], got['decided_at'], got['week_of'], got['schema']),
                         ('approved', '2026-12-14T09:00:00Z', MONDAY, 'content-engine-week-schedule/1'))
        self.assertEqual(got['payload_sha256'], board_tick.week_schedule_sha256(MONDAY, card['lines']))
        self.assertEqual([line['kind'] for line in got['lines']], ['post', 'post', 'post', 'note'])
        card['lines'][0]['caption_sha256'] = '5' * 64
        with self.assertRaises(board_tick.BoardError) as caught:
            board_tick.board_week_schedule(view, MONDAY)
        self.assertEqual(caught.exception.code, 'board_week_schedule_digest_mismatch')
        self.assertIsNone(board_tick.board_week_schedule({'model': {}}, MONDAY))  # its switch is off
        for state in ('held', 'empty', 'waiting'):
            card['state'] = state
            self.assertIsNone(board_tick.board_week_schedule(view, MONDAY), state)

    def test_a_board_press_is_named_for_what_it_lacks_and_schedules_nothing(self):
        run = autorelease.Run(self.buf.client(), NOW, True, fetch)
        run.cc, run.urgency, summary = self.claims, 1, {}
        autorelease.week_schedule_lane(run, [], NOW, summary, board=self.board(self.card()), sent_at=self.sent_at)
        self.assertEqual(summary['week_schedule']['weeks'], {MONDAY: 'week_schedule_names_no_drafts'})
        self.assertEqual((run.holds, run.slots, self.buf.calls), ({'week_schedule_names_no_drafts': 1}, {'held': 1}, []))

    def test_not_this_week_on_the_board_stops_an_earlier_yes(self):
        for state in ('declined', 'changed'):
            view = self.card()
            view['model']['week_schedule'].update(state=state, approved_at=None)
            run = autorelease.Run(self.buf.client(), NOW, True, fetch)
            run.cc, run.urgency, summary = self.claims, 1, {}
            autorelease.week_schedule_lane(run, [press(week_set([self.week.ig()]))], NOW, summary,
                                           board=self.board(view), sent_at=self.sent_at)
            self.assertEqual(summary['week_schedule']['weeks'], {MONDAY: 'not_approved'}, state)
            self.assertNotIn('scheduled', run.slots)
            self.assertNotIn('week_schedule_undated', run.holds)

    def test_while_the_lane_is_off_the_board_is_never_asked(self):
        with mock.patch.object(autorelease, 'WEEK_SCHEDULE_LIVE', False):
            board = self.board(self.card())
            found, codes = autorelease.week_schedule_presses([], board, [MONDAY])
        self.assertEqual((found, codes, board.asked), ({MONDAY: []}, [], []))

    # A signed set releases exactly its lines

    def test_a_signed_set_schedules_exactly_its_line_and_names_the_keyword_step(self):
        run, summary = self.run_lane([press(week_set([self.week.ig()]))])
        self.assertEqual(run.holds, {})
        self.assertEqual(run.slots, {'scheduled': 1})
        self.assertEqual(summary['week_schedule']['weeks'], {MONDAY: 'read'})
        sent = [c['variables']['input'] for c in self.buf.mutations()]
        self.assertEqual([(s['id'], s['dueAt'], s['text']) for s in sent], [(P_IG, DUE_IG, WORDS_IG)])
        # The caption ends on BRIEF's line in specs/keywords.json: the next step names the post to arm.
        self.assertEqual(len(run.next_steps), 1)
        step = run.next_steps[0]
        self.assertEqual(step['line'], 'Arm BRIEF on Instagram post ' + P_IG)
        self.assertEqual((step['buffer_post_id'], step['keyword'], step['waits_on'], step['status']),
                         (P_IG, 'BRIEF', 'krish', 'scheduled'))
        self.assertEqual((step['publish_at'], step['when'], step['instagram_post_id']),
                         ('2026-12-15T15:00:00+00:00', '2026-12-15', None))
        # A second run is a no-op that still names the step, once.
        run, _ = self.run_lane([press(week_set([self.week.ig()]))])
        self.assertEqual(run.slots, {'already_scheduled': 1})
        self.assertEqual(len(self.buf.mutations()), 1)
        self.assertEqual([s['buffer_post_id'] for s in run.next_steps], [P_IG])

    def test_a_released_line_is_claimed_and_never_scheduled_again(self):
        # Defect 6 of the 8 Dec review: a released post put back to draft is not rescheduled by the same yes.
        run, _ = self.run_lane([press(week_set([self.week.ig()]))])
        self.assertEqual(run.slots, {'scheduled': 1})
        self.assertEqual(len(self.claims.reports), 1)
        self.buf.posts[P_IG]['status'] = 'draft'
        self.buf.posts[P_IG].pop('dueAt', None)
        run, _ = self.run_lane([press(week_set([self.week.ig()]))])
        self.assertEqual(run.holds, {'acted_once_now_a_draft': 1})
        self.assertEqual(len(self.buf.mutations()), 1)
        self.assertEqual(len(self.claims.reports), 1)

    def test_a_claim_that_cannot_be_read_holds_the_line_loudly(self):
        self.claims = None
        run, _ = self.run_lane([press(week_set([self.week.ig()]))])
        self.assertEqual(run.holds, {'week_claim_unreadable': 1})
        self.assertIn('week_claim_unreadable', run.loud)
        self.assertEqual(self.buf.mutations(), [])

    def test_a_dry_run_claims_nothing(self):
        self.run_lane([press(week_set([self.week.ig()]))], deliver=False)
        self.assertEqual(self.claims.posted, [])

    def test_the_gate_still_runs_at_u5(self):
        # At U5 every post carries a subscribe route (Ruling, Krish, 2026-11-11). BRIEF is not armed, so its line is
        # no route yet: the line holds loudly before any edit, exactly as a go-live line does.
        run, _ = self.run_lane([press(week_set([self.week.ig()]))], urgency=5)
        self.assertEqual(run.holds, {'subscribe_route_missing': 1})
        self.assertEqual((self.buf.mutations(), run.next_steps), ([], []))

    def test_a_dry_run_schedules_nothing_and_names_no_step(self):
        run, _ = self.run_lane([press(week_set([self.week.ig()]))], deliver=False)
        self.assertEqual(run.slots, {'would_schedule': 1})
        self.assertEqual((self.buf.mutations(), run.next_steps), ([], []))

    # Refusals

    def test_a_changed_caption_is_refused(self):
        signed = self.week.ig()
        self.buf.posts[P_IG]['text'] = WORDS_IG.replace('reel', 'reel, edited')
        run, _ = self.run_lane([press(week_set([signed]))])
        self.assertEqual(run.holds, {'draft_differs_from_signed': 1})
        self.assertEqual((self.buf.mutations(), run.next_steps), ([], []))
        self.assertEqual(self.buf.posts[P_IG]['status'], 'draft')

    def test_a_set_that_is_not_the_one_he_pressed_is_refused_loudly(self):
        text = week_set([self.week.ig()])
        tampered = dict(press(text), exact_payload=text.replace('Synthetic fixture', 'Other fixture'))
        run, summary = self.run_lane([tampered])
        self.assertEqual(run.holds, {'week_schedule_digest_mismatch': 1})
        self.assertIn('week_schedule_digest_mismatch', run.loud)
        self.assertEqual(self.buf.calls, [])

    def test_a_line_whose_digest_differs_is_refused_loudly(self):
        line = dict(self.week.ig(), words='Words other than the ones the line digest signs.\n\n' + BRIEF_LINE)
        run, _ = self.run_lane([press(week_set([line]))])
        self.assertEqual(run.holds, {'week_line_digest_mismatch': 1})
        self.assertIn('week_line_digest_mismatch', run.loud)
        self.assertEqual(self.buf.calls, [])

    def test_a_set_for_another_week_or_with_an_unknown_kind_is_refused(self):
        run, _ = self.run_lane([press(week_set([self.week.ig()], week_of='2026-12-21'))])
        self.assertEqual(run.holds, {'week_schedule_wrong_week': 1})
        bad = dict(self.week.ig(), kind='story')
        run, _ = self.run_lane([press(week_set([bad]))])
        self.assertEqual(run.holds, {'week_schedule_line_malformed': 1})
        self.assertEqual(self.buf.calls, [])

    def test_a_channel_that_is_not_kept_or_on_trial_is_refused_before_any_read(self):
        run, _ = self.run_lane([press(week_set([self.week.ig(), self.week.x()]))])
        self.assertEqual(run.holds, {'channel_not_kept': 1})
        self.assertEqual(run.slots, {'held': 1, 'scheduled': 1})
        self.assertEqual(self.reads(P_X), [])
        self.assertNotIn(P_X, json.dumps([c['variables'] for c in self.buf.mutations()]))

    def test_facebook_releases_inside_its_trial_and_is_refused_after_it(self):
        run, _ = self.run_lane([press(week_set([self.week.fb()]))])
        self.assertNotIn('channel_not_kept', run.holds)
        self.assertEqual(run.slots, {'scheduled': 1}, 'inside the trial the line goes on through the release checks')
        self.buf.calls.clear()
        with mock.patch.dict(buffer_channels.TRIAL_CHANNELS, {'facebook': '2026-12-14'}):
            run, _ = self.run_lane([press(week_set([self.week.fb()]))])
        self.assertEqual(run.holds, {'channel_not_kept': 1})
        self.assertEqual(self.reads(P_FB), [])

    def test_a_frozen_channel_id_under_a_kept_name_is_refused(self):
        line = self.week.ig(channel_id=BUFFER_CHANNEL_ID['x'])
        run, _ = self.run_lane([press(week_set([line]))])
        self.assertEqual(run.holds, {'channel_id_not_pinned': 1})
        self.assertIn('channel_id_not_pinned', run.loud)
        self.assertEqual(self.buf.calls, [])

    def test_a_press_he_took_back_schedules_nothing_and_an_earlier_yes_still_live_is_loud(self):
        text = week_set([self.week.ig()])
        self.run_lane([press(text)])
        self.assertEqual(self.buf.posts[P_IG]['status'], 'scheduled')
        self.buf.calls.clear()
        run, summary = self.run_lane([press(text), press(text, decision='declined', at='2026-12-14T09:00:00Z')])
        self.assertEqual(summary['week_schedule']['weeks'], {MONDAY: 'not_approved'})
        self.assertEqual(self.buf.mutations(), [])
        self.assertIn('scheduled_after_decline', run.loud)

    def test_an_undated_press_holds_loudly(self):
        run, _ = self.run_lane([press(week_set([self.week.ig()]), at=None)])
        self.assertEqual(run.holds, {'week_schedule_undated': 1})
        self.assertIn('week_schedule_undated', run.loud)
        self.assertEqual(self.buf.calls, [])

    # The edition gate

    def test_the_week_holds_while_the_previous_saturday_did_not_send(self):
        del self.sent[PREVIOUS_SATURDAY]
        run, summary = self.run_lane([press(week_set([self.week.ig(), self.week.note()]))])
        self.assertEqual(run.holds, {'previous_edition_not_sent': 2})
        self.assertEqual(summary['week_schedule']['weeks'], {MONDAY: 'previous_edition_not_sent'})
        self.assertEqual(run.loud, [], 'an unsent edition is the expected state before the first send: quiet')
        self.assertEqual(self.buf.calls, [])

    def test_the_saturday_note_is_held_until_that_days_edition_has_sent(self):
        del self.sent[SATURDAY]
        text = week_set([self.week.note()])
        run, _ = self.run_lane([press(text)], now=NOTE_NOW)
        self.assertEqual(run.holds, {'edition_not_sent_yet': 1})
        self.assertEqual(self.buf.calls, [])
        self.sent[SATURDAY] = SENT[SATURDAY]
        run, _ = self.run_lane([press(text)], now=NOTE_NOW)
        self.assertEqual(run.holds, {})
        self.assertEqual(run.slots, {'scheduled': 1})
        self.assertEqual([c['variables']['input']['id'] for c in self.buf.mutations()], [P_NOTE])
        self.assertEqual(run.next_steps, [], 'a Note carries no keyword step')

    def test_a_question_line_on_another_day_or_channel_is_refused(self):
        line = self.week.note(due='2026-12-18T15:00:00Z')
        run, _ = self.run_lane([press(week_set([line]))], now=NOTE_NOW)
        self.assertEqual(run.holds, {'question_line_misplaced': 1})
        line = dict(self.week.ig(), kind='question')
        run, _ = self.run_lane([press(week_set([line]))])
        self.assertEqual(run.holds, {'question_line_misplaced': 1})
        self.assertEqual(self.buf.calls, [])


class ArmStepTests(unittest.TestCase):
    LINE = {'channel': 'instagram', 'due_at': DUE_IG, 'words': WORDS_IG}

    def post(self, **extra):
        return dict({'id': P_IG, 'status': 'scheduled', 'text': WORDS_IG, 'dueAt': DUE_IG}, **extra)

    def test_a_sent_post_is_named_by_its_instagram_id(self):
        post = self.post(status='sent', sentAt='2026-12-15T15:00:04Z',
                         externalLink='https://www.instagram.com/reel/SyntheticCode1/')
        step = autorelease.arm_step(self.LINE, post)
        self.assertEqual(step['line'], 'Arm BRIEF on Instagram post SyntheticCode1')
        self.assertEqual((step['instagram_post_id'], step['buffer_post_id'], step['status'], step['publish_at']),
                         ('SyntheticCode1', P_IG, 'sent', '2026-12-15T15:00:04+00:00'))

    def test_no_keyword_line_no_step_and_never_another_channel(self):
        self.assertIsNone(autorelease.arm_step(self.LINE, self.post(text='Synthetic words, no keyword line.')))
        self.assertIsNone(autorelease.arm_step(dict(self.LINE, channel='facebook'), self.post()))

    def test_curly_quotes_and_spacing_match_as_the_gate_matches(self):
        curly = 'Synthetic words.\n' + BRIEF_LINE.replace("'", '’').replace(' ', '  ') + '\n'
        self.assertIsNotNone(autorelease.arm_step(self.LINE, self.post(text=curly)))

    def test_a_proposed_keyword_line_names_no_step(self):
        with tempfile.TemporaryDirectory() as folder:
            value = subscribe_gate.keywords()
            for row in value['keywords']:
                row['line_status'] = 'proposed'
            path = Path(folder) / 'specs' / 'keywords.json'
            path.parent.mkdir()
            path.write_text(json.dumps(value), encoding='utf-8')
            self.assertIsNone(autorelease.arm_step(self.LINE, self.post(), folder))


class EditionSentAtTests(unittest.TestCase):
    NOW = '2026-12-12T15:00:00Z'

    def record(self, **extra):
        return dict({'edition_date': '2026-12-12', 'outcome': 'published',
                     'post_url': 'https://home.makeyourmindup.ai/p/synthetic-fixture-edition',
                     'sent_at': '2026-12-12T08:00:12-05:00'}, **extra)

    def test_a_published_record_gives_the_send_time(self):
        at = edition.edition_sent_at(PREVIOUS_SATURDAY, self.NOW, record=self.record())
        self.assertEqual(at, dt.datetime(2026, 12, 12, 13, 0, 12, tzinfo=dt.timezone.utc))
        self.assertEqual(edition.edition_sent_at('2026-12-12', self.NOW, record=self.record()), at)

    def test_anything_less_than_a_read_back_send_is_no_send(self):
        for record in (self.record(outcome='scheduled'), self.record(sent_at=None),
                       self.record(edition_date='2026-12-05'), self.record(sent_at='2026-12-13T08:00:00-05:00'),
                       self.record(post_url='https://example.invalid/p/x'), self.record(sent_at='not a time'),
                       self.record(sent_at='2026-12-12T16:00:00Z')):  # after now: not a send yet
            self.assertIsNone(edition.edition_sent_at(PREVIOUS_SATURDAY, self.NOW, record=record), record)
        self.assertIsNone(edition.edition_sent_at(dt.date(2026, 12, 11), self.NOW, record=self.record()))

    def test_the_saved_record_and_the_card_are_read_when_none_is_given(self):
        with tempfile.TemporaryDirectory() as root:
            self.assertIsNone(edition.edition_sent_at(PREVIOUS_SATURDAY, self.NOW, root=root))
            folder = Path(root) / edition.SCRATCH / '2026-12-12'
            folder.mkdir(parents=True)
            (folder / 'record.json').write_text(json.dumps(self.record()), encoding='utf-8')
            self.assertIsNotNone(edition.edition_sent_at(PREVIOUS_SATURDAY, self.NOW, root=root))
        card = {'edition': {'edition_date': '2026-12-12', 'state': 'sent', 'sent_at': '2026-12-12T13:00:00Z'}}
        with tempfile.TemporaryDirectory() as root:
            self.assertIsNotNone(edition.edition_sent_at(PREVIOUS_SATURDAY, self.NOW, card=card, root=root))
            waiting = {'edition': dict(card['edition'], state='approved')}
            self.assertIsNone(edition.edition_sent_at(PREVIOUS_SATURDAY, self.NOW, card=waiting, root=root))


class AutoreleaseSummaryTests(unittest.TestCase):
    def test_the_summary_carries_the_week_and_the_next_steps(self):
        try:
            from test_control_center import StandIn
        except ImportError:
            from tests.test_control_center import StandIn
        with StandIn() as cc, BufferStandIn() as buf:
            cc.decisions = []
            summary, code = autorelease.autorelease(cc.client(), buf.client(), NOW, False, fetch)
        self.assertEqual(code, 0, summary)
        self.assertEqual(summary['week_schedule'], {'live': False, 'presses': 0, 'weeks': {}})
        # A count only: the step itself, with its post, reaches Krish through the measure report (defect 5a).
        self.assertEqual(summary['next_steps'], 0)


if __name__ == '__main__':
    unittest.main()
