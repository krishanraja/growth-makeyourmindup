"""What Krish already decided, asked before an ask is sent (engine/earlier.py). Invented asks and answers only."""
import copy
import unittest

from engine import earlier

SERVED = {'earlier_answers': True}


def ask(pid, **over):
    return {'proposal_id': pid, 'title': f'Start the invented test {pid}', 'wall': 'strategy', **over}


def no(**over):
    return {'kind': 'your_proposal', 'outcome': 'declined', 'on': '2026-12-12', 'his_own': True, 'same': True,
            'proposal_id': 'older', 'reason_code': 'wrong_time', **over}


class Desk:
    """Control Center, answering each question from a table of matches by proposal id."""

    def __init__(self, table=None):
        self.table, self.calls = table or {}, []

    def __call__(self, body):
        self.calls.append(copy.deepcopy(body))
        return {'ok': True, 'answers': [{'ref': q['ref'], 'status': 'found' if self.table.get(q['ref']) else 'none',
                                         'matches': self.table.get(q['ref'], [])} for q in body['questions']]}


def ids(kept):
    return [p['proposal_id'] for p in kept]


class EarlierTests(unittest.TestCase):
    def test_a_strategy_question_he_turned_down_is_left_out_and_the_line_says_which_and_when(self):
        desk = Desk({'a': [no()]})
        kept, held, line = earlier.ask([ask('a'), ask('b')], SERVED, desk)
        self.assertEqual(ids(kept), ['b'])
        self.assertEqual(held, [{'proposal_id': 'a', 'because': 'turned_down', 'on': '2026-12-12'}])
        self.assertIn('about 2 asks before sending. Left out a, which he already turned down on 2026-12-12.', line)
        self.assertNotIn('invented', line)  # ids, never a title
        self.assertEqual(desk.calls, [{'questions': [{'ref': 'a', 'text': 'Start the invented test a'},
                                                     {'ref': 'b', 'text': 'Start the invented test b'}]}])

    def test_his_no_to_a_question_a_session_asked_counts_the_same(self):
        _, held, _ = earlier.ask([ask('a')], SERVED, Desk({'a': [{'kind': 'answer', 'outcome': 'no', 'same': True, 'on': None}]}))
        self.assertEqual(held, [{'proposal_id': 'a', 'because': 'turned_down', 'on': None}])

    def test_a_title_is_not_the_whole_ask(self):
        every = [ask('send', wall='send'), ask('post', wall='post'), ask('spend', wall='spend'),
                 ask('live', stage='go_live'), ask('check', stage='check_in'), ask('weekly')]
        kept, held, line = earlier.ask(every, SERVED, Desk({p['proposal_id']: [no()] for p in every}),
                                       repeats=lambda p: p['proposal_id'] == 'weekly')
        self.assertEqual((ids(kept), held), (ids(every), []))
        self.assertIn('6 asks are close to something he turned down', line)

    def test_not_now_and_a_close_match_never_leave_an_ask_out(self):
        kept, _, line = earlier.ask([ask('later'), ask('close'), ask('silent')], SERVED, Desk({
            'later': [no(reason_code='not_now')], 'close': [no(same=False)], 'silent': [no(outcome='ran_out')]}))
        self.assertEqual(ids(kept), ['later', 'close', 'silent'])
        self.assertIn('Also, 1 ask is close to something he turned down. Also, 1 ask is close to one that ran out', line)

    def test_his_newest_answer_is_the_one_that_counts(self):
        def yes(on):
            return {'kind': 'answer', 'outcome': 'yes', 'on': on, 'his_own': True, 'same': True}
        table = {'later': [no(), yes('2026-12-20')], 'undated': [no(), yes(None)], 'before': [yes('2026-11-01'), no()],
                 'notnow': [no(), no(on='2026-12-20', reason_code='not_now')]}
        kept, _, _ = earlier.ask([ask(k, title=f'The {k} invented question') for k in table], SERVED, Desk(table))
        self.assertEqual(ids(kept), ['later', 'undated', 'notnow'])

    def test_one_already_waiting_is_left_out_unless_this_report_takes_that_one_back(self):
        desk = Desk({'a': [no(outcome='waiting')]})
        kept, held, _ = earlier.ask([ask('a')], SERVED, desk)
        self.assertEqual((kept, held[0]['because']), ([], 'already_waiting'))
        self.assertEqual(ids(earlier.ask([ask('a')], SERVED, desk, withdrawn=['older'])[0]), ['a'])

    def test_an_ask_sent_again_under_its_own_id_is_not_its_own_earlier_answer(self):
        kept, held, _ = earlier.ask([ask('a')], SERVED, Desk({'a': [no(outcome='waiting', proposal_id='a')]}))
        self.assertEqual((ids(kept), held), (['a'], []))

    def test_nothing_is_asked_where_the_route_is_not_served_or_nothing_needs_him(self):
        desk = Desk()
        for features in (None, {}, {'earlier_answers': 'true'}):
            self.assertIsNone(earlier.ask([ask('a')], features, desk)[2])
        self.assertIsNone(earlier.ask([ask('a', wall='none')], SERVED, desk)[2])
        self.assertEqual(desk.calls, [])

    def test_a_read_that_fails_is_said_as_not_checked_and_every_ask_still_goes(self):
        def down(body):
            raise OSError('down')

        def unknown(body):
            return {'ok': True, 'answers': [{'ref': q['ref'], 'status': 'unknown', 'matches': []} for q in body['questions']]}

        def other(body):
            return {'ok': True, 'answers': [{'ref': 'c', 'status': 'found', 'matches': [no()]}, None, {'ref': ['a']}]}
        for post in (down, unknown, other, lambda b: None, lambda b: {'ok': True}, lambda b: {'ok': False, 'answers': []}):
            kept, held, line = earlier.ask([ask('a'), ask('b')], SERVED, post)
            self.assertEqual((ids(kept), held), (['a', 'b'], []))
            self.assertTrue(line.endswith('Also, 2 could not be checked.'), line)

    def test_many_asks_go_in_pages_and_a_title_too_short_is_counted_as_not_checked(self):
        desk = Desk({'p24': [no()]})
        kept, _, line = earlier.ask([ask(f'p{i}') for i in range(25)] + [ask('short', title='Go')], SERVED, desk)
        self.assertEqual([len(c['questions']) for c in desk.calls], [20, 5])
        self.assertEqual(len(kept), 25)
        self.assertIn('1 could not be checked', line)
        self.assertLessEqual(len(line), 500)


