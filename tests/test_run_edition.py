"""Brain Food readiness (`growth.py run edition readiness`, jobs/edition.md "Readiness") on synthetic fixtures.

Every date, hash, page and line here is invented. Nothing reaches Substack, the board or Control Center.
"""
import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from engine.run import edition as e
from engine.run.board_tick import BoardError
from engine.run.invariants import check_lanes, load_lanes, read

ROOT = Path(__file__).resolve().parents[1]
SAT = e.dt.date(2026, 12, 12)
NOW = '2026-12-11T20:00:00Z'  # the Friday before, afternoon in New York
LINE = '- **Substack branding is finished:** Krish, 2026-12-10: "synthetic words for the fixture"'
REBRAND = '# v5\n\n## 4. Who\n\n- something\n\n## 5. The Saturday edition\n\n- **Nothing sends** yet.\n{line}\n\n## 6. Site\n'
PACKAGE = json.dumps({'schema': 'content-engine-edition/2', 'edition_date': '2026-12-12', 'subject': 'Brain Food: x'},
                     sort_keys=True).encode('utf-8')
SHA = hashlib.sha256(PACKAGE).hexdigest()


def banner(**over):
    row = {'schema': 'edition-banner-read/1', 'read_at': '2026-12-11T09:00:00-05:00',
           'page': 'https://home.makeyourmindup.ai/publish/settings', 'header_is_live_masthead': True,
           'compared_with': 'synthetic Library masthead'}
    row.update(over)
    return row


def switched_on():
    """lanes.json and automations.json as the keep pull request leaves them: the three edition automations on."""
    lanes = {'automations': [
        {'name': 'Growth: edition draft', 'source': 'automations.json', 'jobs': ['jobs/edition.md'],
         'status': 'standing', 'successor': None},
        {'name': 'Growth: edition schedule', 'source': 'automations.json', 'jobs': ['jobs/edition-readiness.md'],
         'status': 'standing', 'successor': None},
        {'name': 'Growth: edition read-back', 'source': 'automations.json', 'jobs': [],
         'status': 'standing', 'successor': None}]}
    automations = {'automations': [{'name': n} for n in e.EDITION_AUTOMATIONS]}
    return lanes, automations


def off():
    lanes = {'automations': [{'name': "Worker job: the weekly edition's Substack step", 'source': 'worker',
                              'jobs': ['jobs/edition.md'], 'status': 'off-until-krish', 'successor': None}]}
    return lanes, {'automations': []}


def card(sha=SHA, state='waiting', approved=None):
    return {'sha256': sha, 'state': state, 'approved_sha256': approved}


def report(**over):
    lanes, automations = switched_on()
    args = dict(edition=SAT, now=NOW, rebrand_text=REBRAND.format(line=LINE), lanes=lanes, automations=automations,
                banner_record=banner(), package_bytes=PACKAGE, item=card(), record=None, item_error=None)
    args.update(over)
    return e.readiness(**args)


def status(result, check):
    return next((r['status'], r['code']) for r in result['checks'] if r['check'] == check)


