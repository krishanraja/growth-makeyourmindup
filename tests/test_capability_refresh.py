"""The Buffer capability refresh (engine/run/capability_refresh.py), against a synthetic fixture of Buffer posts.

Every post id, asset url and word in tests/fixtures/capabilities/history.json is made up; its channel ids are this
engine's own pinned table and one other venture's denied id. No test reaches Buffer, Control Center or GitHub, and
none writes to this checkout's social/tools/buffer.json: a signed write runs on a copy.
"""
import contextlib
import copy
import io
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile
import unittest
from unittest import mock

from engine import buffer_channels, social
from engine.core import read_json
from engine.run import capability_refresh as cr
from engine.run import cli

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'tests' / 'fixtures' / 'capabilities' / 'history.json'
SIGNED = mock.patch.object(buffer_channels, 'DECISION_20_SIGNED', '2026-12-10')


def pid(n):
    return 'f00d%020x' % n


def fixture():
    data = read_json(FIXTURE)
    return data['sent'], data['errored'], data['now']


def proposal():
    sent, errored, now = fixture()
    routes, place = cr.history(sent, errored, now)
    record = read_json(ROOT / cr.TOOL_FILE)
    new, counts, changed = cr.refresh(record, routes, now)
    return record, new, counts, changed, place


def cap(record, channel, fmt):
    return next(c for c in record['capabilities'] if (c['channel'], c['format']) == (channel, fmt))


class FakeBuffer:
    def __init__(self, sent, errored, fail=None):
        self.sent, self.errored, self.fail, self.calls = sent, errored, fail, []

    def list_posts(self, status=None, since=None):
        self.calls.append((status, since))
        if self.fail:
            raise self.fail
        return {'sent': self.sent, 'error': self.errored}[status]


class Coded(Exception):
    code = 'buffer_timeout'


def run(argv, root=ROOT, buffer=None):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = cr.main(argv, buffer=buffer, root=root, out=print)
    return code, out.getvalue()


class Workspace:
    """A copy of the parts of this checkout social.inventory reads, so a write never touches the real file."""

    def __enter__(self):
        self.dir = tempfile.TemporaryDirectory()
        root = Path(self.dir.name)
        for name in ('social', 'docs'):
            shutil.copytree(ROOT / name, root / name)
        return root

    def __exit__(self, *exc):
        self.dir.cleanup()


class TheTikTokCarouselIsHeldNow(unittest.TestCase):
    def test_the_route_is_held_with_the_november_spam_flags(self):
        record = cap(read_json(ROOT / cr.TOOL_FILE), 'tiktok', 'carousel')
        self.assertEqual(record['status'], 'held')
        for day in ('14', '17', '20 Nov 2026'):
            self.assertIn(day, record['failure'])
        self.assertIn('spam', record['failure'])
        self.assertIn('19 Nov 2026', record['failure'])  # the media error
        self.assertTrue(all(record.get(k) for k in social.HELD_FIELDS))
        looked = social.route('tiktok', 'carousel', as_of='2026-12-09')
        self.assertIn(social.HELD, looked['holds'])
        self.assertEqual(looked['route_hold']['held_since'], '2026-12-09')

    def test_the_record_still_passes_the_inventory(self):
        social.inventory(ROOT)


@mock.patch.object(buffer_channels, 'DECISION_20_SIGNED', None)
class WhileUnsigned(unittest.TestCase):
    def test_writes_wait_on_decision_20(self):
        self.assertFalse(cr.writes_live())
        with SIGNED:
            self.assertTrue(cr.writes_live())

    def test_write_off_leaves_the_record_and_keeps_a_proposal(self):
        with Workspace() as root:
            before = (root / cr.TOOL_FILE).read_bytes()
            code, text = run(['capabilities', '--write', '--history', str(FIXTURE), '--now', fixture()[2]], root)
            self.assertEqual(code, 0, text)
            self.assertEqual((root / cr.TOOL_FILE).read_bytes(), before)
            self.assertIn('off until Krish signs decision 20', text)
            kept = read_json(root / cr.SCRATCH_FILE)
            self.assertEqual(cap(kept, 'instagram', 'short-video')['status'], 'verified')


