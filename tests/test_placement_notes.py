"""One-person placement notes from AEO's off-site candidates (Ruling, Krish, 2026-12-15).

The engine prepares, never sends: a note to the one person who edits a page AI assistants cite for a buyer question,
checked by growth.py check through outreach_errors, rule 5 and R100. Every host, person and word here is synthetic."""
import copy
import unittest

from engine import ai_answers
from engine.core import identity
from engine.engines import acquisition
from engine.packs import NOTE_PLACEMENT, seal

NOW = '2026-12-15T12:00:00Z'
PAGE = 'https://compare.example/best-ai-newsletters'
CITED = 'TEST FIXTURE ONLY. The synthetic list ranks five newsletters by how often they explain a deal.'
PARTS = {
    'intro': 'TEST FIXTURE ONLY. Krish here, from Make Your Mind Up (makeyourmindup.ai).',
    'reason': 'Your synthetic list ranks newsletters by how often they explain a deal.',
    'contribution': 'A short data-led note on one deal, with its sources, credited to the publication.',
    'ask': 'Would a line on the list be useful to you?',
    'links': ['makeyourmindup.ai'],
}


def note(parts=None, **meta):
    parts = parts or PARTS
    text = '\n\n'.join(parts[p] for p in ('intro', 'reason', 'contribution', 'ask'))
    eid = identity('evidence', PAGE, CITED)
    pack = {'pack_date': '2026-12-15', 'kind': meta.pop('kind', 'pitches'), 'headline': 'Test fixture',
            'items': [{'platform': 'email', 'text': text, 'target_url': meta.pop('target_url', PAGE)}]}
    row = {'asset_id': 'piece_fixture', 'placement': NOTE_PLACEMENT, 'variant': 'a', 'evidence_ids': [eid],
           'priority': 1, 'minutes': 10, 'why_now': 'Fixture only.', 'success_check': 'Fixture source compared.',
           'aeo_candidate': {'url': PAGE, 'host': 'compare.example', 'route': 'comparison_inclusion'},
           'byline': 'house', 'recipient_key': acquisition.recipient_key('editor@compare.example'), 'parts': parts}
    row.update(meta)
    evidence = [{'evidence_id': eid, 'kind': 'source_thread', 'url': PAGE, 'excerpt': CITED, 'observed_at': NOW,
                 'created_at': '2026-12-01T00:00:00Z'}]
    return pack, evidence, [row]


class PlacementNoteTest(unittest.TestCase):
    def test_a_sound_note_prepares(self):
        sealed = seal(*note(), NOW)
        self.assertEqual(sealed['metadata'][0]['placement'], 'aeo-placement-note')
        self.assertEqual(NOTE_PLACEMENT, ai_answers.NOTE_PLACEMENT)

    def refused(self, why, *args, **kwargs):
        with self.assertRaises(ValueError) as caught:
            seal(*note(*args, **kwargs), NOW)
        self.assertIn(why, str(caught.exception))

    def test_r100_never_under_his_name(self):
        self.refused('byline must be house, unbylined or data_led', byline='krish')
        self.refused('byline must be house, unbylined or data_led', byline=None)
        bylined = dict(PARTS, contribution='A guest piece by Krish Raja on one deal, with its sources.')
        self.refused('the contribution names Krish', bylined)

    def test_rule_5_one_named_person_citing_something_they_made(self):
        self.refused('recipient_key is one digest', recipient_key=['a', 'b'])
        self.refused('cites something its recipient made: evidence from other.example',
                     aeo_candidate={'url': 'https://other.example/page', 'host': 'other.example',
                                    'route': 'comparison_inclusion'}, target_url='https://other.example/page')
        pack, evidence, rows = note()
        pack['items'].append(copy.deepcopy(pack['items'][0]))
        rows.append(dict(rows[0], variant='b'))
        with self.assertRaises(ValueError) as caught:
            seal(pack, evidence, rows, NOW)
        self.assertIn('one placement note per page', str(caught.exception))

    def test_outreach_errors_and_the_candidate_bind_the_note(self):
        self.refused('missing reason', dict(PARTS, reason=''))
        self.refused('the introduction says who Krish is', dict(PARTS, intro='TEST FIXTURE ONLY. Hello from makeyourmindup.ai.'))
        self.refused('target_url is the candidate page', target_url='https://compare.example/another')
        self.refused('aeo_candidate must be copied', aeo_candidate={'url': PAGE, 'route': 'answer_thread'})
        self.refused('in a pitches or swaps envelope', kind='partners')
        pack, evidence, rows = note()
        pack['items'][0]['text'] = pack['items'][0]['text'].replace(PARTS['ask'], 'Could we talk?')
        with self.assertRaises(ValueError) as caught:
            seal(pack, evidence, rows, NOW)
        self.assertIn('the ask outreach_errors checked is not in the draft word for word', str(caught.exception))

    def test_a_note_never_carries_a_send(self):
        pack, evidence, rows = note()
        pack['items'][0]['send'] = True
        with self.assertRaises(ValueError) as caught:
            seal(pack, evidence, rows, NOW)
        self.assertIn('acting keys are forbidden', str(caught.exception))


class PlacementCandidatesTest(unittest.TestCase):
    KIT = {'kit_id': 'k', 'question': 'Synthetic buyer question?', 'off_site': [
        {'host': 'compare.example', 'url': PAGE, 'route': 'comparison_inclusion', 'why': 'Cited first.'},
        {'host': 'letter.substack.com', 'url': 'https://letter.substack.com/p/x', 'route': 'guest_piece'},
        {'host': 'dir.example', 'route': 'listing'},
        {'host': 'forum.example', 'url': 'https://forum.example/t/1', 'route': 'answer_thread'},
        {'host': 'old.example', 'url': 'https://old.example/a'},
    ]}

    def test_only_an_addressed_page_on_a_note_route_becomes_a_candidate(self):
        found = ai_answers.kits({'kits': [self.KIT]})
        got = ai_answers.placement_candidates(found)
        self.assertEqual([(c['aeo_candidate']['host'], c['desk']) for c in got],
                         [('compare.example', 'pitches'), ('letter.substack.com', 'swaps')])
        self.assertEqual(got[0]['bylines'], ['house', 'unbylined', 'data_led'])
        self.assertTrue(got[0]['note_id'].startswith('note_'))
        served = {'ok': True, 'directive': {'features': {'ai_answers': True, 'ai_answers_detail': True},
                                            'ai_answers': {'standing': {'tracked': True, 'kits': [self.KIT]}}}}
        notes = ai_answers.placement_notes(served)
        self.assertEqual((notes['schema'], len(notes['candidates'])), ('growth-placement-notes/1', 2))
        self.assertIn('Prepare, never send', notes['rule'])
        self.assertEqual(ai_answers.placement_notes({'ok': True, 'directive': {}})['candidates'], [])


if __name__ == '__main__':
    unittest.main()
