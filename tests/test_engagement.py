"""The day's engagement taps as one copy and open ask (protocol 1.14.0). Synthetic fixtures only."""
import json
from pathlib import Path
import unittest

from engine.cc_loop import Loop, workspace_report
from engine.control_center import (ENGAGE_VERSION, ProtocolError, action_errors, copy_open, engage_action, proposal,
                                   validate_report)

ROOT = Path(__file__).resolve().parents[1]
NOW = '2026-10-29T15:00:00Z'
GAP = {'week_of': '2026-10-26', 'week_target': 25, 'current': 0, 'as_of': '2026-10-27', 'urgency': 4,
       'reason': 'under two fifths'}
CALM = dict(GAP, current=30, urgency=1, reason="at or above this week's target")


def radar(n, url='https://x.com/synthetic_one/status/18500000000000{}', platform='x'):
    items, meta = [], []
    for i in range(n):
        items.append({'platform': platform, 'text': 'TEST FIXTURE ONLY. A useful reply number ' + str(i) + '.',
                      'target_url': url.format(i), 'target_name': 'Synthetic author ' + str(i)})
        meta.append({'item_id': 'radar-' + str(i), 'placement': 'comment', 'minutes': 1, 'priority': 1,
                     'evidence_ids': ['ev'], 'expires_at': '2026-10-30T0' + str(i % 10) + ':00:00Z',
                     'why_now': 'Fixture only.', 'success_check': 'Fixture.'})
    envelope = {'pack': {'kind': 'radar', 'items': items}, 'metadata': meta,
                'evidence': [{'evidence_id': 'ev', 'kind': 'source_thread', 'url': 'https://x.com/synthetic_one'}]}
    queue = {'items': [{'item_id': m['item_id']} for m in meta], 'deferred': [], 'budget_minutes': 20}
    return envelope, queue


def report(n, gap=GAP, **kw):
    envelope, queue = radar(n, **kw)
    return workspace_report('radar', 'makeyourmindup:2026-10-29:radar', NOW, [envelope], queue, rev='fixture',
                            root=ROOT, gap=gap)[0]