class TheRules(unittest.TestCase):
    def setUp(self):
        self.before, self.after, self.counts, self.changed, self.place = proposal()

    def test_a_sent_post_in_14_days_verifies_its_route_with_its_ref_and_date(self):
        reel = cap(self.after, 'instagram', 'short-video')
        self.assertEqual((reel['status'], reel['verified_at'], reel['evidence_post_sha256']),
                         ('verified', '2026-12-07', cr.post_ref(pid(2))))
        self.assertIn(cr.post_ref(pid(2)), reel['evidence_ref'])
        # The record is public (defect 5b of the 8 Dec review): never a post id, only its short sha256.
        self.assertNotIn(pid(2), json.dumps(self.after))
        self.assertEqual(cr.post_ref(pid(2)), hashlib.sha256(pid(2).encode()).hexdigest()[:16])
        self.assertIn('publish', reel['verified_operations'])
        self.assertEqual(reel['cover'], cap(self.before, 'instagram', 'short-video')['cover'])  # carried forward
        self.assertEqual(cap(self.after, 'youtube', 'short-video')['evidence_post_sha256'], cr.post_ref(pid(3)))
        self.assertEqual(cap(self.after, 'substack-notes', 'note')['verified_at'], '2026-12-06')
        story = cap(self.after, 'facebook', 'story')
        self.assertEqual((story['verified_at'], story['verified_operations']), ('2026-12-08', ['draft', 'publish']))

    def test_the_newest_sent_post_names_the_route(self):
        sent, errored, now = fixture()
        older = dict(sent[1], id=pid(30), sentAt='2026-12-01T15:00:00Z')
        routes, _ = cr.history(sent + [older], errored, now)
        self.assertEqual(routes[('instagram', 'short-video')]['sent'][0], pid(2))

    def test_a_spam_flag_in_14_days_holds_its_route(self):
        single = cap(self.after, 'facebook', 'single-image')
        self.assertEqual((single['status'], single['held_since']), ('held', '2026-12-09'))
        self.assertNotIn(pid(21), json.dumps(single))
        self.assertIn('1 flagged as spam, on', single['evidence_ref'])
        self.assertIn('1 spam flag', single['failure'])
        self.assertTrue(all(single.get(k) for k in social.HELD_FIELDS))

    def test_spam_wins_over_a_sent_post(self):
        reel = cap(self.after, 'facebook', 'short-video')
        self.assertEqual(reel['status'], 'held')
        self.assertIn('2 spam flags', reel['failure'])
        self.assertIn('2026-12-02, 2026-12-05', reel['failure'])
        self.assertNotIn('evidence_post_sha256', reel)

    def test_an_errored_post_with_no_reason_is_spam_unknown_never_a_no(self):
        # Defect 10 of the 8 Dec review: Buffer's live listing selects no error field, so spam is said as unknown.
        sent, errored, now = fixture()
        bare = [{k: v for k, v in p.items() if k not in cr.ERROR_KEYS} for p in errored]
        self.assertEqual(cr.reasonless(bare), len(bare))
        self.assertEqual(cr.reasonless(errored), len([p for p in errored if not any(k in p for k in cr.ERROR_KEYS)]))
        with Workspace() as root, tempfile.TemporaryDirectory() as tmp:
            history = Path(tmp) / 'history.json'
            history.write_text(json.dumps({'sent': sent, 'errored': bare}), encoding='utf-8')
            code, text = run(['capabilities', '--history', str(history), '--now', now], root)
            self.assertEqual(code, 0, text)
            self.assertIn('spam unknown on ' + str(len(bare)) + ' errored post', text)

    def test_a_held_route_is_never_lifted(self):
        self.assertEqual(cap(self.after, 'tiktok', 'carousel'), cap(self.before, 'tiktok', 'carousel'))
        self.assertEqual(self.counts['held_kept'], 1)

    def test_an_error_that_is_not_spam_holds_nothing(self):
        self.assertEqual(cap(self.after, 'threads', 'text'), cap(self.before, 'threads', 'text'))

    def test_what_cannot_be_placed_changes_nothing(self):
        self.assertEqual(self.place, {'unclassified': 1, 'foreign': 1, 'imported': 1, 'out_of_window': 1})
        self.assertEqual(cap(self.after, 'x', 'text'), cap(self.before, 'x', 'text'))  # sent 20 Nov, out of window
        self.assertEqual(cap(self.after, 'instagram', 'single-image'), cap(self.before, 'instagram', 'single-image'))
        for record in self.after['capabilities']:
            if record['format'] == 'meme':
                self.assertEqual(record, cap(self.before, record['channel'], 'meme'))

    def test_only_the_named_routes_move_and_none_is_added_or_removed(self):
        self.assertEqual(len(self.after['capabilities']), len(self.before['capabilities']))
        moved = sorted(k for k in ((c['channel'], c['format']) for c in self.after['capabilities'])
                       if cap(self.after, *k) != cap(self.before, *k))
        self.assertEqual(moved, sorted([('instagram', 'carousel'), ('instagram', 'short-video'),
                                        ('youtube', 'short-video'), ('substack-notes', 'note'),
                                        ('facebook', 'story'), ('facebook', 'single-image'),
                                        ('facebook', 'short-video')]))
        self.assertEqual((self.counts['verified'], self.counts['held']), (5, 2))
        self.assertEqual(sorted(c[:2] for c in self.changed), moved)

    def test_the_proposal_passes_the_schema_and_the_social_checks(self):
        with Workspace() as root:
            (root / cr.TOOL_FILE).write_text(json.dumps(self.after, ensure_ascii=False, indent=2) + '\n',
                                             encoding='utf-8')
            social.inventory(root)

    def test_a_fresh_verification_is_not_rewritten_but_a_stale_one_moves(self):
        sent, errored, now = fixture()
        routes, _ = cr.history(sent, errored, now)
        record = copy.deepcopy(self.after)
        again, counts, changed = cr.refresh(record, routes, now)
        self.assertEqual((counts['verified'], changed), (0, []))  # the second run of the day changes nothing
        self.assertEqual(again, record)
        reel = cap(record, 'instagram', 'short-video')
        reel['verified_at'] = '2026-12-03'  # four days before the newest sent post
        moved, counts, _ = cr.refresh(record, routes, now)
        self.assertEqual((counts['verified'], cap(moved, 'instagram', 'short-video')['verified_at']), (1, '2026-12-07'))

    def test_the_refresh_never_changes_its_input(self):
        record = read_json(ROOT / cr.TOOL_FILE)
        snapshot = copy.deepcopy(record)
        sent, errored, now = fixture()
        cr.refresh(record, cr.history(sent, errored, now)[0], now)
        self.assertEqual(record, snapshot)