class LoopTests(unittest.TestCase):
    """Through cc_loop.run against the stand-in: the question is asked before the report is posted."""

    def run_with(self, answer, title='Start the invented test'):
        from engine.cc_loop import run
        from engine.control_center import build_report, objective, proposal
        from tests.test_control_center import NOW, StandIn, clock
        made = proposal('makeyourmindup:fixture:a', title, 'A fixture.', 'prepared', 'strategy', 'fixture_done',
                        exact_payload='An invented question.')
        report = build_report('makeyourmindup:2026-10-17:earlier', 'synthetic', NOW, 'fixture', NOW, 'held',
                              [objective('new_subscribers', reason='Fixture: not measured')], [{'line': 'Fixture'}],
                              [made], [], [{'reason': 'Fixture hold'}])
        with StandIn() as stand:
            stand.capabilities = {'ok': True, 'features': SERVED}
            stand.earlier = answer
            outcome = run(stand.client(), 'test', report['run_id'], lambda d: (report, None), NOW, clock)
            self.assertEqual(outcome['status'], 'succeeded', outcome)
            order = [c['path'].rsplit('/', 1)[-1] for c in stand.calls if c['method'] == 'POST']
            self.assertEqual(order, ['attempts', 'earlier', 'reports', 'attempts'])
            return stand.posts('reports')[0]['body']

    def test_his_no_never_reaches_the_report(self):
        posted = self.run_with(lambda q: {'ref': q['ref'], 'status': 'found', 'matches': [no()]})
        self.assertEqual(posted['proposals'], [])
        self.assertIn('Left out makeyourmindup:fixture:a,', posted['activity'][-1]['line'])

    def test_the_week_mix_goes_whatever_he_said_to_an_earlier_one(self):
        posted = self.run_with(lambda q: {'ref': q['ref'], 'status': 'found', 'matches': [no()]}, "This week's mix isn't approved")
        self.assertEqual(len(posted['proposals']), 1)

    def test_a_failed_read_sends_the_ask_and_says_so(self):
        posted = self.run_with(lambda q: {'ref': q['ref'], 'status': 'unknown', 'matches': []})
        self.assertEqual(len(posted['proposals']), 1)
        self.assertIn('could not be checked', posted['activity'][-1]['line'])