class EngagementTask(unittest.TestCase):
    def test_taps_go_as_one_copy_open_ask(self):
        result = report(4)
        self.assertEqual(len(result['proposals']), 1, 'one ask, however many taps')
        task = result['proposals'][0]
        action = copy_open(task)
        self.assertEqual((task['wall'], task['kind'], task['channel']), ('post', 'prepared', 'engage'))
        self.assertNotIn('stage', task)
        self.assertEqual(result['schema_version'], ENGAGE_VERSION)
        self.assertEqual(set(action), {'version', 'channel', 'kind', 'body', 'taps'})
        self.assertEqual((action['version'], action['kind']), (2, 'copy_open'))
        self.assertEqual(len(action['taps']), 4)
        self.assertEqual(set(action['taps'][0]), {'label', 'text', 'url'})
        self.assertTrue(action['taps'][0]['url'].startswith('https://x.com/'))
        self.assertEqual(task['expires_at'], '2026-10-30T00:00:00Z', 'the ask expires with its first tap')
        self.assertEqual(task['close_condition']['event'], 'tapped')

    def test_as_many_as_clear_the_bar_up_to_the_urgency_cap(self):
        self.assertEqual(len(copy_open(report(18)['proposals'][0])['taps']), 15, 'U4 takes 15')
        calm = report(18, CALM)
        self.assertEqual(len(copy_open(calm['proposals'][0])['taps']), 5, 'U1 keeps five')
        over = [h for h in calm['holds'] if h['reason'].startswith("Over today's engagement cap")]
        self.assertEqual(len(over), 13, 'every tap past the cap is held by name, never dropped')

    def test_a_tap_without_a_public_page_or_with_contact_details_is_held(self):
        result = report(2, url='http://example.invalid/{}')
        self.assertEqual(result['proposals'], [])
        self.assertTrue(all(h['reason'] == 'Engagement draft cannot be a tap' for h in result['holds']))
        with self.assertRaises(ValueError):
            engage_action('body', [{'label': 'x', 'text': 'Write to me at someone@example.org', 'url': 'https://a.b/'}])
        with self.assertRaises(ValueError):
            engage_action('body', [{'label': 'x', 'text': 'Call 415 555 0100', 'url': 'https://a.b/'}])
        with self.assertRaises(ValueError):
            engage_action('body', [])

    def test_taps_follow_control_centers_own_rule(self):
        def errors(text='Fixture.', url='https://a.b/c'):
            return action_errors({'body': 'x', 'taps': [{'label': 'x', 'text': text, 'url': url}]})
        # src/lib/growthEngines.ts: any run of ten digits however spaced, and a page of 2000 characters at most.
        self.assertTrue(errors('Seen in 2024 2025 2026 and since.'))
        self.assertTrue(errors('Ring 4155550100.'))
        self.assertTrue(errors('Write to SOMEONE@EXAMPLE.ORG'))
        self.assertEqual(errors('Up 40 percent since 2024.'), [], 'a year or a figure is not a number to ring')
        self.assertTrue(errors(url='https://a.b/' + 'c' * 2000))
        self.assertTrue(errors(url='https://wa.me/14155550100'), 'a private chat is not a public page')
        self.assertTrue(errors(url='https://a.b/share?to=someone'), 'a contact key is refused')
        self.assertTrue(errors(url='https://a.b/p/someone%40example.org'), 'an encoded address is refused')
        self.assertEqual(errors(url='https://x.com/someone/status/1849000000000000000'), [], 'a post id is not a number')
        self.assertEqual(errors(url='https://www.linkedin.com/feed/update/urn:li:activity:7254000000000000000/'), [])

    def test_one_bad_tap_is_held_alone(self):
        envelope, queue = radar(3)
        envelope['pack']['items'][1]['text'] = 'TEST FIXTURE ONLY. We ran it in 2024 2025 2026.'
        result = workspace_report('radar', 'makeyourmindup:2026-10-29:radar', NOW, [envelope], queue, rev='fixture',
                                  root=ROOT, gap=GAP)[0]
        self.assertEqual(len(copy_open(result['proposals'][0])['taps']), 2, 'the other taps still go')
        held = [h for h in result['holds'] if h['reason'] == 'Engagement draft cannot be a tap']
        self.assertEqual([h['detail'].split(':')[0] for h in held], ['radar-1'])

    def test_report_refuses_a_task_off_the_post_wall(self):
        payload = json.dumps(engage_action('body', [{'label': 'x', 'text': 'Fixture.', 'url': 'https://a.b/c'}]))
        bad = proposal('makeyourmindup:engage:x', 'Fixture', 'Fixture', 'advice', 'strategy', 'tapped',
                       channel='engage', exact_payload=payload)
        good = report(1)
        good['proposals'] = [bad]
        from engine.control_center import report_digest
        good['payload_sha256'] = report_digest(good)
        with self.assertRaisesRegex(ValueError, 'sits behind post'):
            validate_report(good)

    def test_plain_fallback_carries_the_same_taps_at_the_old_version(self):
        envelope, queue = radar(3)
        plain = workspace_report('radar', 'r1', NOW, [envelope], queue, rev='fixture', root=ROOT, gap=GAP,
                                 plain_taps=True)[0]
        task = plain['proposals'][0]
        self.assertIsNone(copy_open(task))
        self.assertEqual(plain['schema_version'], '1.0.0')
        self.assertEqual((task['kind'], task['wall'], task['proposal_id']),
                         ('advice', 'post', report(3)['proposals'][0]['proposal_id']))
        self.assertEqual(task['exact_payload'].count('\nOpen: https://'), 3)

    def test_loop_degrades_once_when_control_center_cannot_take_the_task(self):
        class Client:
            def __init__(self, refuse):
                self.refuse, self.posted = refuse, []

            def attempt(self, record):
                return {'ok': True}

            def capabilities(self):
                return {'ok': True, 'features': {}}

            def directive(self):
                return {'ok': True, 'directive': {}}

            def post_report(self, value):
                self.posted.append(value)
                if copy_open(value['proposals'][0]) and self.refuse:
                    raise ProtocolError(self.refuse)
                return {'conflict': False, 'replayed': False, 'readback_matches': True}

            def decisions(self, since):
                return []
        envelope, queue = radar(2)

        def build(directive, plain_taps=False):
            return workspace_report('radar', 'r1', NOW, [envelope], queue, rev='fixture', root=ROOT, gap=GAP,
                                    plain_taps=plain_taps)
        for code in ('schema_version_unsupported', 'copy_open_unsupported', 'bad_request'):
            client = Client(code)
            loop = Loop(client, 'radar', 'r1', lambda: NOW)
            loop.start()
            outcome = loop.finish(build, NOW, degrade=lambda d: build(d, True))
            self.assertEqual((outcome['status'], outcome['degraded'], len(client.posted)), ('succeeded', code, 2))
            self.assertIsNone(copy_open(outcome['report']['proposals'][0]))
        client = Client('rate_limited')
        loop = Loop(client, 'radar', 'r1', lambda: NOW)
        loop.start()
        outcome = loop.finish(build, NOW, degrade=lambda d: build(d, True))
        self.assertEqual((outcome['status'], len(client.posted)), ('failed', 1), 'other failures are never resent')
        accepted = Client(None)
        loop = Loop(accepted, 'radar', 'r1', lambda: NOW)
        loop.start()
        self.assertNotIn('degraded', loop.finish(build, NOW, degrade=lambda d: build(d, True)))

    def test_client_sends_the_task_only_where_copy_open_is_served(self):
        from engine.control_center import Client
        client = Client('gen1_' + 'x' * 43, 'http://127.0.0.1:9', loopback_for_tests=True)
        client.capabilities = lambda: {'schema_versions': ['1.0.0', ENGAGE_VERSION], 'features': {'copy_open': False}}
        with self.assertRaisesRegex(ProtocolError, 'copy_open_unsupported'):
            client.confirm_version(ENGAGE_VERSION, 'copy_open')
        client.capabilities = lambda: {'schema_versions': ['1.0.0', '1.13.0'], 'features': {'copy_open': True}}
        with self.assertRaisesRegex(ProtocolError, 'schema_version_unsupported'):
            client.confirm_version(ENGAGE_VERSION, 'copy_open')
        client.capabilities = lambda: {'schema_versions': [ENGAGE_VERSION], 'features': {'copy_open': True}}
        self.assertEqual(client.confirm_version(ENGAGE_VERSION, 'copy_open'), ENGAGE_VERSION)