class Classification(unittest.TestCase):
    def post(self, kinds, mtype=None):
        assets = [{'type': k} for k in kinds]
        return {'assets': assets, 'metadata': {'type': mtype} if mtype else {}}

    def test_formats(self):
        f = cr.format_of
        self.assertEqual(f('instagram', self.post(['image', 'image'])), 'carousel')
        self.assertEqual(f('tiktok', self.post(['image'] * 5, 'carousel')), 'carousel')
        self.assertEqual(f('x', self.post(['image'])), 'single-image')
        self.assertEqual(f('x', self.post([])), 'text')
        self.assertIsNone(f('instagram', self.post([])))
        self.assertEqual(f('instagram', self.post(['image'], 'story')), 'story')
        self.assertIsNone(f('x', self.post(['image'], 'story')))
        self.assertEqual(f('tiktok', self.post(['video'])), 'short-video')
        self.assertEqual(f('youtube', self.post(['video'])), 'short-video')
        self.assertEqual(f('youtube', self.post(['video'], 'short')), 'short-video')
        self.assertIsNone(f('youtube', self.post(['video'], 'video')))  # not yet read live: never guessed
        self.assertIsNone(f('instagram', self.post(['video', 'video'])))
        self.assertEqual(f('substack-notes', self.post(['image'])), 'note')
        self.assertIsNone(f('instagram', self.post(['document'])))

    def test_a_post_is_this_engines_only_by_its_pinned_id_and_service(self):
        ig = buffer_channels.BUFFER_CHANNEL_ID['instagram']
        self.assertEqual(cr.channel_of({'channel': {'id': ig, 'service': 'instagram'}}), 'instagram')
        self.assertIsNone(cr.channel_of({'channel': {'id': ig, 'service': 'tiktok'}}))
        for cid in list(buffer_channels.DENIED_CHANNELS) + list(buffer_channels.HANDED_OFF_CHANNELS):
            self.assertIsNone(cr.channel_of({'channel': {'id': cid}}))

    def test_spam_is_read_only_from_an_errored_posts_own_reason(self):
        self.assertTrue(cr.spam_flagged({'status': 'error', 'error': {'message': 'Marked as SPAM'}}))
        self.assertTrue(cr.spam_flagged({'status': 'error', 'errors': [{'message': 'spam'}]}))
        self.assertFalse(cr.spam_flagged({'status': 'sent', 'error': 'spam'}))
        self.assertFalse(cr.spam_flagged({'status': 'error', 'text': 'a post about spam'}))
        self.assertFalse(cr.spam_flagged({'status': 'error'}))


