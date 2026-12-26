"""The one subscribe route (audit 2026-11-14, I-09): specs/subscribe-route.json is the shape every repository
builds a subscribe link from, so the code that builds and checks links here must equal it. Offline only."""
import json
from pathlib import Path
import re
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit

from engine import intensity, route, subscribe_gate
from engine.buffer_channels import BUFFER_CHANNEL_ID
from engine.run import ga4

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / 'specs' / 'subscribe-route.json').read_text(encoding='utf-8'))


def live_root(tmp):
    """A root whose intensity.json has the counted route live: the switch on, everything else as it stands."""
    value = json.loads((ROOT / 'intensity.json').read_text(encoding='utf-8'))
    value['conversion']['counted_route_live'] = True
    (Path(tmp) / 'intensity.json').write_text(json.dumps(value), encoding='utf-8')
    return Path(tmp)


class SubscribeRouteSpecTests(unittest.TestCase):
    def test_the_spec_names_its_schema(self):
        self.assertEqual(SPEC['schema'], 'mymu-subscribe-route/2')

    WALK = ('followed', 'subscribed', 'welcomed', 'unsubscribed', 'counted')

    def walked(self, results):
        """True when one line is a dated, full pass on every counted channel (docs/SUBSCRIBE-ROUTE-TEST.md)."""
        return any(re.match(r'^20\d\d-\d\d-\d\d$', str(r.get('on'))) and r.get('device')
                   and set(r.get('passed') or []) == set(self.WALK) and set(r.get('channels') or []) == set(SPEC['from'])
                   for r in results)

    def test_the_counted_link_cannot_go_live_before_somebody_has_walked_it(self):
        proof = json.loads((ROOT / 'specs' / 'subscribe-route-proof.json').read_text(encoding='utf-8'))['results']
        live = SPEC['live'] or intensity.bounds()['conversion']['counted_route_live']
        self.assertTrue(not live or self.walked(proof), 'walk docs/SUBSCRIBE-ROUTE-TEST.md before switching it on')
        full = {'on': '2027-01-05', 'device': 'synthetic phone, signed out', 'passed': list(self.WALK),
                'channels': list(SPEC['from'])}
        self.assertTrue(self.walked([full]))
        for change in ({'on': None}, {'device': ''}, {'passed': list(self.WALK)[:-1]}, {'channels': ['instagram']}):
            self.assertFalse(self.walked([dict(full, **change)]), change)
        self.assertNotIn('@', json.dumps(proof), 'never an address in a public repository')

    def test_the_walk_uses_the_link_the_code_would_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            link = route.subscribe_url('instagram', 'route-test-ig', root=live_root(tmp), src='route-test')
        self.assertIn('`' + link + '`', (ROOT / 'docs' / 'SUBSCRIBE-ROUTE-TEST.md').read_text(encoding='utf-8'))

    def test_the_counted_page_tags_and_pattern_equal_the_code(self):
        conversion = intensity.bounds()['conversion']
        self.assertEqual(SPEC['page'], conversion['subscribe_url'])
        self.assertEqual(SPEC['page'], 'https://makeyourmindup.ai/go/subscribe')
        self.assertEqual(urlsplit(SPEC['page']).hostname, ga4.OWN_HOST)
        self.assertIn(ga4.OWN_HOST, SPEC['hosts'])
        self.assertEqual(tuple(SPEC['hosts']), intensity.COUNTED_HOSTS)
        self.assertEqual(tuple(SPEC['hosts']), ga4.OWN_HOSTS)
        self.assertEqual(urlsplit(SPEC['page']).path, ga4.GO_PATH)
        self.assertEqual(tuple(SPEC['post_tags']), intensity.POST_TAGS)
        self.assertEqual(tuple(SPEC['post_tags']), route.TAGS)
        self.assertEqual(tuple(SPEC['post_tags']), ga4.COUNTED_TAGS)
        self.assertEqual(tuple(SPEC['profile_tags']), intensity.PROFILE_TAGS)
        self.assertEqual(SPEC['profile_link'], {'src': route.PROFILE_SRC})
        self.assertEqual(SPEC['profile_link_channels'], conversion['profile_link_channels'])
        self.assertEqual(SPEC['utm_content_pattern'], route.CONTENT.pattern)
        self.assertEqual(SPEC['src_pattern'], route.SRC.pattern)
        self.assertEqual(SPEC['src_pattern'], intensity.SRC.pattern)
        self.assertEqual(SPEC['live'], conversion['counted_route_live'])

    def test_the_from_values_equal_the_code_and_name_pinned_channels(self):
        self.assertEqual(SPEC['from'], route.FROM)
        self.assertEqual(ga4.CHANNEL_BY_FROM, {code: channel for channel, code in SPEC['from'].items()})
        self.assertTrue(set(SPEC['from']) <= set(BUFFER_CHANNEL_ID))
        self.assertEqual(len(set(SPEC['from'].values())), len(SPEC['from']))
        # The channels with no from value have no counted link: threads and x stay on legacy.
        self.assertEqual(set(BUFFER_CHANNEL_ID) - set(SPEC['from']), {'threads', 'x'})

    def test_the_link_fields_equal_the_code(self):
        self.assertEqual(SPEC['link_field'], route.LINK_FIELD)
        self.assertEqual(set(SPEC['link_field']), set(BUFFER_CHANNEL_ID))
        self.assertEqual((SPEC['link_field']['facebook'], SPEC['link_field']['substack-notes'],
                          SPEC['link_field']['youtube'], SPEC['link_field']['instagram']),
                         ('firstComment', 'linkAttachment', 'description', 'profile_or_keyword'))

    def test_the_legacy_block_equals_the_code(self):
        legacy = SPEC['legacy']
        conversion = intensity.bounds()['conversion']
        self.assertEqual(legacy['page'], conversion['legacy_subscribe_url'])
        self.assertEqual(urlsplit(legacy['page']).hostname, ga4.LEGACY_HOST)
        self.assertEqual((legacy['medium'], legacy['campaign']), (route.MEDIUM, route.CAMPAIGN))
        self.assertEqual(tuple(legacy['post_tags']), intensity.LEGACY_POST_TAGS)
        self.assertEqual(tuple(legacy['post_tags']), route.UTMS)
        self.assertEqual(tuple(legacy['post_tags']), ga4.UTMS)
        self.assertEqual(tuple(legacy['profile_tags']), intensity.LEGACY_PROFILE_TAGS)

    def test_the_sources_equal_the_gate_and_the_pinned_channels(self):
        self.assertEqual(set(SPEC['sources']), set(BUFFER_CHANNEL_ID))
        for channel, names in SPEC['sources'].items():
            self.assertEqual(set(names), {channel, subscribe_gate.SERVICE.get(channel, channel)}, channel)

    def test_the_counted_route_is_off_until_the_switch_is_on(self):
        # Off: every link is built on the legacy page, exactly as before schema 2.
        self.assertFalse(SPEC['live'])
        self.assertFalse(intensity.bounds()['conversion']['counted_route_live'])
        for channel in SPEC['sources']:
            self.assertFalse(route.counted(channel))
            self.assertTrue(route.subscribe_url(channel, 'slot-1').startswith(SPEC['legacy']['page'] + '?'))

    def test_a_link_built_from_the_spec_is_the_link_the_code_builds_and_passes_the_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = live_root(tmp)
            for channel in SPEC['sources']:
                content = 'slot-2026-11-14-' + channel
                if channel in SPEC['from']:
                    built = SPEC['page'] + '?' + '&'.join(t + '=' + v for t, v in zip(
                        SPEC['post_tags'], (SPEC['from'][channel], content, content)))
                    self.assertTrue(route.counted(channel, root))
                else:
                    legacy = SPEC['legacy']
                    built = legacy['page'] + '?' + '&'.join(t + '=' + v for t, v in zip(
                        legacy['post_tags'], (channel, legacy['medium'], legacy['campaign'], content)))
                    self.assertFalse(route.counted(channel, root))
                self.assertEqual(built, route.subscribe_url(channel, content, root=root))
                self.assertRegex(content, SPEC['utm_content_pattern'])
                found, why = subscribe_gate._tagged(built, channel, root)
                self.assertEqual((found, why), (built, []), channel)
                self.assertEqual(subscribe_gate.credited_source(built, root), channel)
                got = ga4.own_links(built)[0]
                self.assertEqual((got['tracked'], got['utm_content'], got['credited_source']),
                                 (True, content, channel), channel)

    def test_a_board_items_link_is_the_form_the_plan_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = live_root(tmp)
            url = route.item_url('engine:2026-12-14:x', 'instagram', root)
            self.assertEqual(url, 'https://makeyourmindup.ai/go/subscribe?from=ig&src=engine-2026-12-14-x'
                                  '&utm_content=engine-2026-12-14-x-instagram')
            query = {k: v[0] for k, v in parse_qs(urlsplit(url).query).items()}
            self.assertRegex(query['src'], SPEC['src_pattern'])
            self.assertRegex(query['utm_content'], SPEC['utm_content_pattern'])
            self.assertEqual(intensity.subscribe_errors({'url': url, 'placement': 'in_post'}, 'instagram', url,
                                                        None, 5, root), [])

    def test_the_legacy_route_stays_credited_when_the_counted_one_is_live(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = live_root(tmp)
            for channel in SPEC['sources']:
                legacy = route.subscribe_url(channel, 'slot-old')  # built with the switch off
                self.assertEqual(subscribe_gate._tagged('Old draft: ' + legacy, channel, root)[1], [], channel)

    def test_a_counted_link_on_the_wrong_channel_or_with_a_bad_src_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = live_root(tmp)
            ig = route.subscribe_url('instagram', 'slot-1', root=root)
            found, why = subscribe_gate._tagged(ig, 'facebook', root)
            self.assertIsNone(found)
            self.assertTrue(why and 'from=ig does not name the channel facebook' in why[0], why)
            threads = SPEC['page'] + '?from=ig&src=slot-1&utm_content=slot-1'
            why = subscribe_gate._tagged(threads, 'threads', root)[1]
            self.assertTrue(why and 'legacy route' in why[0], why)
            for bad in ('?from=ig&src=Has_Underscore&utm_content=slot-1', '?from=ig&src=' + 'a' * 33 + '&utm_content=s',
                        '?from=ig&utm_content=slot-1', '?from=ig&src=slot-1'):
                self.assertTrue(intensity.subscribe_errors({'url': SPEC['page'] + bad, 'placement': 'in_post'},
                                                           'instagram', SPEC['page'] + bad, None, 5, root), bad)
            self.assertFalse(ga4.own_links(SPEC['page'] + '?from=ig&src=slot-1')[0]['tracked'])
            # The cover's other pages are no subscribe route and no own link.
            self.assertEqual(ga4.own_links('https://makeyourmindup.ai/q?from=ig'), [])

    def test_a_counted_link_on_either_host_is_credited(self):
        # Defect 2 of the 8 Dec review: the cover's canonical host is www, the page is built on the bare host.
        with tempfile.TemporaryDirectory() as tmp:
            root = live_root(tmp)
            for host in SPEC['hosts']:
                url = 'https://' + host + '/go/subscribe?from=ig&src=slot-1&utm_content=slot-1'
                self.assertEqual(intensity.page_of(url, root), 'counted', host)
                self.assertEqual(intensity.subscribe_errors({'url': url, 'placement': 'in_post'}, 'instagram', url,
                                                            None, 5, root), [], host)
                self.assertEqual(subscribe_gate._tagged(url, 'instagram', root)[1], [], host)
                [link] = ga4.own_links(url)
                self.assertEqual((link['tracked'], link['credited_source'], link['utm_content']),
                                 (True, 'instagram', 'slot-1'), host)
                article = route.dm_article_url('https://' + host + '/p/test', 'instagram', 'dmb-1209', root)
                self.assertEqual(article, 'https://' + host + '/p/test?from=ig&src=dmb-1209')
            for other in ('https://evil.makeyourmindup.ai.example/go/subscribe?from=ig&src=s&utm_content=s',
                          'https://app.makeyourmindup.ai/go/subscribe?from=ig&src=s&utm_content=s'):
                self.assertIsNone(intensity.page_of(other, root), other)
                self.assertEqual(ga4.own_links(other), [], other)
            with self.assertRaises(ValueError):
                route.dm_article_url('https://app.makeyourmindup.ai/p/test', 'instagram', 'dmb-1209', root)
            # The legacy page keeps its one host.
            self.assertIsNone(intensity.page_of('https://www.home.makeyourmindup.ai/subscribe?utm_source=x', root))

    def test_a_routeless_post_is_told_the_route_its_channel_is_on(self):
        call = {'channelId': BUFFER_CHANNEL_ID['facebook'], 'text': 'TEST FIXTURE ONLY. No route.'}
        off = subscribe_gate.errors('create_post', call, 5)
        self.assertIn(SPEC['legacy']['page'] + '?utm_source=facebook', off[0])
        with tempfile.TemporaryDirectory() as tmp:
            on = subscribe_gate.errors('create_post', call, 5, live_root(tmp), posts={})
            self.assertIn(SPEC['page'] + '?from=fb&src=<post key>', on[0])

    def test_the_approved_profile_links_follow_the_legacy_block(self):
        legacy = SPEC['legacy']
        table = (ROOT / 'jobs' / 'channel-audit.md').read_text(encoding='utf-8')
        links = re.findall(r'`(' + re.escape(legacy['page']) + r'\?[^`]+)`', table)
        self.assertTrue(links)
        for link in links:
            query = {k: v[0] for k, v in parse_qs(urlsplit(link).query).items()}
            self.assertTrue(all(query.get(t) for t in legacy['profile_tags']), link)
            for key, value in legacy['profile_link'].items():
                self.assertEqual(query.get(key), value, link)

    def test_a_counted_profile_link_carries_from_and_src_bio(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = live_root(tmp)
            self.assertEqual(route.profile_url('instagram', root), SPEC['page'] + '?from=ig&src=bio')
            self.assertEqual(route.profile_url('instagram'),
                             SPEC['legacy']['page'] + '?utm_source=instagram&utm_medium=social&utm_content=bio')
            self.assertEqual(intensity.subscribe_errors(
                {'url': route.profile_url('instagram', root), 'placement': 'profile_link'}, 'instagram',
                'TEST FIXTURE ONLY. Brain Food, free every Saturday: link in bio.', None, 5, root), [])

    def test_a_board_items_utm_content_is_the_rule_the_spec_states(self):
        self.assertIn('engine-2026-11-09-gitbroke-threads', SPEC['utm_content_rule'])
        content = route.item_content('engine:2026-11-09:gitbroke', 'threads')
        self.assertEqual(content, 'engine-2026-11-09-gitbroke-threads')
        self.assertRegex(content, SPEC['utm_content_pattern'])


class SrcAndLinkFieldTests(unittest.TestCase):
    def test_src_of_is_a_post_key_the_counter_takes_at_most_32(self):
        self.assertEqual(route.src_of('engine:2026-12-14:x'), 'engine-2026-12-14-x')
        self.assertEqual(route.src_of('  Slot_7 / Mon '), 'slot-7-mon')
        long_key = 'engine:2026-12-14:a-very-long-board-item-name-indeed'
        got = route.src_of(long_key)
        self.assertEqual(len(got), 32)
        self.assertRegex(got, SPEC['src_pattern'])
        self.assertTrue(got.startswith('engine-2026-12-14-a-ver'))
        self.assertNotEqual(got, route.src_of(long_key + '-two'))
        self.assertEqual(got, route.src_of(long_key))
        self.assertEqual(route.src_of('a' * 32), 'a' * 32)
        self.assertEqual(len(route.src_of('a' * 33)), 32)
        for bad in ('', '---', ':::'):
            with self.assertRaises(ValueError):
                route.src_of(bad)

    def test_link_field_names_the_field_and_the_link(self):
        item = 'engine:2026-12-14:x'
        with tempfile.TemporaryDirectory() as tmp:
            root = live_root(tmp)
            want = {
                'facebook': ('firstComment', False, route.item_url(item, 'facebook', root)),
                'substack-notes': ('linkAttachment', False, route.item_url(item, 'substack-notes', root)),
                'youtube': ('description', True, route.item_url(item, 'youtube', root)),
                'instagram': ('profile_or_keyword', False, SPEC['page'] + '?from=ig&src=bio'),
                'tiktok': ('profile', False, SPEC['page'] + '?from=tt&src=bio'),
                'threads': ('text', True, route.item_url(item, 'threads', root)),
                'x': ('text', True, route.item_url(item, 'x', root)),
            }
            for channel, (field, in_words, url) in want.items():
                got = route.link_field(channel, item, root)
                self.assertEqual(got, {'channel': channel, 'field': field, 'url': url, 'in_words': in_words}, channel)
            self.assertTrue(route.link_field('facebook', item, root)['url'].startswith(
                SPEC['page'] + '?from=fb&src=engine-2026-12-14-x&utm_content=engine-2026-12-14-x-facebook'))
            self.assertTrue(route.link_field('x', item, root)['url'].startswith(SPEC['legacy']['page'] + '?'))
        # Off: the same fields, every link on legacy.
        self.assertTrue(route.link_field('youtube', item)['url'].startswith(SPEC['legacy']['page'] + '?'))
        with self.assertRaises(ValueError):
            route.link_field('linkedin', item)
        with self.assertRaises(ValueError):
            route.link_field('instagram', ':::')


# The weekly edition's own links (Krish, 2026-11-25: one email a week, Saturday 08:00 New York). The block is the one
# content-engine and growth agreed, byte for byte; content-engine vendors this file with its sha256.
EDITION = {
    'utm_source': 'newsletter',
    'utm_medium': 'email',
    'utm_campaign': 'weekly',
    'utm_content_pattern': '^edition-[0-9]{4}-[0-9]{2}-[0-9]{2}-[a-z0-9-]{1,40}$',
    'places': ['forward', 'subscribe', 'piece-mon', 'piece-wed', 'piece-fri', 'video-mon', 'video-wed', 'video-fri',
               'note'],
    'rule': "Every link in the weekly edition carries all four tags; utm_content is edition-<the Saturday, "
            "YYYY-MM-DD>-<place>. A subscribe link goes to the one page; a piece link goes to the piece's own "
            "address with the same four tags.",
}
SATURDAY = '2026-11-14'
PIECE = 'https://home.makeyourmindup.ai/p/synthetic-piece'


class EditionRouteTests(unittest.TestCase):
    def test_the_edition_block_is_the_agreed_one_and_every_older_key_stands(self):
        self.assertEqual(SPEC['edition'], EDITION)
        self.assertEqual(list(SPEC['edition']), list(EDITION))
        self.assertEqual(list(SPEC), ['schema', 'note', 'live', 'page', 'hosts', 'hosts_rule', 'post_tags', 'profile_tags', 'profile_link',
                                      'profile_link_channels', 'from', 'from_rule', 'src_pattern', 'src_rule',
                                      'utm_content_pattern', 'utm_content_rule', 'link_field', 'link_field_rule',
                                      'sources', 'sources_rule', 'content_of', 'legacy', 'edition'])
        self.assertEqual(SPEC['schema'], 'mymu-subscribe-route/2')
        # newsletter is the edition's source, never a social one: the social sources stay the pinned channels.
        self.assertNotIn('newsletter', SPEC['sources'])
        self.assertFalse(any('newsletter' in names for names in SPEC['sources'].values()))
        self.assertEqual(set(SPEC['sources']), set(BUFFER_CHANNEL_ID))

    def test_the_edition_tags_equal_the_code(self):
        edition = SPEC['edition']
        self.assertEqual((edition['utm_source'], edition['utm_medium'], edition['utm_campaign']),
                         (route.EDITION_SOURCE, route.EDITION_MEDIUM, route.EDITION_CAMPAIGN))
        self.assertEqual(edition['utm_content_pattern'], route.EDITION_CONTENT.pattern)
        self.assertEqual(tuple(edition['places']), route.EDITION_PLACES)
        self.assertEqual(set(route.EDITION_PAGE_PLACES) | set(route.EDITION_TARGET_PLACES) | {'note'},
                         set(route.EDITION_PLACES))
        self.assertEqual(tuple((k, edition[k]) for k in ('utm_source', 'utm_medium', 'utm_campaign')),
                         ga4.EDITION_TAGS)
        self.assertEqual(edition['utm_content_pattern'], ga4.EDITION_CONTENT.pattern)
        self.assertEqual(edition['utm_source'], ga4.EDITION_SOURCE)

    def test_an_edition_link_built_from_the_spec_is_the_link_the_code_builds(self):
        edition = SPEC['edition']
        for place in edition['places']:
            content = 'edition-' + SATURDAY + '-' + place
            self.assertRegex(content, edition['utm_content_pattern'])
            self.assertEqual(route.edition_content(SATURDAY, place), content)
            tags = '&'.join(t + '=' + v for t, v in zip(SPEC['legacy']['post_tags'], (
                edition['utm_source'], edition['utm_medium'], edition['utm_campaign'], content)))
            target = PIECE if place in route.EDITION_TARGET_PLACES else None
            built = (target or SPEC['legacy']['page']) + '?' + tags
            self.assertEqual(route.edition_url(SATURDAY, place, target), built)
            self.assertEqual(route.edition_tags(built), {'source': 'newsletter', 'content': content,
                                                         'edition_date': SATURDAY, 'place': place})

    def test_an_edition_link_is_credited_to_newsletter_by_the_gate_and_ga4(self):
        link = route.edition_url(SATURDAY, 'forward')
        self.assertEqual(subscribe_gate.credited_source(link), 'newsletter')
        found = ga4.own_links('Pass it on: ' + link)
        self.assertEqual([(x['tracked'], x['edition'], x['credited_source'], x['utm_content']) for x in found],
                         [(True, True, 'newsletter', 'edition-' + SATURDAY + '-forward')])
        piece = ga4.own_links(route.edition_url(SATURDAY, 'piece-wed', PIECE))[0]
        self.assertEqual((piece['edition'], piece['credited_source']), (True, 'newsletter'))
        # A social link keeps its own channel, through the gate and through GA4, exactly as before.
        for channel in SPEC['sources']:
            social = route.subscribe_url(channel, 'slot-2026-11-14-' + channel)
            self.assertEqual(subscribe_gate.credited_source(social), channel)
            self.assertIsNone(route.edition_tags(social))
            got = ga4.own_links(social)[0]
            self.assertEqual((got['edition'], got['credited_source']), (False, channel))

    def test_an_edition_link_never_stands_in_for_a_channels_own_link(self):
        link = route.edition_url(SATURDAY, 'note')
        found, why = subscribe_gate._tagged('Read the week: ' + link, 'substack-notes', intensity.ROOT)
        self.assertIsNone(found)
        self.assertTrue(why and 'credited to newsletter' in why[0], why)
        both = 'Read the week: ' + link + ' Subscribe: ' + route.subscribe_url('substack-notes', 'slot-1')
        self.assertEqual(subscribe_gate._tagged(both, 'substack-notes', intensity.ROOT)[1], [])

    def test_a_link_the_spec_does_not_describe_is_never_built_or_credited(self):
        bad = (
            (('2026-11-13', 'forward', None), 'Saturday'),
            (('2026-11-31', 'forward', None), 'real date'),
            (('14/11/2026', 'forward', None), 'YYYY-MM-DD'),
            ((SATURDAY, 'footer', None), 'edition places'),
            ((SATURDAY, 'piece-mon', None), 'own address'),
            ((SATURDAY, 'forward', PIECE), 'one subscribe page'),
            ((SATURDAY, 'piece-mon', 'http://home.makeyourmindup.ai/p/x'), 'own https address'),
            ((SATURDAY, 'piece-mon', 'https://example.com/p/x'), 'own https address'),
            ((SATURDAY, 'piece-mon', 'https://home.makeyourmindup.ai/'), 'own https address'),
            ((SATURDAY, 'piece-mon', PIECE + '?utm_source=x'), 'utm_ tag'),
        )
        for args, message in bad:
            with self.assertRaisesRegex(ValueError, message, msg=str(args)):
                route.edition_url(*args)
        self.assertEqual(route.edition_url(SATURDAY, 'piece-mon', PIECE + '?r=1#top'),
                         PIECE + '?r=1&utm_source=newsletter&utm_medium=email&utm_campaign=weekly'
                         '&utm_content=edition-' + SATURDAY + '-piece-mon#top')
        good = route.edition_url(SATURDAY, 'subscribe')
        for wrong in (good.replace('utm_medium=email', 'utm_medium=social'),
                      good.replace('utm_campaign=weekly', 'utm_campaign=growth'),
                      good.replace('edition-' + SATURDAY, 'issue-' + SATURDAY),
                      good.replace('home.makeyourmindup.ai', 'example.com')):
            self.assertIsNone(route.edition_tags(wrong), wrong)
            self.assertFalse(any(x['edition'] for x in ga4.own_links(wrong)), wrong)
