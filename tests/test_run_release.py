"""Release Gate regression tests: past Buffer failures encoded as code.

Synthetic fixtures only. Nothing here reaches Buffer or any network.
"""
import contextlib
import copy
import importlib.util
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
from tests.decision20 import setUpModule, tearDownModule  # noqa: F401  (release mechanics, decision 20 unsigned)

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / 'tests' / 'fixtures' / 'release'
_spec = importlib.util.spec_from_file_location('growth_release_under_test', ROOT / 'engine' / 'run' / 'release.py')
release = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(release)

NOW = '2026-11-01T12:00:00-05:00'
THREADS_POST = 'bbbbbbbbbbbbbbbbbbbbbb01'
# A LinkedIn draft slot as a week signed before 13 Nov 2026 could still carry one. LinkedIn is growth-mindmake's
# since then (Ruling, Krish, 2026-11-13), so the fixture week no longer has it; tests add it to prove release holds
# it before any Buffer call.
LINKEDIN_SLOT = {'slot_id': 'linkedin-1', 'channel': 'linkedin', 'format': 'single-image', 'play': 'P1',
                 'due_at': '2026-11-03T09:00:00-05:00', 'words': 'Synthetic LinkedIn draft for tests.',
                 'assets': [{'name': 'frame-4.png',
                             'sha256': '5a806107f736ece03fb46dba93eb3722bfa5b3a65fc7c44519b8c8fb65858c43',
                             'url': 'https://example.org/synthetic/frame-4.png', 'bytes': 34}],
                 'link_placement': None, 'cta': False,
                 'forward_line': 'A synthetic reader forwards this to a synthetic colleague.', 'experiment_arm': None,
                 'publish_mode': 'krish_click', 'buffer_draft_id': 'aaaaaaaaaaaaaaaaaaaaaa02', 'meta': None,
                 'buffer_channel_id': None}


def load(name):
    return json.loads((FIX / (name + '.json')).read_text(encoding='utf-8'))


def resign(slot, decision=None, spec=None):
    slot['payload_sha256'] = release.slot_digest(slot)
    if decision is not None:
        decision['slots'][slot['slot_id']] = slot['payload_sha256']
        if spec is not None:
            sign(spec, decision)
    return slot