if __name__ == '__main__':
    unittest.main()


class ExactTargets(unittest.TestCase):
    """W2.8: each tap opens exactly the post or profile to engage with (Krish, 2026-10-28)."""

    def test_each_queue_platform_opens_its_exact_post_or_profile(self):
        from engine.engage import target_kind
        good = {('x', 'https://x.com/synthetic_one/status/1850000000000000001'): 'post',
                ('x', 'https://twitter.com/synthetic_one'): 'profile',
                ('tiktok', 'https://www.tiktok.com/@synthetic.one/video/7430000000000000001'): 'post',
                ('tiktok', 'https://www.tiktok.com/@synthetic.one'): 'profile',
                ('instagram', 'https://www.instagram.com/reel/SYNTHabc12/'): 'post',
                ('instagram', 'https://www.instagram.com/synthetic.one/'): 'profile',
                ('youtube', 'https://www.youtube.com/watch?v=synthetic'): 'page'}
        for (platform, url), kind in good.items():
            self.assertEqual(target_kind(platform, url), kind, url)
        bad = [('x', 'https://x.com/home'), ('x', 'https://x.com/search?q=ai'), ('x', 'https://t.co/abc123'),
               ('x', 'http://x.com/synthetic_one/status/1850000000000000001'),
               ('tiktok', 'https://www.tiktok.com/foryou'), ('tiktok', 'https://vm.tiktok.com/ZMabc/'),
               ('instagram', 'https://www.instagram.com/explore/'), ('instagram', 'https://www.instagram.com/'),
               ('x', 'https://x.com.evil.example/synthetic_one/status/1850000000000000001')]
        for platform, url in bad:
            self.assertIsNone(target_kind(platform, url), url)

    def test_a_tap_that_does_not_open_its_exact_target_is_held_by_name(self):
        result = report(3, url='https://x.com/home?n={}')
        self.assertEqual(result['proposals'], [])
        details = ' '.join(h['detail'] for h in result['holds'])
        self.assertIn('exact post or profile', details)

    def test_a_linkedin_tap_is_never_queued(self):
        # Ruling (Krish, 2026-11-13): growth-mindmake owns his personal LinkedIn, replies included. The queue is
        # X, TikTok and Instagram; a LinkedIn tap, however exact its page, is refused by its owner's reason.
        from engine import engage, owners
        self.assertEqual(engage.QUEUE_PLATFORMS, ('x', 'tiktok', 'instagram'))
        for url in ('https://www.linkedin.com/feed/update/urn:li:activity:7250000000000000001/',
                    'https://www.linkedin.com/in/synthetic-one/'):
            self.assertEqual(engage.tap_errors('linkedin', url, 'A useful reply.'), [owners.refusal('linkedin')])
        self.assertEqual(engage.tap_errors('x', 'https://x.com/synthetic_one', 'See https://example.com'), [])
        # A LinkedIn page is LinkedIn's whatever label the tap carries: the page it opens decides.
        pages = ('https://www.linkedin.com/feed/update/urn:li:activity:7250000000000000001/',
                 'https://linkedin.com/posts/synthetic-one_activity-7250000000000000002',
                 'https://uk.linkedin.com/in/synthetic-one', 'https://lnkd.in/synthetic', 'https://LNKD.IN/synthetic')
        for label in ('threads', 'youtube', 'facebook', 'substack', 'notes', 'reddit', 'x', 'tiktok', 'instagram'):
            for url in pages:
                self.assertEqual(engage.tap_errors(label, url, 'A useful reply.'), [owners.refusal('linkedin')],
                                 label + ' ' + url)
        for url in ('https://notlinkedin.com/p/1', 'https://linkedin.com.example.org/p/1', 'https://www.threads.net/@a/post/1'):
            self.assertEqual(engage.tap_errors('threads', url, 'A useful reply.'), [], url)
        mislabelled = report(3, url='https://www.linkedin.com/feed/update/urn:li:activity:72500000000000{}/',
                             platform='threads')
        self.assertEqual(mislabelled['proposals'], [], 'a mislabelled LinkedIn tap never reaches his list')
        held = [h for h in mislabelled['holds'] if "growth-mindmake's" in h['detail']]
        self.assertEqual(sorted(h['detail'].split(':')[0] for h in held), ['radar-0', 'radar-1', 'radar-2'])
        envelope, queue = radar(3, url='https://lnkd.in/synthetic{}', platform='threads')
        plain = workspace_report('radar', 'makeyourmindup:2026-10-29:radar', NOW, [envelope], queue, rev='fixture',
                                 root=ROOT, gap=GAP, plain_taps=True)[0]
        self.assertEqual(plain['proposals'], [], 'nor as the plain ask a Control Center without the task gets')
        result = report(4, url='https://www.linkedin.com/feed/update/urn:li:activity:72500000000000{}/',
                        platform='linkedin')
        self.assertEqual(result['proposals'], [], 'no tap, no plain ask, nothing on his list')
        held = [h for h in result['holds'] if "growth-mindmake's" in h['detail']]
        self.assertEqual(sorted(h['detail'].split(':')[0] for h in held), ['radar-0', 'radar-1', 'radar-2', 'radar-3'])
        # Mixed with X work, only the X taps go.
        envelope, queue = radar(2)
        more, extra = radar(2, url='https://www.linkedin.com/in/synthetic-{}/', platform='linkedin')
        for item, meta in zip(more['pack']['items'], more['metadata']):
            meta['item_id'] = 'li-' + meta['item_id']
            envelope['pack']['items'].append(item)
            envelope['metadata'].append(meta)
            queue['items'].append({'item_id': meta['item_id']})
        mixed = workspace_report('radar', 'makeyourmindup:2026-10-29:radar', NOW, [envelope], queue, rev='fixture',
                                 root=ROOT, gap=GAP)[0]
        taps = copy_open(mixed['proposals'][0])['taps']
        self.assertEqual(len(taps), 2)
        self.assertTrue(all(t['url'].startswith('https://x.com/') for t in taps))

    def test_a_tap_labelled_linkedin_is_refused_by_its_label_whatever_page_it_opens(self):
        # The label alone decides when the page is not LinkedIn's: R125 names tap_errors as the label's wall too.
        from engine import engage, owners
        for label in ('linkedin', 'LinkedIn', 'linkedin-comment'):
            self.assertEqual(engage.tap_errors(label, 'https://x.com/synthetic_one/status/1', 'A useful reply.'),
                             [owners.refusal('linkedin')], label)

    def test_a_linkedin_page_in_any_spelling_a_browser_reads_is_refused(self):
        # Control Center reads a tap's page as a browser does, so a host percent-encoded, in full-width letters,
        # with backslashes, a user name, a port, a trailing dot, ideographic dots or invisible format characters
        # (a soft hyphen, a zero-width space, a word joiner, a byte order mark, raw or percent-encoded) is still
        # linkedin.com.
        from engine import engage, owners
        pages = ('https://www.linked%69n.com/feed/update/urn:li:activity:7300000000000000000',
                 'https://%6C%6E%6B%64.in/synthetic',
                 'https://www.ｌｉｎｋｅｄｉｎ.com/feed/update/urn:li:activity:1',
                 'https://WWW.ＬＩＮＫＥＤＩＮ.COM/in/synthetic-one',
                 'https://www.linkedin.com\\feed\\update\\urn:li:activity:7300000000000000000',
                 'https://someone:secret@www.linkedin.com:443/in/synthetic-one',
                 'https://someone@linkedin.com/in/synthetic-one', 'https://u:p@lnkd.in/synthetic',
                 'https://www.linkedin.com./in/synthetic-one', 'https://www。linkedin。com/in/synthetic-one',
                 'https://www．linkedin．com/in/synthetic-one', 'https://www.linkedin%2ecom/in/synthetic-one',
                 'https://www.linked­in.com/feed/update/urn:li:activity:1',
                 'https://www.linked%C2%ADin.com/feed/update/urn:li:activity:1',
                 'https://www.linked​in.com/in/synthetic-one', 'https://www.linked%E2%80%8Bin.com/in/synthetic-one',
                 'https://www.linked⁠in.com/in/synthetic-one', 'https://www.linked%E2%81%A0in.com/in/synthetic-one',
                 'https://www.linked﻿in.com/in/synthetic-one', 'https://www.linked%EF%BB%BFin.com/in/synthetic-one',
                 'https://ln​kd.in/synthetic', 'https://ln%C2%ADkd.in/synthetic')
        for page in pages:
            self.assertEqual(owners.url_channel(page), 'linkedin', page)
            for label in ('threads', 'youtube', 'x'):
                self.assertEqual(engage.tap_errors(label, page, 'A useful reply.'), [owners.refusal('linkedin')],
                                 label + ' ' + page)
        # Look-alikes that are not LinkedIn still pass the owner check (and meet the platform's own rule).
        for page in ('https://linkedin.com.example.org/p/1', 'https://notlinkedin.com/p/1', 'https://linkedin.co/p/1',
                     'https://lnkd.in.example.org/p/1', 'https://xlnkd.in/p/1', 'https://www.linkedin.com@example.org/p/1',
                     'https://example.org/https://www.linkedin.com/in/synthetic-one'):
            self.assertIsNone(owners.url_channel(page), page)
            self.assertEqual(engage.tap_errors('threads', page, 'A useful reply.'), [], page)
        self.assertEqual(engage.tap_errors('x', 'https://x.com/synthetic_one/status/1', 'A useful reply.'), [])
        # A backslash page on X, or one with a port that is not a number, is not an exact page, and never an error a
        # run cannot read: tap_errors names it rather than raising.
        self.assertTrue(engage.tap_errors('x', 'https://x.com\\synthetic_one\\status\\1', 'A useful reply.'))
        for page in ('https://x.com:abc/synthetic_one/status/1', 'https://x.com:99999/synthetic_one/status/1'):
            self.assertEqual(engage.tap_errors('x', page, 'A useful reply.'),
                             ['a x tap must open the exact post or profile, not a feed, search or short link'], page)

    def test_the_radar_may_still_use_a_linkedin_page_as_evidence(self):
        # Reading LinkedIn stays (R125): X taps whose source thread is a LinkedIn post still go, with that page as
        # their evidence, and nothing is held.
        page = 'https://www.linkedin.com/feed/update/urn:li:activity:7300000000000000000'
        envelope, queue = radar(2)
        envelope['evidence'][0]['url'] = page
        result = workspace_report('radar', 'makeyourmindup:2026-10-29:radar', NOW, [envelope], queue, rev='fixture',
                                  root=ROOT, gap=GAP)[0]
        [task] = result['proposals']
        self.assertEqual(len(copy_open(task)['taps']), 2)
        self.assertIn(page, [e['url'] for e in task['evidence']])
        self.assertFalse([h for h in result['holds'] if "growth-mindmake's" in str(h.get('detail'))])