class TheCommand(unittest.TestCase):
    def test_it_is_routed(self):
        self.assertEqual(cli.ROUTES['capabilities'], 'capability_refresh')

    def test_signed_and_write_rewrites_the_record_and_it_passes_the_inventory(self):
        sent, errored, now = fixture()
        with Workspace() as root, SIGNED:
            code, text = run(['capabilities', '--history', str(FIXTURE), '--now', now], root)
            self.assertEqual(code, 0, text)
            self.assertIn('dry run', text)
            self.assertEqual(read_json(root / cr.TOOL_FILE), read_json(ROOT / cr.TOOL_FILE))
            code, text = run(['capabilities', '--write', '--history', str(FIXTURE), '--now', now], root)
            self.assertEqual(code, 0, text)
            self.assertIn('wrote social/tools/buffer.json', text)
            written = read_json(root / cr.TOOL_FILE)
            self.assertEqual(cap(written, 'instagram', 'short-video')['evidence_post_sha256'], cr.post_ref(pid(2)))
            self.assertNotIn(pid(2), (root / cr.TOOL_FILE).read_text(encoding='utf-8'))
            social.inventory(root)
            code, text = run(['capabilities', '--write', '--history', str(FIXTURE), '--now', now], root)
            self.assertIn('nothing to change', text)

    def test_a_refused_record_is_put_back(self):
        sent, errored, now = fixture()
        with Workspace() as root, SIGNED, mock.patch.object(social, 'inventory', side_effect=ValueError('no')):
            before = (root / cr.TOOL_FILE).read_bytes()
            code, text = run(['capabilities', '--write', '--history', str(FIXTURE), '--now', now], root)
            self.assertEqual(code, 1)
            self.assertIn('put back', text)
            self.assertEqual((root / cr.TOOL_FILE).read_bytes(), before)

    def test_it_reads_buffer_read_only_over_14_days(self):
        sent, errored, now = fixture()
        fake = FakeBuffer(sent, errored)
        with Workspace() as root:
            code, text = run(['capabilities', '--now', now], root, buffer=(fake, None))
        self.assertEqual(code, 0, text)
        self.assertEqual([c[0] for c in fake.calls], ['sent', 'error'])
        self.assertTrue(all(c[1].startswith('2026-11-25T15:00:00') for c in fake.calls))
        self.assertIn('read 11 sent and 4 errored posts', text)

    def test_the_log_carries_counts_never_a_post_id(self):
        sent, errored, now = fixture()
        with Workspace() as root, SIGNED:
            _, text = run(['capabilities', '--write', '--now', now], root, buffer=(FakeBuffer(sent, errored), None))
        ids = {p['id'] for p in sent + errored}
        self.assertFalse([i for i in ids if i in text])
        self.assertFalse(re.search(r'https?://', text))

    def test_no_key_is_a_note_and_a_read_failure_is_a_code(self):
        with Workspace() as root:
            code, text = run(['capabilities', '--write'], root, buffer=(None, 'Buffer not configured'))
            self.assertEqual((code, text.strip()), (0, 'Buffer not configured: capability record not refreshed'))
            code, text = run(['capabilities'], root, buffer=(FakeBuffer([], [], Coded('secret words')), None))
            self.assertEqual(code, 1)
            self.assertIn('(buffer_timeout)', text)
            self.assertNotIn('secret words', text)


class TheWorkflow(unittest.TestCase):
    def setUp(self):
        self.text = (ROOT / '.github' / 'workflows' / 'measure.yml').read_text(encoding='utf-8')
        self.measure, self.job = self.text.split('\n  capabilities:\n')

    def test_the_measure_job_stays_read_only_and_the_capabilities_job_writes_one_file(self):
        self.assertIn('contents: read', self.measure)
        self.assertNotIn('write', re.sub(r'#.*', '', self.measure))
        self.assertEqual(re.findall(r'^\s+(\w+): (?:read|write)$', self.job, re.M), ['contents'])
        self.assertIn('contents: write', self.job)
        self.assertIn('python growth.py run capabilities --write', self.job)
        self.assertEqual(re.findall(r'git add (\S+)', self.job), ['social/tools/buffer.json'])
        self.assertEqual(set(re.findall(r'secrets\.([A-Za-z0-9_]+)', self.job)), {'BUFFER_API_KEY'})
        self.assertLess(self.job.index('run capabilities --write'), self.job.index('git add'))
        for banned in ('upload-artifact', 'set -x', 'git add -A', 'git add .', '--force', 'claude', 'CONTROL_CENTER'):
            self.assertNotIn(banned, self.job)


if __name__ == '__main__':
    unittest.main()