def sign(spec, decision):
    spec['signature']['decision_digest'] = release.decision_digest(decision)
    return spec


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.spec = load('spec')
        self.decision = load('decision')
        self.channels = load('channels')
        self.targets = load('targets')
        self.slots = {s['slot_id']: s for s in self.spec['slots']}
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        for n in range(1, 6):
            (self.dir / ('frame-' + str(n) + '.png')).write_bytes(('synthetic release fixture frame ' + str(n) + '\n').encode())
        # `run release` is only each route's capability check (F105): on a route verified and
        # fresh, L0 serves the go-live. The fixture's routes stand as not yet passed, so each
        # slot is its route's one check; the routing tests read the real records instead.
        unverified = ['capability_not_verified_for_selected_channel_and_format']
        patch.object(release, 'route', lambda *a, **k: {'holds': list(unverified)}).start()
        self.addCleanup(patch.stopall)

    def tearDown(self):
        self.tmp.cleanup()

    def photo_route_verified(self):
        """The real route records, with TikTok's photo carousel as it stood when verified on 26 Oct 2026. It is held
        since 9 Dec 2026 after Buffer's spam flags (social/tools/buffer.json), and these tests need a verified route."""
        patch.stopall()
        root = self.dir / 'records'
        for name in ('social', 'docs'):
            shutil.copytree(ROOT / name, root / name)
        path = root / 'social' / 'tools' / 'buffer.json'
        record = json.loads(path.read_text(encoding='utf-8'))
        for cap in record['capabilities']:
            if (cap['channel'], cap['format']) == ('tiktok', 'carousel'):
                for key in ('held_since', 'failure', 'recheck_when', 'alternative'):
                    cap.pop(key)
                cap.update(status='verified', verified_at='2026-10-26', verified_operations=['draft', 'publish'])
        path.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
        real = release.route
        patch.object(release, 'route', lambda *a, **k: real(*a, root=root, **k)).start()

    def paths(self, spec=None):
        spec = spec or self.spec
        return {s['slot_id']: [self.dir / a['name'] for a in s['assets']] for s in spec['slots']}

    def plan(self, spec=None, decision=None, ledger=None, targets=None, channels=None):
        spec = spec or self.spec
        return release.release_plan(spec, decision or self.decision, ledger, self.paths(spec),
                                    self.channels if channels is None else channels, NOW,
                                    self.targets if targets is None else targets)

    def channel(self, service):
        """This engine's pinned channel; the fixture also holds other ventures' channels."""
        return [c for c in self.channels if c['service'] == service
                and c['id'] in release.BUFFER_CHANNEL_ID.values()][0]

    def ledger(self):
        """A ledger as it stands after plan and a queued check of threads-1."""
        ledger = self.plan()['ledger']
        ledger['released']['threads-1']['post_id'] = THREADS_POST
        return ledger

    def signed_for(self, targets, sid):
        """A spec and decision with sid's meta signed from targets[sid], as `run drafts` fills it."""
        spec, decision = copy.deepcopy(self.spec), copy.deepcopy(self.decision)
        slot = [s for s in spec['slots'] if s['slot_id'] == sid][0]
        slot['meta'] = release.signed_meta(targets[sid], [a['sha256'] for a in slot['assets']])
        resign(slot, decision, spec)
        return spec, decision

    def by_slot(self, result):
        return {c['slot_id']: c for c in result['calls']}

    def holds(self, result):
        return {h['slot_id']: h['hold'] for h in result['holds']}

    def with_linkedin(self):
        """The fixture week with a signed LinkedIn draft slot added, as a pre-handover week would carry."""
        spec, decision = copy.deepcopy(self.spec), copy.deepcopy(self.decision)
        slot = resign(copy.deepcopy(LINKEDIN_SLOT), decision, spec)
        spec['slots'].append(slot)
        sign(spec, decision)
        return spec, decision, slot

    def test_fixture_plan_releases_every_signed_slot_once(self):
        result = self.plan()
        self.assertEqual(result['holds'], [])
        self.assertEqual(set(self.by_slot(result)), set(self.slots))
        for call in result['calls']:
            self.assertEqual(call['server'], 'Buffer')
            self.assertEqual(release.argument_errors(call, self.slots[call['slot_id']]), [])
        notes = self.by_slot(result)['notes-1']
        self.assertEqual(notes['tool'], 'create_post')
        self.assertEqual((notes['service'], notes['channel_id']), ('substack', '6ae09edc2f1f5ed648e9e48c'))
        self.assertEqual(notes['arguments'], {
            'channelId': '6ae09edc2f1f5ed648e9e48c', 'text': self.slots['notes-1']['words'], 'assets': [],
            'mode': 'customScheduled', 'schedulingType': 'automatic', 'saveToDraft': False,
            'dueAt': '2026-11-02T08:30:00-05:00'})
        self.assertEqual(result['ledger']['released']['x-1']['channel_id'], '6adccbf5778b240e2fafc457')

    def test_draft_save_sets_saveToDraft_without_dueAt(self):
        slot = resign(copy.deepcopy(self.slots['threads-1']))
        slot['due_at'] = None
        resign(slot)
        args = release.call_arguments(slot, self.channel('threads'), NOW)['arguments']
        self.assertIs(args['saveToDraft'], True)
        self.assertNotIn('dueAt', args)
        self.assertNotIn('mode', args)
        self.assertEqual(args['schedulingType'], 'automatic')
        bad = {'tool': 'create_post', 'arguments': dict(args, dueAt='2026-11-02T12:00:00-05:00')}
        self.assertIn('a draft save carries no dueAt and no mode', release.argument_errors(bad, slot))
        queue = {'tool': 'create_post', 'arguments': {k: v for k, v in args.items() if k != 'saveToDraft'}}
        self.assertTrue(any('never rely on the default queue' in e for e in release.argument_errors(queue, slot)))

    def test_edit_sends_complete_payload(self):
        call = self.by_slot(self.plan())['ig-story-1']
        self.assertEqual(call['tool'], 'edit_post')
        args = call['arguments']
        self.assertEqual(args['postId'], 'aaaaaaaaaaaaaaaaaaaaaa01')
        self.assertEqual(args['text'], self.slots['ig-story-1']['words'])
        self.assertEqual(args['assets'], [{'image': {'url': 'https://example.org/synthetic/frame-1.png',
                                                     'metadata': {'altText': 'Synthetic alt text for frame one.'}}}])
        self.assertEqual(args['metadata'], {'instagram': {'type': 'story', 'shouldShareToFeed': False,
                                                          'isAiGenerated': True}})
        self.assertEqual((args['mode'], args['schedulingType'], args['saveToDraft'], args['dueAt']),
                         ('customScheduled', 'automatic', False, '2026-11-02T18:00:00-05:00'))
        scheduling_only = {'tool': 'edit_post', 'arguments': {
            'postId': args['postId'], 'mode': 'customScheduled', 'saveToDraft': False, 'dueAt': args['dueAt']}}
        self.assertIn('an edit must send the complete payload, never a scheduling-only edit',
                      release.argument_errors(scheduling_only, self.slots['ig-story-1']))

    def test_edit_carries_alt_text_and_ai_flag_forward(self):
        targets = copy.deepcopy(self.targets)
        targets['x-1']['metadata']['isAiGenerated'] = True
        targets['x-1']['assets'][0]['image']['altText'] = 'Synthetic alt text for frame five.'
        # Added after signing, they hold (F104); signed, the edit carries them forward.
        self.assertEqual(self.holds(self.plan(targets=targets))['x-1'], 'draft_differs_from_signed')
        spec, decision = self.signed_for(targets, 'x-1')
        args = self.by_slot(self.plan(spec, decision, targets=targets))['x-1']['arguments']
        self.assertEqual(args['assets'][0]['image']['metadata'], {'altText': 'Synthetic alt text for frame five.'})
        self.assertEqual(args['metadata'], {'twitter': {'isAiGenerated': True}})
        moved = copy.deepcopy(self.targets)
        moved['ig-story-1']['assets'][0]['source'] = 'https://buffer.example.org/synthetic/elsewhere.png'
        result = self.plan(targets=moved)
        self.assertNotIn('ig-story-1', self.by_slot(result))
        self.assertEqual(self.holds(result)['ig-story-1'], 'draft_differs_from_signed')  # the signed meta binds first
        with self.assertRaisesRegex(ValueError, 'edit_would_drop_alt_text_or_ai_label'):
            release.call_arguments(self.slots['ig-story-1'], self.channel('instagram'), NOW, moved['ig-story-1'])

    def test_a_signed_account_or_meta_that_differs_holds(self):
        # B1 and B2 on the session path: the signed Buffer channel and the signed meta bind too.
        self.assertIn('x-1', self.by_slot(self.plan()))
        notes = self.spec['slots'][0]
        notes['buffer_channel_id'] = 'cccccccccccccccccccccc99'
        resign(notes, self.decision, self.spec)
        x = [s for s in self.spec['slots'] if s['slot_id'] == 'x-1'][0]
        x['meta'] = {'metadata': {'twitter': {'isAiGenerated': True}}}
        resign(x, self.decision, self.spec)
        holds = self.holds(self.plan())
        self.assertIn('wrong_account', holds[notes['slot_id']])
        self.assertEqual(holds['x-1'], 'draft_differs_from_signed')

    def test_a_name_in_carried_alt_text_holds_the_edit(self):
        # Krish, 2026-10-28: "Remember, no content refers to Krish, ever." Alt text a stored draft
        # carries forward is public words too, read as carousel_text.
        targets = copy.deepcopy(self.targets)
        targets['x-1']['assets'][0]['image']['altText'] = 'Krish Raja holding the chart of chip spending.'
        spec, decision = self.signed_for(targets, 'x-1')  # even signed, a name in it holds
        result = self.plan(spec, decision, targets=targets)
        self.assertNotIn('x-1', self.by_slot(result))
        self.assertIn('alt text copy lint no_name', self.holds(result)['x-1'])
        self.assertIn('x-1', self.by_slot(self.plan()))
        call = copy.deepcopy(self.by_slot(self.plan())['x-1'])
        call['arguments']['assets'][0]['image']['metadata'] = {'altText': 'A chart by @TheRealKrisho.'}
        call['arguments']['metadata'] = {'tiktok': {'title': "Krish's test of the chip money"}}
        errors = release.argument_errors(call, self.slots['x-1'])
        self.assertTrue(any(e.startswith('alt text copy lint no_name') for e in errors), errors)
        self.assertTrue(any(e.startswith('tiktok title copy lint no_name') for e in errors), errors)

    def test_an_engine_edit_with_no_signed_meta_holds(self):
        # F104: with meta null nothing he signed binds the alt text or the AI label the edit
        # carries forward from the draft, so an engine-scheduled edit holds.
        spec, decision = copy.deepcopy(self.spec), copy.deepcopy(self.decision)
        slot = [s for s in spec['slots'] if s['slot_id'] == 'x-1'][0]
        slot['meta'] = None
        resign(slot, decision, spec)
        unverified = {'holds': ['capability_not_verified_for_selected_channel_and_format']}
        with patch.object(release, 'route', lambda *a, **k: unverified):
            result = self.plan(spec, decision)
        self.assertEqual(self.holds(result)['x-1'], 'draft_meta_not_signed')
        target = copy.deepcopy(self.targets['x-1'])
        target['assets'][0]['image']['altText'] = 'Synthetic words nobody signed, edited in Buffer after signing.'
        target['metadata']['isAiGenerated'] = True
        with self.assertRaisesRegex(ValueError, 'draft_meta_not_signed'):
            release.call_arguments(slot, self.channel('twitter'), NOW, target, {'single-image': True})

    def test_the_format_shape_table_covers_every_format_record(self):
        # F101: one table maps each format to the draft shape it is; the counts are the
        # format records' own min_assets and max_assets.
        records = {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in (ROOT / 'social' / 'formats').glob('*.json')}
        self.assertEqual(set(release.FORMAT_SHAPE), set(records))
        for fid, record in records.items():
            shape = release.format_shape(fid)
            self.assertEqual((shape['min'], shape['max']), (record['min_assets'], record['max_assets']), fid)
            self.assertTrue(shape['kinds'] <= {'image', 'video', 'document'}, fid)
        image = {'type': 'image', 'source': 'https://example.org/a.png'}
        video = {'type': 'video', 'source': 'https://example.org/v.mp4'}
        reel = {'channelService': 'instagram', 'assets': [video],
                'metadata': {'__typename': 'InstagramPostMetadata', 'type': 'reel'}}
        self.assertEqual(release.format_shape_errors('short-video', reel), [])
        self.assertTrue(release.format_shape_errors('carousel', reel))
        self.assertTrue(release.format_shape_errors('single-image', {'channelService': 'twitter', 'assets': [video]}))
        self.assertTrue(release.format_shape_errors('text', {'channelService': 'threads', 'assets': [image]}))
        self.assertTrue(release.format_shape_errors('carousel', {'channelService': 'tiktok', 'assets': [image]}))
        self.assertTrue(release.format_shape_errors('no-such-format', {'channelService': 'x', 'assets': []}))

    def test_run_release_is_only_each_routes_capability_check(self):
        # F105: on a route L0 serves (verified and fresh), an approved go-live goes out through
        # `run autorelease`; `run release` never schedules there, so one yes never acts twice.
        with patch.object(release, 'route', lambda *a, **k: {'holds': []}):
            result = self.plan()
        holds, calls = self.holds(result), self.by_slot(result)
        for sid, slot in self.slots.items():
            if release.is_draft(slot):
                self.assertIn(sid, calls)  # a draft save for his own click still goes
            else:
                self.assertTrue(holds[sid].startswith('route_served_by_l0'), (sid, holds.get(sid)))
                self.assertNotIn(sid, calls)

    def test_tiktok_photo_never_sets_ai_flag(self):
        slot = self.slots['tiktok-photo-1']
        args = self.by_slot(self.plan())['tiktok-photo-1']['arguments']
        self.assertNotIn('isAiGenerated', json.dumps(args))
        self.assertEqual(len(args['assets']), 2)
        flagged = {'tool': 'create_post', 'arguments': dict(args, metadata={'tiktok': {'isAiGenerated': True}})}
        self.assertIn('TikTok photo posts never set the AI-generated flag', release.argument_errors(flagged, slot))
        drafted = copy.deepcopy(slot)
        drafted['buffer_draft_id'] = 'aaaaaaaaaaaaaaaaaaaaaa04'
        drafted['meta'] = {'metadata': {'tiktok': {'isAiGenerated': True}}}  # even signed, it cannot be carried
        target = {'id': drafted['buffer_draft_id'], 'channelId': '6adccbdd778b240e2fafc32e',
                  'channelService': 'tiktok', 'status': 'draft', 'via': 'api', 'assets': [],
                  'metadata': {'isAiGenerated': True}}
        with self.assertRaisesRegex(ValueError, 'edit_would_drop_alt_text_or_ai_label'):
            release.call_arguments(drafted, self.channel('tiktok'), NOW, target)

    def test_preview_clear_uses_mutation_not_null(self):
        # F03 was learned on LinkedIn; the guard is the service's linkAttachment wherever it is stored. LinkedIn
        # left this engine on 13 Nov 2026, so it is proved on X's signed draft carrying a stale preview.
        slot = self.slots['x-1']
        hold = release.preview_clear_hold(slot)
        self.assertEqual(hold['hold'], 'preview_clear_needs_introspected_mutation')
        self.assertEqual(hold['route']['tool'], 'execute_mutation')
        self.assertEqual(hold['route']['input_type'], 'EditPostInput!')
        self.assertIn('editPost', hold['route']['mutation'])
        self.assertNotIn('arguments', hold)
        args = self.by_slot(self.plan())['x-1']['arguments']
        self.assertNotIn('linkAttachment', json.dumps(args))
        nulled = {'tool': 'edit_post', 'arguments': dict(args, metadata={'twitter': {'linkAttachment': None}})}
        self.assertTrue(any('linkAttachment null' in e for e in release.argument_errors(nulled, slot)))
        targets = copy.deepcopy(self.targets)
        stale = {'url': 'https://example.org/synthetic/old', 'title': 'Old', 'text': '', 'thumbnails': []}
        targets['x-1']['metadata']['linkAttachment'] = stale
        spec, decision = self.signed_for(targets, 'x-1')
        result = self.plan(spec, decision, targets=targets)
        self.assertNotIn('x-1', self.by_slot(result))
        self.assertIn(hold, result['holds'])
        # The readback half of the guard, on a channel this engine still owns: a stored post that still carries a
        # link preview fails its check, and passes once the preview is cleared.
        ledger = self.plan()['ledger']
        queued = dict(copy.deepcopy(targets['x-1']), status='scheduled', schedulingType='automatic',
                      dueAt=slot['due_at'])
        with self.assertRaisesRegex(ValueError, 'still carries a link preview'):
            release.check_readback(slot, queued, 'queued', ledger)
        queued['metadata'] = dict(queued['metadata'], linkAttachment=None)
        self.assertEqual(release.check_readback(slot, queued, 'queued', ledger)['status'], 'scheduled')

    def test_scheduled_is_not_sent(self):
        slot = self.slots['threads-1']
        ledger = self.ledger()
        scheduled = load('readback-queued')['threads-1']
        evidence = release.check_readback(slot, scheduled, 'queued', ledger)
        self.assertEqual(evidence['status'], 'scheduled')
        self.assertIs(evidence['published'], False)
        self.assertIsNone(evidence['native_url'])
        scheduled['externalLink'] = 'https://www.threads.com/@makeyourmind.up/post/SYNTHETIC1'
        with self.assertRaisesRegex(ValueError, 'scheduled is never sent'):
            release.check_readback(slot, scheduled, 'live', ledger)
        live = release.check_readback(slot, load('readback-live')['threads-1'], 'live', ledger)
        self.assertIs(live['published'], True)
        unbound = self.plan()['ledger']
        with self.assertRaisesRegex(ValueError, 'check queued first'):
            release.check_readback(slot, load('readback-live')['threads-1'], 'live', unbound)

    def test_live_needs_native_url_per_destination(self):
        native = {'substack-notes': 'https://substack.com/@synthetic/note/c-1',
                  'threads': 'https://www.threads.com/@synthetic/post/S1',
                  'x': 'https://x.com/synthetic/status/1', 'instagram': 'https://www.instagram.com/p/S1/',
                  'facebook': 'https://www.facebook.com/synthetic/posts/1',
                  'tiktok': 'https://www.tiktok.com/@synthetic/photo/1',
                  'youtube': 'https://www.youtube.com/shorts/S1', 'linkedin': 'https://www.linkedin.com/feed/update/1'}
        self.assertEqual(set(native), set(release.CHANNELS))
        for channel, url in native.items():
            self.assertTrue(release.native_host(channel, url), channel)
            self.assertFalse(release.native_host(channel, url.replace('https://', 'http://')), channel)
            others = [u for c, u in native.items() if c != channel]
            self.assertFalse(any(release.native_host(channel, u) for u in others), channel)
        self.assertFalse(release.native_host('tiktok', 'https://vm.tiktok.com/S1'))
        self.assertFalse(release.native_host('instagram', 'https://instagram.com.example.org/p/S1/'))
        self.assertFalse(release.native_host('substack-notes', 'https://anyone.substack.com/p/S1'))
        account = 'https://x.com/synthetic'
        self.assertTrue(release.native_host('x', 'https://x.com/Synthetic/status/1', account))
        self.assertFalse(release.native_host('x', 'https://x.com/someoneelse/status/1', account))
        self.assertFalse(release.native_host('tiktok', native['tiktok'], 'https://www.tiktok.com/@other'))
        accounts = release.load_accounts()
        self.assertEqual(set(accounts), set(release.HANDLE_IN_PATH))
        slot = self.slots['threads-1']
        post = load('readback-live')['threads-1']
        for bad in (None, 'https://x.com/synthetic/status/1', 'http://www.threads.com/@synthetic/post/S1'):
            post['externalLink'] = bad
            with self.assertRaisesRegex(ValueError, 'native URL'):
                release.check_readback(slot, post, 'live', self.ledger())

    def test_link_sticker_never_claimed_automatic(self):
        for placement in ('link_sticker', 'Link Sticker', 'story-link-sticker'):
            slot = copy.deepcopy(self.slots['ig-story-1'])
            slot['link_placement'] = placement
            resign(slot)
            with self.assertRaisesRegex(ValueError, 'link sticker is never set or claimed automatic'):
                release.check_slot(slot)
        call = self.by_slot(self.plan())['ig-story-1']
        self.assertNotIn('link', call['arguments']['metadata']['instagram'])
        self.assertNotIn('stickerFields', call['arguments']['metadata']['instagram'])
        stickered = copy.deepcopy(call)
        stickered['arguments']['metadata']['instagram']['link'] = 'https://example.org/synthetic'
        self.assertIn('an Instagram Story link sticker is never set or claimed automatic',
                      release.argument_errors(stickered, self.slots['ig-story-1']))
        ledger = self.ledger()
        slot = self.slots['ig-story-1']
        evidence = release.check_readback(slot, load('readback-live')['ig-story-1'], 'live', ledger)
        self.assertEqual(evidence['link_sticker'], 'not_set_not_claimed')
        linked = load('readback-live')['ig-story-1']
        linked['metadata']['link'] = 'https://example.org/synthetic/x'
        with self.assertRaisesRegex(ValueError, 'link sticker is never set or claimed automatic'):
            release.check_readback(slot, linked, 'live', ledger)
        keyed = load('readback-live')['ig-story-1']
        keyed['metadata'] = {'instagram': dict(keyed['metadata'], stickerFields={'other': 'synthetic link'})}
        with self.assertRaisesRegex(ValueError, 'link sticker is never set or claimed automatic'):
            release.check_readback(slot, keyed, 'live', ledger)
        notify = load('readback-queued')['ig-story-1']
        notify['schedulingType'] = 'notification'
        with self.assertRaisesRegex(ValueError, 'never automatic'):
            release.check_readback(slot, notify, 'queued', ledger)

    def test_story_one_frame_per_post_dedupe_by_media_url(self):
        slot = copy.deepcopy(self.slots['ig-story-1'])
        slot['assets'].append(copy.deepcopy(self.slots['x-1']['assets'][0]))
        resign(slot)
        with self.assertRaisesRegex(ValueError, 'one frame per post'):
            release.check_slot(slot)
        ledger = self.ledger()
        post = load('readback-live')['ig-story-1']
        frame = post['assets'][0]
        post['assets'] = [frame, dict(frame, thumbnail='https://buffer.example.org/synthetic/thumb.png')]
        self.assertEqual(release.story_frame(post), frame['source'])
        release.check_readback(self.slots['ig-story-1'], post, 'live', ledger)
        post['assets'] = [frame, dict(frame, source='https://buffer.example.org/synthetic/other.png')]
        with self.assertRaisesRegex(ValueError, 'exactly one frame'):
            release.check_readback(self.slots['ig-story-1'], post, 'live', ledger)
        feed = load('readback-live')['ig-story-1']
        feed['metadata']['type'] = 'post'
        with self.assertRaisesRegex(ValueError, 'not stored as a Story'):
            release.check_readback(self.slots['ig-story-1'], feed, 'live', ledger)
        one = {'assets': [{'source': 'https://buffer.example.org/synthetic/a.png'}]}
        two = {'assets': [{'source': 'https://buffer.example.org/synthetic/b.png'}]}
        self.assertEqual(len(release.story_sequence([one, two])), 2)
        with self.assertRaisesRegex(ValueError, 'repeats an earlier frame'):
            release.story_sequence([one, two, copy.deepcopy(one)])

    def test_imported_posts_not_engine_publications(self):
        ledger = self.ledger()
        live = load('readback-live')
        imported = dict(live['threads-1'], id='dddddddddddddddddddddd01', via='network')
        other = dict(live['threads-1'], id='dddddddddddddddddddddd02', via='buffer')
        unlinked = dict(live['ig-story-1'], externalLink='https://example.org/not-native')
        counted = release.engine_publications([live['threads-1'], imported, other, live['ig-story-1']], ledger)
        self.assertEqual([p['id'] for p in counted], [THREADS_POST, 'aaaaaaaaaaaaaaaaaaaaaa01'])
        self.assertEqual(release.engine_publications([unlinked], ledger), [])
        with self.assertRaisesRegex(ValueError, 'imported from the network'):
            release.check_readback(self.slots['threads-1'], imported, 'live', ledger)
        with self.assertRaisesRegex(ValueError, 'not the one the engine released'):
            release.check_readback(self.slots['threads-1'], other, 'live', ledger)
        for empty in ({'run_id': self.spec['run_id'], 'released': {}}, None):
            with self.assertRaisesRegex(ValueError, 'absent from the release ledger'):
                release.check_readback(self.slots['threads-1'], live['threads-1'], 'live', empty)
        unbound = self.plan()['ledger']
        queued = load('readback-queued')['threads-1']
        with self.assertRaisesRegex(ValueError, 'came via the api'):
            release.check_readback(self.slots['threads-1'], dict(queued, via='buffer'), 'queued', unbound)

    def test_release_refuses_changed_asset_bytes(self):
        slot = self.slots['tiktok-photo-1']
        paths = self.paths()['tiktok-photo-1']
        self.assertTrue(release.verify_asset_bytes(slot, paths))
        paths[1].write_bytes(b'synthetic release fixture frame 3?')
        with self.assertRaisesRegex(ValueError, 'asset bytes differ from the signed slot'):
            release.verify_asset_bytes(slot, paths)
        with self.assertRaisesRegex(ValueError, 'expected 2 asset files'):
            release.verify_asset_bytes(slot, paths[:1])
        result = self.plan()
        self.assertNotIn('tiktok-photo-1', self.by_slot(result))
        self.assertNotIn('tiktok-photo-1', result['ledger']['released'])
        self.assertIn('tiktok-photo-1', [h['slot_id'] for h in result['holds']])
        unchecked = release.release_plan(self.spec, self.decision, None, None, self.channels, NOW, self.targets)
        self.assertEqual({c['slot_id'] for c in unchecked['calls']}, {'notes-1', 'threads-1'})

    def test_release_holds_unapproved_creative(self):
        """An engine slot releases only assets listed in an input manifest that names its creative approval."""
        spec = copy.deepcopy(self.spec)
        spec['inputs'][0]['creative_approval_ref'] = None
        result = self.plan(spec)
        holds = self.holds(result)
        for sid in ('ig-story-1', 'tiktok-photo-1', 'x-1'):
            self.assertEqual(holds[sid], 'creative_not_approved')
            self.assertNotIn(sid, result['ledger']['released'])
        self.assertEqual(set(self.by_slot(result)), {'notes-1', 'threads-1'}, 'slots with no assets still plan')
        spec = copy.deepcopy(self.spec)
        files = spec['inputs'][0]['manifest']['files']
        files[:] = [f for f in files if f['name'] != 'frame-3.png']
        self.assertEqual(self.holds(self.plan(spec)), {'tiktok-photo-1': 'creative_not_approved'},
                         'every asset in a slot must be approved, not just the first')
        del spec['inputs']
        self.assertEqual(set(self.holds(self.plan(spec))), {'ig-story-1', 'tiktok-photo-1', 'x-1'})

    def test_release_once_per_slot(self):
        first = self.plan()
        self.assertEqual(len(first['calls']), len(self.slots))
        second = self.plan(ledger=first['ledger'])
        self.assertEqual(second['calls'], [])
        self.assertEqual({h['hold'] for h in second['holds']}, {'already_released_once'})
        spec = copy.deepcopy(self.spec)
        changed = spec['slots'][0]
        changed['words'] += ' Amended.'
        decision = copy.deepcopy(self.decision)
        resign(changed, decision, spec)
        third = self.plan(spec, decision, first['ledger'])
        self.assertEqual(third['calls'], [])
        self.assertIn({'slot_id': 'notes-1', 'hold': 'released_earlier_with_another_payload'}, third['holds'])

    def test_unchecked_route_releases_only_its_capability_check(self):
        # docs/PUBLISHING-AUTHORITY.md, 28 Oct 2026: "Each route's first real post is a capability
        # check he approves on that Monday; until a route has passed it, the route holds."
        self.photo_route_verified()  # the real route records, TikTok's photo carousel as verified
        spec, decision = copy.deepcopy(self.spec), copy.deepcopy(self.decision)
        for sid, due in (('notes-1', '2026-11-04T08:30:00-05:00'), ('threads-1', '2026-11-02T09:00:00-05:00'),
                         ('tiktok-photo-1', '2026-11-05T19:00:00-05:00')):
            twin = copy.deepcopy(self.slots[sid])
            twin.update(slot_id=sid[:-1] + '2', due_at=due, words=twin['words'] + ' A second post.')
            spec['slots'].append(twin)
            resign(twin, decision, spec)
        result = self.plan(spec, decision)
        calls, holds = self.by_slot(result), self.holds(result)
        # Notes and Threads are unverified routes: the earliest post by due_at goes, the rest hold.
        self.assertTrue(calls['notes-1']['capability_check'])
        self.assertTrue(result['ledger']['released']['notes-1']['capability_check'])
        self.assertNotIn('notes-2', calls)
        self.assertTrue(holds['notes-2'].startswith(
            'route_not_verified: capability_not_verified_for_selected_channel_and_format'))
        self.assertIn('its capability check is notes-1', holds['notes-2'])
        self.assertTrue(calls['threads-2']['capability_check'])
        self.assertNotIn('threads-1', calls)
        self.assertIn('its capability check is threads-2', holds['threads-1'])
        # A verified route is L0's: `run release` schedules nothing on it (F105).
        for sid in ('tiktok-photo-1', 'tiktok-photo-2'):
            self.assertNotIn(sid, calls)
            self.assertTrue(holds[sid].startswith('route_served_by_l0'), holds[sid])
            self.assertNotIn(sid, result['ledger']['released'])
        # Once the check is released, the rest still wait for the route to be recorded as passed.
        again = self.plan(spec, decision, result['ledger'])
        self.assertEqual(again['calls'], [])
        self.assertTrue(self.holds(again)['notes-2'].startswith('route_not_verified'))
        self.assertEqual(self.holds(again)['notes-1'], 'already_released_once')
        with patch.object(release, 'route', lambda *a, **k: {'holds': []}):
            passed = self.plan(spec, decision, result['ledger'])
        # Once a route is recorded as passed, its posts are L0's to schedule, never this path's.
        self.assertEqual(self.by_slot(passed), {})
        for sid in ('notes-2', 'threads-1'):
            self.assertTrue(self.holds(passed)[sid].startswith('route_served_by_l0'))
        # A stale observation is a recheck: only the route's earliest post goes.
        stale = release.release_plan(spec, decision, None, self.paths(spec), self.channels,
                                     '2026-11-03T12:00:00-05:00', self.targets)
        self.assertTrue(self.by_slot(stale)['tiktok-photo-1']['capability_check'])
        self.assertIn('capability_observation_requires_recheck', self.holds(stale)['tiktok-photo-2'])
        # A format the channel does not carry is never a check: it always holds.
        odd = copy.deepcopy(self.spec)
        odd_decision = copy.deepcopy(self.decision)
        notes = [s for s in odd['slots'] if s['slot_id'] == 'notes-1'][0]
        notes['format'] = 'carousel'
        resign(notes, odd_decision, odd)
        self.assertTrue(self.holds(self.plan(odd, odd_decision))['notes-1'].startswith('route_unknown: '))

    def test_a_route_held_after_provider_rejection_releases_no_capability_check(self):
        # Review of 5 Nov 2026, section 7: three Buffer TikTok video attempts failed, so the route is
        # held with its recheck condition; `run release` never spends another attempt as its check.
        patch.stopall()  # the real route records
        spec, decision = copy.deepcopy(self.spec), copy.deepcopy(self.decision)
        slot = [s for s in spec['slots'] if s['slot_id'] == 'tiktok-photo-1'][0]
        slot['format'] = 'short-video'
        resign(slot, decision, spec)
        result = self.plan(spec, decision)
        self.assertNotIn('tiktok-photo-1', self.by_slot(result))
        self.assertNotIn('tiktok-photo-1', result['ledger']['released'])
        hold = self.holds(result)['tiktok-photo-1']
        self.assertTrue(hold.startswith('route_held_after_provider_rejection: '), hold)
        self.assertIn('provider rejection is explained', hold)

    def test_capability_check_holds_its_route_across_runs(self):
        # "until a route has passed it, the route holds": a check another run released, and not yet
        # recorded as passed, holds this run's route too, instead of becoming a second check.
        self.photo_route_verified()  # the real route records, TikTok's photo carousel as verified
        other = [{'run_id': 'synthetic:2026-W44:week', 'slot_id': 'notes-9', 'channel': 'substack-notes',
                  'format': 'note', 'planned_at': '2026-10-30T09:00:00-05:00'}]
        result = release.release_plan(self.spec, self.decision, None, self.paths(), self.channels, NOW,
                                      self.targets, other)
        self.assertNotIn('notes-1', self.by_slot(result))
        self.assertEqual(self.holds(result)['notes-1'],
                         "route_capability_check_pending: synthetic:2026-W44:week released notes-9 as this route's"
                         ' capability check; nothing else on the route releases until social/tools/buffer.json'
                         ' records the route as passed')
        self.assertNotIn('notes-1', result['ledger']['released'])
        self.assertTrue(self.by_slot(result)['threads-1']['capability_check'], 'another route keeps its own check')
        # A check whose format was never recorded is unknown, so it holds the channel's routes too.
        unknown = [dict(other[0], format=None)]
        self.assertIn('notes-1', self.holds(release.release_plan(self.spec, self.decision, None, self.paths(),
                                                                 self.channels, NOW, self.targets, unknown)))
        # Once the route is recorded as passed, nothing is pending: it is L0's route (F105).
        with patch.object(release, 'route', lambda *a, **k: {'holds': []}):
            passed = release.release_plan(self.spec, self.decision, None, self.paths(), self.channels, NOW,
                                          self.targets, other)
        self.assertTrue(self.holds(passed)['notes-1'].startswith('route_served_by_l0'))
        # A stale verified route: a check planned before its record's date is settled, a later one waits.
        stale_now = '2026-11-03T12:00:00-05:00'
        tiktok = {'run_id': 'synthetic:2026-W44:week', 'slot_id': 'tiktok-9', 'channel': 'tiktok',
                  'format': 'carousel', 'planned_at': '2026-10-20T09:00:00-05:00'}
        settled = release.release_plan(self.spec, self.decision, None, self.paths(), self.channels, stale_now,
                                       self.targets, [tiktok])
        self.assertTrue(self.by_slot(settled)['tiktok-photo-1']['capability_check'])
        waiting = release.release_plan(self.spec, self.decision, None, self.paths(), self.channels, stale_now,
                                       self.targets, [dict(tiktok, planned_at='2026-11-02T19:00:00-05:00')])
        self.assertTrue(self.holds(waiting)['tiktok-photo-1'].startswith('route_capability_check_pending'))
        # The command line reads the other runs' ledgers, and refuses one it cannot read.
        root = self.dir / 'repo'
        ledger = root / '.scratch' / 'runs' / 'synthetic_2026-W44_week' / 'ledger.json'
        ledger.parent.mkdir(parents=True)
        ledger.write_text(json.dumps({'run_id': 'synthetic:2026-W44:week', 'released': {
            'notes-9': {'channel': 'substack-notes', 'format': 'note', 'capability_check': True,
                        'planned_at': '2026-10-30T09:00:00-05:00', 'payload_sha256': 'a' * 64}}}), encoding='utf-8')
        argv = ['release', 'plan', str(FIX / 'spec.json'), '--decision', str(FIX / 'decision.json'),
                '--assets', str(self.dir), '--channels', str(FIX / 'channels.json'),
                '--targets', str(FIX / 'targets.json'), '--now', NOW]
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(release.main(argv, root), 0)
        self.assertNotIn('notes-1', {c['slot_id'] for c in json.loads(out.getvalue())})
        self.assertIn('route_capability_check_pending', err.getvalue())
        # Each run reads only the others' checks: W45's plan above released threads-1 as its check.
        self.assertEqual([(c['run_id'], c['slot_id']) for c in release.other_capability_checks(root, self.spec['run_id'])],
                         [('synthetic:2026-W44:week', 'notes-9')])
        self.assertEqual([(c['run_id'], c['slot_id'])
                          for c in release.other_capability_checks(root, 'synthetic:2026-W44:week')],
                         [(self.spec['run_id'], 'threads-1')])
        # A ledger of this same run, wherever its folder sits, is never another run's check.
        moved = root / '.scratch' / 'runs' / 'copied-by-hand' / 'ledger.json'
        moved.parent.mkdir()
        own = root / '.scratch' / 'runs' / release.safe_name(self.spec['run_id']) / 'ledger.json'
        moved.write_text(own.read_text(encoding='utf-8'), encoding='utf-8')
        self.assertEqual([(c['run_id'], c['slot_id']) for c in release.other_capability_checks(root, self.spec['run_id'])],
                         [('synthetic:2026-W44:week', 'notes-9')])
        moved.unlink()
        ledger.write_text('not json', encoding='utf-8')
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(release.main(argv, root), 1)
        self.assertIn("another run's release ledger cannot be read", out.getvalue())

    def test_a_slot_signed_later_never_becomes_a_second_check(self):
        result = self.plan()
        self.assertTrue(result['ledger']['released']['notes-1']['capability_check'])
        self.assertEqual(result['ledger']['released']['notes-1']['format'], 'note')
        spec, decision = copy.deepcopy(self.spec), copy.deepcopy(self.decision)
        earlier = copy.deepcopy(self.slots['notes-1'])
        earlier.update(slot_id='notes-0', due_at='2026-11-01T18:00:00-05:00', words=earlier['words'] + ' Earlier.')
        spec['slots'].append(earlier)
        resign(earlier, decision, spec)
        again = self.plan(spec, decision, result['ledger'])
        self.assertNotIn('notes-0', self.by_slot(again))
        self.assertTrue(self.holds(again)['notes-0'].startswith('route_not_verified'))
        self.assertIn('its capability check is notes-1', self.holds(again)['notes-0'])

    def test_share_ask_holds_a_signed_snackable_slot(self):
        # Krish, 28 Oct 2026: "I am not talking about just saying "share this with your friends" in the
        # comments". Run lint refuses it first; release checks the signed words again, as for the copy lint.
        words = 'One number decides the pilot. Tag a friend who needs it.'
        spec, decision = copy.deepcopy(self.spec), copy.deepcopy(self.decision)
        for sid in ('notes-1', 'threads-1'):
            slot = [s for s in spec['slots'] if s['slot_id'] == sid][0]
            slot['words'] = words
            resign(slot, decision, spec)
        result = self.plan(spec, decision)
        self.assertNotIn('notes-1', self.by_slot(result))
        self.assertEqual(self.holds(result)['notes-1'],
                         'share_cta_refused: share call to action tag-a-friend: "Tag a"; share call to action'
                         ' know-someone-who: "Tag a friend who"')
        self.assertNotIn('notes-1', result['ledger']['released'])
        # A text post is outside the scope Krish set (share_cta_scope), so it still releases.
        self.assertIn('threads-1', self.by_slot(result))
        call = self.by_slot(self.plan())['notes-1']
        call['arguments']['text'] = words
        self.assertTrue(any(e.startswith('share call to action tag-a-friend')
                            for e in release.argument_errors(call, self.slots['notes-1'])))
        # A fact that uses the same verb mid-clause is never held.
        slot = [s for s in spec['slots'] if s['slot_id'] == 'notes-1'][0]
        slot['words'] = 'Banks tag them as high risk. One number decides the pilot.'
        resign(slot, decision, spec)
        self.assertIn('notes-1', self.by_slot(self.plan(spec, decision)))
        # Format records that cannot be read hold everything.
        with patch.object(release, 'snackable_formats', lambda: None):
            unread = self.plan()
        self.assertEqual(unread['calls'], [])
        for sid in self.slots:
            self.assertIn('share asks could not be checked, so nothing releases', self.holds(unread)[sid])

    def test_release_refuses_unsigned_or_mismatched_slot(self):
        spec = copy.deepcopy(self.spec)
        decision = copy.deepcopy(self.decision)
        del decision['slots']['notes-1']
        sign(spec, decision)
        spec['slots'][1]['words'] += ' Edited after signing.'
        resign(spec['slots'][1])
        x1 = next(s for s in spec['slots'] if s['slot_id'] == 'x-1')
        x1['link_placement'] = 'first_reply'
        resign(x1, decision, spec)
        result = self.plan(spec, decision)
        calls = self.by_slot(result)
        for sid in ('notes-1', 'threads-1', 'x-1'):
            self.assertNotIn(sid, calls)
        holds = self.holds(result)
        self.assertEqual(holds['notes-1'], 'unsigned_or_changed_since_signing')
        self.assertEqual(holds['threads-1'], 'payload_does_not_match_signed_digest')
        self.assertEqual(holds['x-1'], 'link_placement not expressible as one Buffer call: first_reply')
        tampered = copy.deepcopy(self.spec)
        tampered['slots'][0]['words'] += ' Hand edit.'
        with self.assertRaisesRegex(ValueError, 'not this slot\'s computed digest'):
            self.plan(tampered)
        for change in ({'decision': 'declined'}, {'run_id': 'synthetic:other'}, {'proposal_id': 'synthetic-other'}):
            with self.assertRaises(ValueError):
                self.plan(decision=dict(self.decision, **change))
        widened = copy.deepcopy(self.decision)
        widened['slots']['extra-1'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'signed decision_digest'):
            self.plan(decision=widened)
        for field in ('go_live_proposal_id', 'decision_digest'):
            unsigned = copy.deepcopy(self.spec)
            unsigned['signature'][field] = None
            with self.assertRaisesRegex(ValueError, 'not signed'):
                self.plan(unsigned)

    def test_a_signed_linkedin_slot_is_held_by_its_owner_and_never_saved(self):
        # Ruling (Krish, 2026-11-13): growth-mindmake owns his personal LinkedIn. A LinkedIn slot a week signed
        # before then still carries is held before anything else is checked, and no call is made for it.
        spec, decision, slot = self.with_linkedin()
        result = self.plan(spec, decision)
        self.assertNotIn('linkedin-1', self.by_slot(result))
        self.assertEqual(self.holds(result)['linkedin-1'],
                         release.owners.HOLD + ': ' + release.owners.refusal('linkedin'))
        self.assertEqual(set(self.by_slot(result)), set(self.slots), "this engine's own slots still release")
        self.assertNotIn('linkedin-1', result['ledger']['released'])
        changed = copy.deepcopy(spec)
        moved = next(s for s in changed['slots'] if s['slot_id'] == 'linkedin-1')
        moved['due_at'] = None
        resign(moved, decision, changed)
        self.assertTrue(self.holds(self.plan(changed, decision))['linkedin-1'].startswith(release.owners.HOLD))
        moved['publish_mode'] = 'engine'
        resign(moved, decision, changed)
        with self.assertRaisesRegex(ValueError, 'never released by the engine'):
            self.plan(changed, decision)  # a LinkedIn slot in engine mode refuses the whole week, as before
        # The second wall stays: a LinkedIn slot is never released by the engine, and a call on LinkedIn's
        # service is never anything but an unscheduled draft.
        engine_slot = resign(dict(slot, publish_mode='engine'))
        with self.assertRaisesRegex(ValueError, 'never released by the engine'):
            release.check_slot(engine_slot)
        call = self.by_slot(self.plan())['x-1']
        on_linkedin = dict(call, service='linkedin')
        errors = release.argument_errors(on_linkedin, self.slots['x-1'])
        self.assertIn('LinkedIn is only ever an unscheduled draft; Krish makes the final click', errors)
        self.assertIn('the call is for another service than the slot', errors)
        linkedin_id = next(c for c, ch in release.HANDED_OFF_CHANNELS.items() if ch == 'linkedin')
        self.assertTrue(any("growth-mindmake's" in e for e in release.argument_errors(
            dict(call, channel_id=linkedin_id, arguments=dict(call['arguments'], channelId=linkedin_id)),
            self.slots['x-1'])))

    def test_edit_target_must_be_same_service_draft(self):
        story_draft = self.slots['ig-story-1']['buffer_draft_id']
        spec = copy.deepcopy(self.spec)
        next(s for s in spec['slots'] if s['slot_id'] == 'x-1')['buffer_draft_id'] = story_draft
        targets = copy.deepcopy(self.targets)
        targets['x-1'] = copy.deepcopy(self.targets['ig-story-1'])
        result = self.plan(spec, targets=targets)
        self.assertNotIn('x-1', self.by_slot(result))
        self.assertIn('edit target is on another service', self.holds(result)['x-1'])
        for change, reason in (({'status': 'scheduled'}, 'not a draft'), ({'via': 'network'}, 'imported'),
                               ({'id': 'aaaaaaaaaaaaaaaaaaaaaa09'}, 'not the signed draft'),
                               ({'channelId': 'cccccccccccccccccccccc09'}, 'another Buffer channel')):
            targets = copy.deepcopy(self.targets)
            targets['x-1'].update(change)
            result = self.plan(targets=targets)
            self.assertNotIn('x-1', self.by_slot(result))
            self.assertIn(reason, self.holds(result)['x-1'])
        missing = self.plan(targets={})
        self.assertEqual({c['slot_id'] for c in missing['calls']}, {'notes-1', 'threads-1', 'tiktok-photo-1'})
        self.assertIn('was not read back', self.holds(missing)['x-1'])

    def test_channel_id_bound_to_service(self):
        slot = self.slots['notes-1']
        with self.assertRaisesRegex(ValueError, 'live substack entry'):
            release.call_arguments(slot, self.channel('twitter'), NOW)
        with self.assertRaisesRegex(ValueError, 'live substack entry'):
            release.call_arguments(slot, '6adccba0778b240e2fafc06d', NOW)
        no_x = [c for c in self.channels if c['service'] != 'twitter']
        result = self.plan(channels=no_x)
        self.assertNotIn('x-1', self.by_slot(result))
        self.assertIn('never guess', self.holds(result)['x-1'])
        twice = self.channels + [dict(self.channel('threads'), id='cccccccccccccccccccccc07')]
        self.assertIn('more than one', self.holds(self.plan(channels=twice))['threads-1'])
        self.assertIn('never guess', self.holds(self.plan(channels={'threads': '6af6cf0f62b70b94b017c3b0'}))['threads-1'])

    def test_readback_requires_channel_service(self):
        slot = self.slots['threads-1']
        ledger = self.ledger()
        post = load('readback-queued')['threads-1']
        del post['channelService']
        with self.assertRaisesRegex(ValueError, 'no channelService'):
            release.check_readback(slot, post, 'queued', ledger)
        moved = dict(load('readback-queued')['threads-1'], channelId='ffffffffffffffffffffff01')
        with self.assertRaisesRegex(ValueError, 'another Buffer channel'):
            release.check_readback(slot, moved, 'queued', ledger)

    def test_krish_click_channels_match_profiles(self):
        for path in sorted((ROOT / 'social' / 'channels').glob('*.json')):
            profile = json.loads(path.read_text(encoding='utf-8'))
            channels = [c for c, p in release.CHANNEL_PROFILE.items() if p == profile['id']]
            if profile['formats'] == ['article']:
                # Substack articles keep their editorial rhythm; release never posts them.
                self.assertEqual(channels, [], profile['id'])
                continue
            self.assertTrue(channels, profile['id'])
            if profile['publication_mode'] == 'human_publish_only':
                for channel in channels:
                    self.assertIn(channel, release.KRISH_CLICK_ONLY)
        self.assertEqual(set(release.CHANNEL_PROFILE), set(release.CHANNELS))
        self.assertNotEqual(release.safe_name('a:b'), release.safe_name('a_b'))

    def test_release_is_pinned_to_this_engines_buffer_channels(self):
        # The Buffer organisation is shared with other ventures (27 Oct 2026).
        others = [{'id': 'dddddddddddddddddddddd01', 'service': 'tiktok', 'name': 'fulltime.fm',
                   'isDisconnected': False, 'isLocked': False},
                  {'id': 'dddddddddddddddddddddd02', 'service': 'instagram', 'name': 'yourdoghasnotes',
                   'isDisconnected': False, 'isLocked': False}]
        slot = {'channel': 'tiktok'}
        self.assertEqual(release.resolve_channel(slot, others + self.channels)['id'], '6adccbdd778b240e2fafc32e')
        only_others = others + [c for c in self.channels if c['service'] != 'tiktok' or c['name'] != 'therealkrisho']
        with self.assertRaisesRegex(ValueError, 'therealkrisho.*never guess'):
            release.resolve_channel(slot, only_others)
        self.assertEqual(set(release.BUFFER_NAME), set(release.CHANNELS))

    def test_threads_refuses_personal_connection_after_brand_routing_correction(self):
        personal = {'id': release.BUFFER_CHANNEL_ID['threads'], 'service': 'threads',
                    'name': 'krishraja1', 'isDisconnected': False, 'isLocked': False}
        with self.assertRaisesRegex(ValueError, 'threads/makeyourmind.up.*never guess'):
            release.resolve_channel({'channel': 'threads'}, [personal])
        self.assertEqual(release.account_hold('threads', {'channel': personal}), 'wrong_account')

    def test_threads_refuses_previous_channel_id_even_with_branded_name(self):
        previous = {'id': '6adccb77778b240e2fafbe75', 'service': 'threads',
                    'name': 'makeyourmind.up', 'isDisconnected': False, 'isLocked': False}
        with self.assertRaisesRegex(ValueError, 'not this engine.*pinned threads'):
            release.resolve_channel({'channel': 'threads'}, [previous])

    def test_channel_ids_are_pinned_and_other_ventures_denied(self):
        # Read back with a read-only list_channels of "My organization" on 28 Oct 2026.
        self.assertEqual(release.BUFFER_CHANNEL_ID, {
            'substack-notes': '6ae09edc2f1f5ed648e9e48c', 'youtube': '6adccf83778b240e2fafe7af',
            'instagram': '6adccb3a778b240e2fafbb63', 'x': '6adccbf5778b240e2fafc457',
            'tiktok': '6adccbdd778b240e2fafc32e',
            'threads': '6af6cf0f62b70b94b017c3b0', 'facebook': '6adccc1e778b240e2fafc615'})
        self.assertEqual(set(release.DENIED_CHANNELS), {'6ae09bba2f1f5ed648e9cbfc', '6ae096d32f1f5ed648e99e98',
                                                        '6ae0973f2f1f5ed648e9a327', '6ae096872f1f5ed648e99b6d'})
        # LinkedIn's channel was pinned until 13 Nov 2026; it is growth-mindmake's now and refused by its id.
        self.assertEqual(release.HANDED_OFF_CHANNELS, {'6adccba0778b240e2fafc06d': 'linkedin'})
        self.assertFalse(set(release.DENIED_CHANNELS) & set(release.BUFFER_CHANNEL_ID.values()))
        self.assertFalse(set(release.HANDED_OFF_CHANNELS) & set(release.BUFFER_CHANNEL_ID.values()))
        self.assertEqual(len(set(release.BUFFER_CHANNEL_ID.values())),
                         len([c for c in release.CHANNELS if c not in release.HANDED_OFF_CHANNELS.values()]))
        for channel_id in list(release.DENIED_CHANNELS) + list(release.BUFFER_CHANNEL_ID.values()):
            self.assertRegex(channel_id, release.BUFFER_ID)
        # Every fixture channel this engine owns resolves to its pinned id, never a decoy beside it.
        for sid, slot in self.slots.items():
            self.assertEqual(release.resolve_channel(slot, self.channels)['id'],
                             release.BUFFER_CHANNEL_ID[slot['channel']], sid)

    def test_decoy_and_denylisted_channel_ids_are_refused(self):
        slot = self.slots['tiktok-photo-1']
        ours = self.channel('tiktok')
        fulltime = dict(ours, id='6ae09bba2f1f5ed648e9cbfc')
        reconnected = dict(ours, id='eeeeeeeeeeeeeeeeeeeeee01')
        without_ours = [c for c in self.channels if c is not ours]
        # Another venture's channel renamed to look like ours is refused by its id.
        with self.assertRaisesRegex(ValueError, "fulltime.fm TikTok, another venture's"):
            release.resolve_channel(slot, without_ours + [fulltime])
        # So is an unknown id under our name, until a reviewed change pins it.
        with self.assertRaisesRegex(ValueError, "not this engine's pinned tiktok channel"):
            release.resolve_channel(slot, without_ours + [reconnected])
        for decoy in (fulltime, reconnected):
            result = self.plan(channels=without_ours + [decoy])
            self.assertNotIn('tiktok-photo-1', self.by_slot(result))
            self.assertIn('never guess', self.holds(result)['tiktok-photo-1'])
            self.assertEqual(len(result['calls']), len(self.slots) - 1)
        # A channel handed straight to call_arguments meets the same lock.
        for channel_id, reason in (('6ae0973f2f1f5ed648e9a327', 'yourdoghasnotes TikTok'),
                                   ('eeeeeeeeeeeeeeeeeeeeee01', 'not this engine')):
            with self.assertRaisesRegex(ValueError, reason):
                release.call_arguments(slot, dict(ours, id=channel_id), NOW)
        ig = self.slots['ig-story-1']
        with self.assertRaisesRegex(ValueError, 'yourdoghasnotes Instagram'):
            release.call_arguments(ig, dict(self.channel('instagram'), id='6ae096872f1f5ed648e99b6d'), NOW,
                                   self.targets['ig-story-1'])

    def test_hand_built_calls_to_other_channels_are_refused(self):
        call = self.by_slot(self.plan())['notes-1']
        self.assertEqual(release.argument_errors(call, self.slots['notes-1']), [])
        for denied, name in sorted(release.DENIED_CHANNELS.items()):
            bad = copy.deepcopy(call)
            bad['arguments']['channelId'] = denied
            errors = release.argument_errors(bad, self.slots['notes-1'])
            self.assertTrue(any(name in e and "another venture's" in e for e in errors), errors)
        mixed = copy.deepcopy(call)
        mixed['channel_id'] = release.BUFFER_CHANNEL_ID['x']
        self.assertIn("Buffer channel 6adccbf5778b240e2fafc457 is not this engine's pinned substack-notes channel",
                      release.argument_errors(mixed, self.slots['notes-1']))
        bare = {'tool': 'create_post', 'arguments': {k: v for k, v in call['arguments'].items() if k != 'channelId'}}
        errors = release.argument_errors(bare, self.slots['notes-1'])
        self.assertIn('a create_post names its pinned Buffer channelId', errors)
        self.assertIn('the call names no Buffer channel; release only acts on a pinned channel', errors)
        odd = copy.deepcopy(call)
        odd['arguments']['channelId'] = [release.BUFFER_CHANNEL_ID['substack-notes']]
        self.assertIn('Buffer channelId must be text, not list', release.argument_errors(odd, self.slots['notes-1']))

    def test_readback_and_publications_on_other_channels_never_count(self):
        slot = self.slots['threads-1']
        ledger = self.ledger()
        post = load('readback-live')['threads-1']
        self.assertEqual(release.check_readback(slot, post, 'live', ledger)['channel_id'],
                         release.BUFFER_CHANNEL_ID['threads'])
        # A ledger edited by hand to point at another venture's channel proves nothing.
        tampered = copy.deepcopy(ledger)
        tampered['released']['threads-1']['channel_id'] = '6ae096d32f1f5ed648e99e98'
        moved = dict(post, channelId='6ae096d32f1f5ed648e99e98')
        with self.assertRaisesRegex(ValueError, 'Heartside Facebook'):
            release.check_readback(slot, moved, 'live', tampered)
        self.assertEqual(len(release.engine_publications([post], ledger)), 1)
        self.assertEqual(release.engine_publications([moved], tampered), [])

    def test_copy_lint_holds_a_signed_slot_and_releases_the_rest(self):
        # Krish, 28 Oct 2026: "don't add stupid eyebrow text and asterisks and "generated by AI" and
        # "Krish's take" verbal diahorrea like you tend to."
        # And Krish, 2026-10-28: "Remember, no content refers to Krish, ever."
        for words, pattern in (('My take: the money moved to the chips.', 'take_label'),
                               ('The money moved to the chips, by Krish Raja.', 'no_name'),
                               ('The *real* cost is the lock-in.', 'asterisk'),
                               ('BREAKING: Disney is hiring the team.', 'eyebrow_label'),
                               ('Disney hires the team. Generated by AI.', 'ai_provenance_label'),
                               ('Visuals by Midjourney. Disney hires the team.', 'ai_credit_line'),
                               # Krish, 2026-11-01: "Growth engine will start auto posting this through Buffer and
                               # we cannot risk crappy formatting." Buffer sends the words verbatim; no channel
                               # renders Markdown.
                               ('## The bottom rung is going\nJuniors fell from 27% to 9%.', 'markdown_heading'),
                               ('Read it [here](https://makeyourmindup.ai)', 'markdown_link'),
                               ('> We hire for 2030.\nThat was the line.', 'markdown_quote'),
                               ('Ask it to run `update_notes` every week.', 'backtick')):
            spec, decision = copy.deepcopy(self.spec), copy.deepcopy(self.decision)
            slot = [s for s in spec['slots'] if s['slot_id'] == 'threads-1'][0]
            slot['words'] = words
            resign(slot, decision, spec)
            result = self.plan(spec, decision)
            self.assertNotIn('threads-1', self.by_slot(result), words)
            self.assertIn('copy_lint_refused: copy lint ' + pattern, self.holds(result)['threads-1'])
            self.assertNotIn('threads-1', result['ledger']['released'])
            self.assertEqual(len(result['calls']), len(self.slots) - 1)
            call = self.by_slot(self.plan())['threads-1']
            call['arguments']['text'] = words
            self.assertTrue(any(e.startswith('copy lint ' + pattern) for e in
                                release.argument_errors(call, self.slots['threads-1'])))
        # AI as the subject is the channel's beat, never refused.
        spec, decision = copy.deepcopy(self.spec), copy.deepcopy(self.decision)
        slot = [s for s in spec['slots'] if s['slot_id'] == 'threads-1'][0]
        slot['words'] = 'AI-generated music changes who gets paid. Who signs the cheque?'
        resign(slot, decision, spec)
        result = self.plan(spec, decision)
        self.assertIn('threads-1', self.by_slot(result))
        self.assertEqual(result['ledger']['released']['threads-1']['copy_lint_version'],
                         release.copy_lint_version())

    def test_unreadable_copy_lint_holds_everything(self):
        def broken(text, applies_to='channel_copy', path=None):
            raise ValueError('copy lint config unreadable: synthetic')
        with patch.object(release, 'copy_lint_errors', broken):
            result = self.plan()
        self.assertEqual(result['calls'], [])
        for sid in self.slots:
            self.assertIn('copy lint could not run, so nothing releases', self.holds(result)[sid])

    def test_cli_writes_ledger_and_evidence_only_under_scratch(self):
        root = self.dir / 'repo'
        root.mkdir()
        argv = ['release', 'plan', str(FIX / 'spec.json'), '--decision', str(FIX / 'decision.json'),
                '--assets', str(self.dir), '--channels', str(FIX / 'channels.json'),
                '--targets', str(FIX / 'targets.json'), '--now', NOW]
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(release.main(argv, root), 0)
        self.assertEqual(len(json.loads(out.getvalue())), len(self.slots))
        run_dir = root / '.scratch' / 'runs' / release.safe_name(self.spec['run_id'])
        self.assertTrue((run_dir / 'ledger.json').is_file())
        self.assertFalse((run_dir / 'ledger.json.lock').exists())
        for stage in ('queued', 'live'):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = release.main(['release', 'check', str(FIX / 'spec.json'), '--readback',
                                     str(FIX / ('readback-' + stage + '.json')), '--stage', stage, '--now', NOW], root)
            self.assertEqual(code, 0, out.getvalue())
            self.assertTrue((run_dir / stage / 'threads-1.json').is_file())
        ledger = json.loads((run_dir / 'ledger.json').read_text(encoding='utf-8'))
        self.assertEqual(ledger['released']['threads-1']['post_id'], THREADS_POST)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(release.main(argv[:-2] + ['--ledger', str(self.dir / 'outside.json')], root), 1)
            other = root / '.scratch' / 'other.json'
            self.assertEqual(release.main(argv[:-2] + ['--ledger', str(other)], root), 1)
            empty = self.dir / 'empty'
            empty.mkdir()
            self.assertEqual(release.main(['check', str(FIX / 'spec.json'), '--readback',
                                           str(FIX / 'readback-live.json'), '--stage', 'live'], empty), 1)
            ledger['run_id'] = 'synthetic:other'
            (run_dir / 'ledger.json').write_text(json.dumps(ledger), encoding='utf-8')
            self.assertEqual(release.main(['check', str(FIX / 'spec.json'), '--readback',
                                           str(FIX / 'readback-live.json'), '--stage', 'live'], root), 1)
        self.assertFalse((self.dir / 'outside.json').exists())
        self.assertFalse(other.exists())


if __name__ == '__main__':
    unittest.main()