class Readiness(unittest.TestCase):
    def test_four_of_four_only_when_every_precondition_holds(self):
        result = report()
        self.assertEqual((result['ready'], result['of'], result['all_ready']), (4, 4, True))
        self.assertEqual([r['check'] for r in result['checks']], list(e.CHECKS))
        self.assertTrue(all(r['status'] == 'ready' and r['code'] is None for r in result['checks']))
        self.assertIn(': 4 of 4', e.render(result))

    def test_missing_evidence_is_unknown_and_never_a_pass(self):
        result = report(banner_record=None, package_bytes=None, item=None, lanes=None)
        self.assertEqual(status(result, 'banner'), ('unknown', 'no_banner_read'))
        self.assertEqual(status(result, 'card'), ('unknown', 'no_package'))
        self.assertEqual(status(result, 'lanes'), ('unknown', 'no_lanes'))
        self.assertEqual(result['ready'], 1)
        self.assertFalse(result['all_ready'])
        self.assertIn('unknown, so not ready', e.render(result))
        self.assertIn('Nothing is scheduled below 4 of 4.', e.render(result))

    def test_the_banner_read_must_be_fresh_on_the_publication_and_say_live_look(self):
        self.assertEqual(status(report(banner_record='unreadable'), 'banner'), ('unknown', 'banner_read_unreadable'))
        self.assertEqual(status(report(banner_record=banner(schema='other/1')), 'banner'),
                         ('unknown', 'banner_read_unreadable'))
        self.assertEqual(status(report(banner_record=banner(read_at='2026-12-11T09:00:00')), 'banner'),
                         ('unknown', 'banner_read_unreadable'))
        # Eight days before 08:00 New York on the Saturday is stale; six is fresh.
        self.assertEqual(status(report(banner_record=banner(read_at='2026-12-04T08:00:00-05:00')), 'banner'),
                         ('unknown', 'banner_read_stale'))
        self.assertEqual(status(report(banner_record=banner(read_at='2026-12-06T08:00:00-05:00')), 'banner'),
                         ('ready', None))
        self.assertEqual(status(report(banner_record=banner(read_at='2026-12-12T07:00:00-05:00')), 'banner'),
                         ('unknown', 'banner_read_in_future'))
        for page in ('http://home.makeyourmindup.ai/publish/settings', 'https://elsewhere.example/settings', None):
            self.assertEqual(status(report(banner_record=banner(page=page)), 'banner'),
                             ('unknown', 'banner_read_wrong_page'))
        self.assertEqual(status(report(banner_record=banner(compared_with=' ')), 'banner'),
                         ('unknown', 'banner_not_compared'))
        for value in (False, None, 'yes'):
            self.assertEqual(status(report(banner_record=banner(header_is_live_masthead=value)), 'banner'),
                             ('not_ready', 'banner_not_live_look'))

    def test_the_branding_line_is_one_dated_line_in_his_words_inside_section_5(self):
        self.assertEqual(status(report(rebrand_text=None), 'branding_line'), ('not_ready', 'no_rebrand_doc'))
        self.assertEqual(status(report(rebrand_text='# no sections\n' + LINE), 'branding_line'),
                         ('not_ready', 'no_section_5'))
        self.assertEqual(status(report(rebrand_text=REBRAND.format(line='')), 'branding_line'),
                         ('not_ready', 'no_branding_line'))
        # The same line in another section does not count.
        moved = REBRAND.format(line='').replace('- something', LINE)
        self.assertEqual(status(report(rebrand_text=moved), 'branding_line'), ('not_ready', 'no_branding_line'))
        # Empty words, a paraphrase without quotes or another form never match.
        for line in ('- **Substack branding is finished:** Krish, 2026-12-10: ""',
                     '- **Substack branding is finished:** Krish, 2026-12-10: he said yes',
                     '- Substack branding is finished (Krish, 2026-12-10)'):
            self.assertEqual(status(report(rebrand_text=REBRAND.format(line=line)), 'branding_line'),
                             ('not_ready', 'no_branding_line'), line)
        self.assertEqual(status(report(rebrand_text=REBRAND.format(line=LINE + '\n' + LINE)), 'branding_line'),
                         ('not_ready', 'branding_line_twice'))
        bad = LINE.replace('2026-12-10', '2026-13-40')
        self.assertEqual(status(report(rebrand_text=REBRAND.format(line=bad)), 'branding_line'),
                         ('not_ready', 'branding_line_bad_date'))
        late = LINE.replace('2026-12-10', '2026-12-13')
        self.assertEqual(status(report(rebrand_text=REBRAND.format(line=late), now='2026-12-14T12:00:00Z'),
                                'branding_line'), ('not_ready', 'branding_line_future'))
        self.assertEqual(status(report(rebrand_text=REBRAND.format(line=LINE.replace('2026-12-10', '2026-12-12'))),
                                'branding_line'), ('not_ready', 'branding_line_future'))
        # The line shown as an example inside a fenced code block is not the line itself.
        fenced = REBRAND.format(line='```\n' + LINE + '\n```')
        self.assertEqual(status(report(rebrand_text=fenced), 'branding_line'), ('not_ready', 'no_branding_line'))
        after_fence = REBRAND.format(line='```\n- an example\n```\n' + LINE)
        self.assertEqual(status(report(rebrand_text=after_fence), 'branding_line'), ('ready', None))

    def test_the_real_rebrand_doc_has_a_section_5_and_the_line_form_is_documented(self):
        text = (ROOT / e.REBRAND).read_text(encoding='utf-8')
        self.assertIsNotNone(e.section_5(text))
        guide = (ROOT / 'jobs/edition.md').read_text(encoding='utf-8')
        self.assertIn('- **Substack branding is finished:** Krish, YYYY-MM-DD: "<his words>"', guide)
        self.assertTrue(e.BRANDING_LINE.match(
            '- **Substack branding is finished:** Krish, YYYY-MM-DD: "<his words>"'.replace('YYYY-MM-DD', '2026-12-10')))
        self.assertIn('edition-banner-read/1', guide)

    def test_the_lanes_check_is_off_until_the_three_automations_are_on(self):
        lanes, automations = off()
        self.assertEqual(status(report(lanes=lanes, automations=automations), 'lanes'),
                         ('not_ready', 'off_until_krish'))
        lanes, automations = switched_on()
        self.assertEqual(status(report(lanes=lanes, automations=automations), 'lanes'), ('ready', None))
        short = {'automations': automations['automations'][:2]}
        self.assertEqual(status(report(lanes=lanes, automations=short), 'lanes'),
                         ('not_ready', 'automations_incomplete'))
        self.assertEqual(status(report(lanes={'automations': []}, automations=automations), 'lanes'),
                         ('not_ready', 'no_edition_lane'))

    def test_the_lanes_check_reads_the_repository_as_it_stands(self):
        # This change leaves the edition switched off: the three automations come only in the pull request
        # labelled keep, which Krish merges. A file that switches it on here fails this test.
        lanes, automations = read(ROOT / 'lanes.json'), read(ROOT / 'automations.json')
        entry = next(a for a in lanes['automations'] if e.EDITION_JOB in a['jobs'])
        self.assertEqual(entry['status'], 'off-until-krish')
        result = e.lanes_check(lanes, automations)
        self.assertEqual((result['status'], result['code']), ('not_ready', 'off_until_krish'))
        names = {a['name'] for a in automations['automations']}
        self.assertFalse(names & set(e.EDITION_AUTOMATIONS))
        self.assertEqual(check_lanes(load_lanes(), read(ROOT / 'invariants' / 'authority.json')), [])

    def test_the_card_must_show_the_saved_package(self):
        other = 'f' * 64
        self.assertEqual(status(report(item=card(sha=other)), 'card'), ('not_ready', 'card_shows_another_package'))
        self.assertEqual(status(report(item=None), 'card'), ('unknown', 'card_unread'))
        self.assertEqual(status(report(item=None, item_error='board_unreachable'), 'card'),
                         ('unknown', 'board_unreachable'))
        for item in ({'sha256': 'not-a-hash'}, ['list'], {'state': 'waiting'}):
            self.assertEqual(status(report(item=item), 'card'), ('unknown', 'card_unreadable'), item)
        self.assertEqual(status(report(item=dict(card(), edition_date='2026-12-05')), 'card'),
                         ('not_ready', 'card_wrong_date'))
        self.assertEqual(status(report(package_bytes=b'not json'), 'card'), ('unknown', 'package_unreadable'))
        wrong = json.dumps({'schema': 'content-engine-edition/1', 'edition_date': '2026-12-12'}).encode()
        self.assertEqual(status(report(package_bytes=wrong), 'card'), ('not_ready', 'package_wrong_schema'))
        last_week = PACKAGE.replace(b'2026-12-12', b'2026-12-05')
        self.assertEqual(status(report(package_bytes=last_week, item=card(hashlib.sha256(last_week).hexdigest())),
                                'card'), ('not_ready', 'package_wrong_date'))
        self.assertEqual(status(report(record={'package_sha256': other}), 'card'),
                         ('not_ready', 'draft_from_another_package'))
        self.assertEqual(status(report(record={'package_sha256': SHA}), 'card'), ('ready', None))
        # A record that is there but cannot be read, or names no package, is unknown, never a pass.
        for record in ('unreadable', 'garbage', ['list'], {}, {'package_sha256': None}, {'package_sha256': 123},
                       {'package_sha256': 'not-a-hash'}, {'outcome': 'draft_built'}):
            self.assertEqual(status(report(record=record), 'card'), ('unknown', 'record_unreadable'), record)
        # The board view's own shape, days.sat.edition, and an {edition: ...} wrapper read the same.
        self.assertEqual(status(report(item={'days': {'sat': {'edition': card()}}}), 'card'), ('ready', None))
        self.assertEqual(status(report(item={'edition': card()}), 'card'), ('ready', None))

    def test_the_press_is_reported_beside_the_four_and_never_counted(self):
        self.assertEqual(report()['press'], 'waiting for Approve for send')
        self.assertEqual(report(item=card(state='approved', approved=SHA))['press'], 'approved for this package')
        self.assertEqual(report(item=card(state='approved', approved='e' * 64))['press'], 'approved for another package')
        self.assertEqual(report(item=card(state='changed'))['press'], 'changed since his press')
        self.assertEqual(report(item=None)['press'], 'unread')
        # An approved press never lifts a missing precondition.
        approved = report(item=card(state='approved', approved=SHA), banner_record=None)
        self.assertEqual((approved['ready'], approved['all_ready']), (3, False))
        self.assertIn('his press, not a precondition', e.render(approved))

    def test_output_is_house_style_and_names_no_one(self):
        result = report(banner_record=None, item=None, lanes=off()[0], automations=off()[1],
                        rebrand_text=REBRAND.format(line=''))
        text = e.render(result) + json.dumps(result)
        self.assertNotIn('\u2014', text)
        self.assertNotIn('synthetic words', text, "his words stay in the document, not in the output")
        for code, fix in e.FIX.items():
            self.assertNotIn('\u2014', fix, code)

    def test_the_coming_saturday_and_its_monday(self):
        self.assertEqual(e.coming_saturday('2026-12-08T15:00:00Z'), SAT)
        self.assertEqual(e.coming_saturday('2026-12-12T15:00:00Z'), SAT)
        self.assertEqual(e.coming_saturday('2026-12-13T03:00:00Z'), SAT)  # still Saturday evening in New York
        self.assertEqual(e.monday_of(SAT).isoformat(), '2026-12-07')


class FakeBoard:
    def __init__(self, answer=None, error=None):
        self.answer, self.error, self.calls = answer, error, []

    def edition(self, monday):
        self.calls.append(monday)
        if self.error:
            raise BoardError(self.error)
        return self.answer


class Live(unittest.TestCase):
    def test_live_reads_the_card_once_and_never_writes(self):
        board = FakeBoard(card())
        self.assertEqual(e.live_item(SAT, token='', board=board), (card(), None))
        self.assertEqual(board.calls, ['2026-12-07'])
        self.assertFalse(any(hasattr(board, name) for name in ('posted', 'offer', 'judge', 'posts')))

    def test_a_failed_or_unconfigured_read_is_unknown(self):
        self.assertEqual(e.live_item(SAT, token='', board=None), (None, 'board_not_configured'))
        self.assertEqual(e.live_item(SAT, token='', board=FakeBoard(error='board_unreachable')),
                         (None, 'board_unreachable'))
        result = report(item=None, item_error='board_unreachable')
        self.assertEqual(status(result, 'card'), ('unknown', 'board_unreachable'))
        self.assertIn('read it again', e.render(result))

    def test_the_board_read_is_a_get_of_the_saturday_card(self):
        from engine.run.board_tick import Board

        class Opener:
            def __init__(self):
                self.requests = []

            def open(self, request, timeout=None):
                self.requests.append((request.get_method(), request.full_url, request.data))

                class Response(io.BytesIO):
                    def __enter__(self):
                        return self

                    def __exit__(self, *a):
                        return False
                return Response(json.dumps(card()).encode('utf-8'))

        opener = Opener()
        self.assertEqual(Board('synthetic-token', base='https://board.example', opener=opener).edition('2026-12-07'),
                         card())
        self.assertEqual(opener.requests, [('GET', 'https://board.example/api/board/2026-12-07/edition', None)])


class Command(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / 'docs').mkdir()
        (self.root / 'docs' / 'V5-REBRAND.md').write_text(REBRAND.format(line=LINE), encoding='utf-8')
        lanes, automations = switched_on()
        (self.root / 'lanes.json').write_text(json.dumps(lanes), encoding='utf-8')
        (self.root / 'automations.json').write_text(json.dumps(automations), encoding='utf-8')
        folder = self.root / '.scratch' / 'edition' / '2026-12-12'
        folder.mkdir(parents=True)
        (folder / 'edition.draft.json').write_bytes(PACKAGE)
        (folder / 'card.json').write_text(json.dumps(card()), encoding='utf-8')
        (self.root / '.scratch' / 'edition' / 'banner-read.json').write_text(json.dumps(banner()), encoding='utf-8')
        self.card = str(folder / 'card.json')

    def tearDown(self):
        self.temp.cleanup()

    def run_main(self, *extra):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = e.main(['edition', 'readiness', '--root', str(self.root), '--now', NOW] + list(extra))
        return code, out.getvalue()

    def files(self):
        return sorted((str(p.relative_to(self.root)), p.read_bytes()) for p in self.root.rglob('*') if p.is_file())

    def test_exit_0_only_at_four_of_four_and_nothing_is_written(self):
        before = self.files()
        code, out = self.run_main('--item', self.card)
        self.assertEqual(code, 0, out)
        self.assertIn('Brain Food readiness for Saturday 2026-12-12: 4 of 4', out)
        self.assertEqual(self.files(), before)
        (self.root / '.scratch' / 'edition' / 'banner-read.json').unlink()
        code, out = self.run_main('--item', self.card)
        self.assertEqual(code, 1)
        self.assertIn('3 of 4', out)

    def test_json_output_and_an_unreadable_card_file(self):
        code, out = self.run_main('--item', self.card, '--json')
        self.assertEqual((code, json.loads(out)['ready']), (0, 4))
        Path(self.card).write_text('{not json', encoding='utf-8')
        code, out = self.run_main('--item', self.card, '--json')
        self.assertEqual(code, 1)
        self.assertEqual(status(json.loads(out), 'card'), ('unknown', 'card_unreadable'))
        code, out = self.run_main('--item', str(self.root / 'missing.json'), '--json')
        self.assertEqual(status(json.loads(out), 'card'), ('unknown', 'card_unread'))

    def test_an_unreadable_or_empty_record_is_unknown(self):
        record = self.root / '.scratch' / 'edition' / '2026-12-12' / 'record.json'
        record.write_text('{not json', encoding='utf-8')
        code, out = self.run_main('--item', self.card, '--json')
        self.assertEqual(code, 1)
        self.assertEqual(status(json.loads(out), 'card'), ('unknown', 'record_unreadable'))
        record.write_text(json.dumps({'outcome': 'draft_built'}), encoding='utf-8')
        code, out = self.run_main('--item', self.card, '--json')
        self.assertEqual((code, status(json.loads(out), 'card')), (1, ('unknown', 'record_unreadable')))
        record.write_text(json.dumps({'outcome': 'draft_built', 'package_sha256': SHA}), encoding='utf-8')
        code, out = self.run_main('--item', self.card, '--json')
        self.assertEqual((code, status(json.loads(out), 'card')), (0, ('ready', None)))

    def test_an_unreadable_banner_record_is_unknown(self):
        (self.root / '.scratch' / 'edition' / 'banner-read.json').write_text('nope', encoding='utf-8')
        code, out = self.run_main('--item', self.card, '--json')
        self.assertEqual(status(json.loads(out), 'banner'), ('unknown', 'banner_read_unreadable'))

    def test_the_date_must_be_a_saturday_and_defaults_to_this_one(self):
        code, out = self.run_main('--date', '2026-12-11')
        self.assertEqual(code, 2)
        code, out = self.run_main('--date', '2026-13-12')
        self.assertEqual(code, 2)
        self.assertIn('not a date', out)
        code, out = self.run_main('--item', self.card)
        self.assertIn('2026-12-12', out)

    def test_the_route_is_registered(self):
        from engine.run import cli
        self.assertEqual(cli.ROUTES['edition'], 'edition')
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(cli.main(['edition', 'readiness', '--root', str(self.root), '--now', NOW,
                                       '--item', self.card]), 0)


if __name__ == '__main__':
    unittest.main()
