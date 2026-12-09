"""The subscribe gate on every Buffer post (Ruling, Krish, 2026-11-12). Synthetic data only."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from engine import owners, post_channels, subscribe_gate
from engine.buffer_channels import BUFFER_CHANNEL_ID, DENIED_CHANNELS, HANDED_OFF_CHANNELS

ROOT = Path(__file__).resolve().parents[1]
PAGE = 'https://home.makeyourmindup.ai/subscribe'
LINKEDIN = next(cid for cid, channel in HANDED_OFF_CHANNELS.items() if channel == 'linkedin')
POST = 'a' * 24
# Buffer's edit_post as its schema has it (loaded, never called): postId, and never a channelId.
EDITS = ({'postId': POST, 'mode': 'shareNow'}, {'postId': POST, 'text': 'TEST FIXTURE ONLY. New words.'},
         {'postId': POST, 'mode': 'customScheduled', 'dueAt': '2026-11-20T09:00:00-05:00'},
         {'postId': POST, 'saveToDraft': False, 'mode': 'shareNow', 'schedulingType': 'automatic'},
         {'postId': POST, 'text': 'Read it: ' + PAGE + '?utm_source=linkedin&utm_medium=organic&utm_content=s'})


def hook(name, call, project=ROOT):
    """Run one of this tree's Claude Code hooks as Claude Code does, on the project named explicitly, so the test
    proves the tree it lives in whatever CLAUDE_PROJECT_DIR the shell around it holds."""
    return subprocess.run([sys.executable, str(Path(project) / '.claude' / 'hooks' / name)], input=json.dumps(call),
                          capture_output=True, text=True, cwd=str(project), check=True,
                          env=dict(os.environ, CLAUDE_PROJECT_DIR=str(project))).stdout


def tagged(source):
    return PAGE + '?utm_source=' + source + '&utm_medium=social&utm_campaign=growth&utm_content=test-slot'


def post(channel, text, **meta):
    call = {'channelId': BUFFER_CHANNEL_ID[channel], 'schedulingType': 'automatic', 'text': text}
    if meta:
        call['metadata'] = meta
    return call


class Gate(unittest.TestCase):
    def test_a_draft_without_the_tagged_link_is_refused(self):
        problems = subscribe_gate.errors('mcp__Buffer__create_post', post('threads', 'TEST FIXTURE ONLY. A plain post.'), 5)
        self.assertTrue(problems and problems[0].startswith('subscribe_route_missing:'), problems)

    def test_the_tagged_link_in_the_words_passes(self):
        self.assertEqual(subscribe_gate.errors('mcp__Buffer__create_post', post('threads', 'Read it: ' + tagged('threads')), 5), [])

    def test_an_untagged_or_other_channel_link_is_refused(self):
        self.assertTrue(subscribe_gate.errors('mcp__Buffer__create_post', post('x', 'Read it: ' + PAGE), 5))
        self.assertTrue(subscribe_gate.errors('mcp__Buffer__create_post', post('x', 'Read it: ' + tagged('threads')), 5))

    def test_instagram_takes_the_first_comment(self):
        call = post('instagram', 'TEST FIXTURE ONLY.', instagram={'type': 'reel', 'shouldShareToFeed': True,
                                                                  'firstComment': 'Subscribe free: ' + tagged('instagram')})
        self.assertEqual(subscribe_gate.errors('mcp__Buffer__create_post', call, 5), [])

    def test_instagram_may_point_to_the_profile_link(self):
        call = post('instagram', 'TEST FIXTURE ONLY. Subscribe free: link in bio.')
        self.assertEqual(subscribe_gate.errors('mcp__Buffer__create_post', call, 5), [])

    def test_nothing_is_required_below_the_conversion_urgency(self):
        self.assertEqual(subscribe_gate.errors('mcp__Buffer__create_post', post('threads', 'A plain post.'), 1), [])

    def test_other_ventures_channels_pass_untouched(self):
        call = {'channelId': next(iter(DENIED_CHANNELS)), 'schedulingType': 'automatic', 'text': 'Another venture.'}
        self.assertEqual(subscribe_gate.errors('mcp__Buffer__create_post', call, 5), [])

    def test_krish_personal_linkedin_is_refused_at_every_urgency(self):
        # Ruling (Krish, 2026-11-13): growth-mindmake owns his personal LinkedIn. A create_post on its Buffer
        # channel id is refused outright, a tagged link or not.
        for urgency in (1, 3, 5, None):
            for text in ('TEST FIXTURE ONLY.', 'Read it: ' + tagged('linkedin')):
                call = {'channelId': LINKEDIN, 'schedulingType': 'automatic', 'text': text}
                [problem] = subscribe_gate.errors('mcp__Buffer__create_post', call, urgency)
                self.assertTrue(problem.startswith(owners.HOLD + ': Buffer channel ' + LINKEDIN + ': '), problem)
                self.assertIn(owners.refusal('linkedin'), problem)
        # An edit names only its post: one read on LinkedIn's channel is refused, whatever it changes, at every
        # urgency (publishing it now, new words, a new time, taking it out of drafts).
        for urgency in (1, 3, 5, None):
            for edit in EDITS:
                [problem] = subscribe_gate.errors('mcp__Buffer__edit_post', edit, urgency, posts={POST: LINKEDIN})
                self.assertEqual(problem, owners.HOLD + ': Buffer channel ' + LINKEDIN + ': ' + owners.refusal('linkedin'))
        # An edit carrying LinkedIn's own metadata is refused even before its post is known.
        edit = {'postId': POST, 'text': 'TEST FIXTURE ONLY.', 'metadata': {'linkedin': {'firstComment': 'More soon.'}}}
        [problem] = subscribe_gate.errors('mcp__Buffer__edit_post', edit, 1, posts={})
        self.assertIn(owners.refusal('linkedin'), problem)
        # His X and the publication's own channels keep the subscribe check alone.
        self.assertEqual(subscribe_gate.errors('mcp__Buffer__create_post', post('x', 'Read it: ' + tagged('x')), 5), [])

    def test_an_edit_of_a_post_never_read_is_refused(self):
        # The gate cannot tell an unread post's channel, so it may be his LinkedIn: read it first.
        for urgency in (1, 5):
            for edit in EDITS:
                [problem] = subscribe_gate.errors('mcp__Buffer__edit_post', edit, urgency, posts={})
                self.assertTrue(problem.startswith(subscribe_gate.UNKNOWN + ': ' + subscribe_gate.UNREAD_POST), problem)
                self.assertIn("growth-mindmake's", problem)
        self.assertEqual(subscribe_gate.UNREAD_POST, 'read the post with get_post first, so its channel is known')
        # Reading it with get_post (the hook records its channel) lets the same edit through on his X.
        read = post_channels.from_call('mcp__Buffer__get_post', {'postId': POST},
                                       {'id': POST, 'channelId': BUFFER_CHANNEL_ID['x'], 'status': 'draft'})
        self.assertEqual(subscribe_gate.errors('mcp__Buffer__edit_post', EDITS[0], 5, posts=dict(read)), [])

    def test_the_hook_denies_a_linkedin_post_through_claude_code(self):
        call = {'tool_name': 'mcp__Buffer__create_post',
                'tool_input': {'channelId': LINKEDIN, 'schedulingType': 'automatic',
                               'text': 'TEST FIXTURE ONLY. Read it: ' + tagged('linkedin')}}
        decision = json.loads(hook('buffer-subscribe-gate.py', call))['hookSpecificOutput']  # whatever the urgency
        self.assertEqual(decision['permissionDecision'], 'deny')
        self.assertIn("growth-mindmake's", decision['permissionDecisionReason'])

    def test_the_hooks_read_a_post_then_refuse_its_edit_through_claude_code(self):
        # The two hooks together, in a copy of this tree: a get_post answer on LinkedIn's channel is recorded
        # after the call, and an edit of that post is then denied before it runs. Ids only reach the map.
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            ignore = shutil.ignore_patterns('__pycache__', '*.pyc')
            shutil.copytree(str(ROOT / 'engine'), str(project / 'engine'), ignore=ignore)
            shutil.copytree(str(ROOT / '.claude' / 'hooks'), str(project / '.claude' / 'hooks'), ignore=ignore)
            edit = {'tool_name': 'mcp__Buffer__edit_post', 'tool_input': {'postId': POST, 'mode': 'shareNow'}}
            before = json.loads(hook('buffer-subscribe-gate.py', edit, project))['hookSpecificOutput']
            self.assertIn(subscribe_gate.UNREAD_POST, before['permissionDecisionReason'])
            answer = [{'type': 'text', 'text': json.dumps({'post': {'id': POST, 'channelId': LINKEDIN, 'status': 'draft',
                                                                    'text': 'TEST FIXTURE ONLY. Private words.'}})}]
            out = hook('buffer-post-channels.py', {'tool_name': 'mcp__Buffer__get_post', 'tool_input': {'postId': POST},
                                                   'tool_response': answer}, project)
            self.assertEqual(out, '')
            stored = (project / post_channels.MAP).read_text(encoding='utf-8')
            self.assertEqual(json.loads(stored)['posts'], {POST: LINKEDIN})
            self.assertNotIn('Private words', stored)
            after = json.loads(hook('buffer-subscribe-gate.py', edit, project))['hookSpecificOutput']
            self.assertEqual(after['permissionDecision'], 'deny')
            self.assertIn(owners.refusal('linkedin'), after['permissionDecisionReason'])

    def test_an_edit_that_changes_no_words_passes(self):
        read = {POST: BUFFER_CHANNEL_ID['threads']}
        self.assertEqual(subscribe_gate.errors('mcp__Buffer__edit_post', {'postId': POST, 'mode': 'shareNext'}, 5,
                                               posts=read), [])

    def test_every_allowed_edit_on_its_own_channels_still_passes_once_read(self):
        # Once the post was read, the edits this engine always made on its seven channels pass as before: a
        # reschedule, an asset swap, a move to drafts and words that do not speak for the publication.
        for channel, cid in BUFFER_CHANNEL_ID.items():
            for edit in EDITS[:4]:
                self.assertEqual(subscribe_gate.errors('mcp__Buffer__edit_post', edit, 5, posts={POST: cid}), [],
                                 (channel, edit))
        # New words that speak for the publication still need the tagged link, now checked on the post's own channel.
        self.assertEqual(subscribe_gate.errors('mcp__Buffer__edit_post', {'postId': POST, 'text': 'makeyourmindup: '
                                               + tagged('x')}, 5, posts={POST: BUFFER_CHANNEL_ID['x']}), [])
        self.assertTrue(subscribe_gate.errors('mcp__Buffer__edit_post', {'postId': POST, 'text': 'makeyourmindup, no link'},
                                              5, posts={POST: BUFFER_CHANNEL_ID['threads']}))
        # Another venture's post passes untouched, as before.
        other = next(iter(DENIED_CHANNELS))
        self.assertEqual(subscribe_gate.errors('mcp__Buffer__edit_post', EDITS[1], 5, posts={POST: other}), [])

    def test_other_tools_pass(self):
        self.assertEqual(subscribe_gate.errors('mcp__Buffer__list_posts', {}, 5), [])

    def test_an_x_thread_is_read_under_buffers_twitter_key(self):
        # Buffer keeps X metadata under twitter (create_post schema: metadata.twitter.thread), never under x.
        first = 'TEST FIXTURE ONLY. Part one.'
        routed = post('x', first, twitter={'thread': [{'text': first}, {'text': 'Part two: ' + tagged('x')}]})
        self.assertEqual(subscribe_gate.errors('mcp__Buffer__create_post', routed, 5), [])
        bare = post('x', first, twitter={'thread': [{'text': first}, {'text': 'Part two, no link.'}]})
        self.assertTrue(subscribe_gate.errors('mcp__Buffer__create_post', bare, 5))

    def test_a_threads_link_card_on_a_thread_item_counts_in_buffers_shape(self):
        card = {'text': 'Part two.', 'metadata': {'threads': {'linkAttachment': {'url': tagged('threads')}}}}
        call = post('threads', 'TEST FIXTURE ONLY.', threads={'thread': [{'text': 'TEST FIXTURE ONLY.'}, card]})
        self.assertEqual(subscribe_gate.errors('mcp__Buffer__create_post', call, 5), [])


class Edits(unittest.TestCase):
    """Buffer's edit_post names a postId and never a channelId: the gate stays offline and judges an edit by the
    channel its post was read on (engine/post_channels.py); an edit of a post never read is refused, since it may be
    on Krish's personal LinkedIn (Ruling, Krish, 2026-11-13). It never blocks another venture's post read on its own
    channel, and judges this engine's post by that channel, never a default."""

    PID = 'a' * 24

    def edit(self, text, read_on=None, urgency=5, **meta):
        call = {'postId': self.PID, 'text': text}
        if meta:
            call['metadata'] = meta
        posts = {self.PID: BUFFER_CHANNEL_ID.get(read_on, read_on)} if read_on else {}
        return subscribe_gate.errors('mcp__Buffer__edit_post', call, urgency, posts=posts)

    def test_a_routed_edit_passes_on_the_channel_it_was_read_on(self):
        self.assertEqual(self.edit('TEST FIXTURE ONLY. New words ' + tagged('x'), 'x'), [])
        self.assertEqual(self.edit('TEST FIXTURE ONLY. New words ' + tagged('facebook'), 'facebook'), [])

    def test_an_x_thread_edit_is_judged_as_x(self):
        self.assertEqual(self.edit('TEST FIXTURE ONLY. makeyourmindup', 'x', twitter={'thread': [
            {'text': 'TEST FIXTURE ONLY. makeyourmindup'}, {'text': 'More ' + tagged('x')}]}), [])
        problems = self.edit('TEST FIXTURE ONLY. makeyourmindup, no link', 'x', twitter={})
        self.assertTrue(problems and 'this x post' in problems[0], problems)

    def test_an_edit_of_a_post_never_read_is_refused_and_a_routeless_one_read_on_its_channel_holds(self):
        unread = self.edit('TEST FIXTURE ONLY. makeyourmindup, new words and no link.')
        self.assertTrue(unread and unread[0].startswith(subscribe_gate.UNKNOWN + ':'), unread)
        self.assertTrue(self.edit('TEST FIXTURE ONLY. makeyourmindup, no link.', urgency=3)[0].startswith(subscribe_gate.UNKNOWN),
                        'an unread post is refused at any urgency: the wall is whose channel it is, not the route')
        problems = self.edit('TEST FIXTURE ONLY. makeyourmindup, new words and no link.', 'threads')
        self.assertTrue(problems and problems[0].startswith('subscribe_route_missing:'), problems)
        self.assertEqual(self.edit('makeyourmindup, no link.', 'threads', urgency=3), [],
                         'below the conversion urgency nothing is required')

    def test_an_edit_whose_channel_id_is_null_goes_by_the_channel_it_was_read_on(self):
        def edit(text, read_on=None):
            posts = {self.PID: BUFFER_CHANNEL_ID[read_on]} if read_on else {}
            return subscribe_gate.errors('mcp__Buffer__edit_post', {'postId': self.PID, 'channelId': None,
                                                                    'text': text}, 5, posts=posts)
        problems = edit('TEST FIXTURE ONLY. makeyourmindup, new words and no link.', 'threads')
        self.assertTrue(problems and problems[0].startswith('subscribe_route_missing:'), problems)
        self.assertEqual(edit('TEST FIXTURE ONLY. New words ' + tagged('x'), 'x'), [])
        self.assertTrue(edit('TEST FIXTURE ONLY. Another venture, new words.')[0].startswith(subscribe_gate.UNKNOWN))

    def test_another_ventures_edit_read_on_its_own_channel_is_never_blocked(self):
        other = next(iter(DENIED_CHANNELS))
        self.assertEqual(self.edit('TEST FIXTURE ONLY. Another venture, new words.', other), [])
        self.assertEqual(self.edit('TEST FIXTURE ONLY. makeyourmindup', other, pinterest={'title': 'Synthetic'}), [])
        self.assertEqual(self.edit('TEST FIXTURE ONLY. New caption.', 'instagram', instagram={'type': 'post', 'firstComment': ''}), [],
                         'an edit of this engine\'s post that does not speak for the publication keeps what was checked')

    def test_the_hook_denies_through_claude_code(self):
        call = {'tool_name': 'mcp__Buffer__create_post', 'tool_input': post('threads', 'TEST FIXTURE ONLY.')}
        out = hook('buffer-subscribe-gate.py', call)
        if out:  # the live urgency may sit below U4, when nothing is required
            self.assertEqual(json.loads(out)['hookSpecificOutput']['permissionDecision'], 'deny')

    def test_the_hook_is_registered(self):
        s = json.loads((ROOT / '.claude' / 'settings.json').read_text(encoding='utf-8'))
        commands = [h['command'] for m in s['hooks'].get('PreToolUse', []) for h in m['hooks']]
        self.assertTrue(any('buffer-subscribe-gate.py' in c for c in commands))
        after = [(m['matcher'], h['command']) for m in s['hooks'].get('PostToolUse', []) for h in m['hooks']]
        self.assertTrue(any('buffer-post-channels.py' in c and all(t in m for t in post_channels.TOOLS)
                            for m, c in after), after)

    def hook(self, stdin):
        return subprocess.run([sys.executable, str(ROOT / '.claude' / 'hooks' / 'buffer-subscribe-gate.py')],
                              input=stdin, capture_output=True, text=True, cwd=ROOT)

    def test_the_hook_fails_closed_on_input_it_cannot_read(self):
        for stdin in ('', 'not json', '[1, 2]', '"text"'):
            done = self.hook(stdin)
            self.assertEqual(done.returncode, 2, stdin)
            self.assertIn('refused', done.stderr)

    def test_the_hook_refuses_a_call_whose_tool_or_input_it_cannot_read(self):
        # 'A call it cannot check is refused': a tool name that is not text, or a create or edit whose input is
        # not an object, used to pass with exit 0.
        for call in ({'tool_name': 5}, {'tool_name': None, 'tool_input': {}},
                     {'tool_name': 'mcp__Buffer__create_post', 'tool_input': 'TEST FIXTURE ONLY.'},
                     {'tool_name': 'mcp__Buffer__edit_post', 'tool_input': ['TEST FIXTURE ONLY.']}):
            done = self.hook(json.dumps(call))
            self.assertEqual(done.returncode, 2, call)
            self.assertIn('refused', done.stderr)
        done = self.hook(json.dumps({'tool_name': 'mcp__Buffer__list_posts', 'tool_input': 'anything'}))
        self.assertEqual((done.returncode, done.stdout), (0, ''))

    def test_the_hook_fails_closed_when_the_gate_breaks(self):
        # metadata that is not an object breaks the gate's own reading of an engine post: refused, never passed.
        call = post('threads', 'TEST FIXTURE ONLY.')
        call['metadata'] = 'not an object'
        from engine import intensity
        done = self.hook(json.dumps({'tool_name': 'mcp__Buffer__create_post', 'tool_input': call}))
        if intensity.subscribe_required(intensity.state()['urgency']):
            self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
            self.assertIn('AttributeError', done.stderr)
        else:  # below U4 nothing is read, so nothing can break
            self.assertEqual((done.returncode, done.stdout), (0, ''))

    def test_the_registered_command_fails_closed_with_no_python(self):
        s = json.loads((ROOT / '.claude' / 'settings.json').read_text(encoding='utf-8'))
        command = next(h['command'] for m in s['hooks'].get('PreToolUse', []) for h in m['hooks']
                       if 'buffer-subscribe-gate.py' in h['command'])
        self.assertTrue(command.rstrip().endswith('|| exit 2'), command)
        bash = next((p for p in ('/bin/bash', '/usr/bin/bash') if Path(p).exists()), None)
        if bash is None:
            self.skipTest('no bash here')
        done = subprocess.run([bash, '--noprofile', '--norc', '-c', command], input='{}', capture_output=True,
                              text=True, env={'PATH': '/nonexistent', 'CLAUDE_PROJECT_DIR': str(ROOT)})
        self.assertEqual(done.returncode, 2)


# The per-channel rule table (the plan Krish approved on 8 Dec 2026, B2), behind intensity.json conversion
# link_field_rules_live. Synthetic data only; no Buffer request is ever made.
KEYWORDS = json.loads((ROOT / 'specs' / 'keywords.json').read_text(encoding='utf-8'))
BRIEF_LINE = "Want the three things to do about this tomorrow? Comment BRIEF and we'll send them to you."


def rules_root(tmp, live=True, armed=None, statuses=None):
    """A root whose intensity.json has the per-channel rules on (or off), and whose specs/keywords.json arms BRIEF
    (armed) or sets each profile line's status (statuses, in order); everything else as it stands."""
    value = json.loads((ROOT / 'intensity.json').read_text(encoding='utf-8'))
    value['conversion']['link_field_rules_live'] = live
    (Path(tmp) / 'intensity.json').write_text(json.dumps(value), encoding='utf-8')
    words = json.loads(json.dumps(KEYWORDS))
    if armed is not None:
        words['keywords'][0]['armed'] = armed
    for entry, status in zip(words['profile_lines'], statuses or []):
        entry['status'] = status
    (Path(tmp) / 'specs').mkdir(exist_ok=True)
    (Path(tmp) / 'specs' / 'keywords.json').write_text(json.dumps(words), encoding='utf-8')
    return Path(tmp)


def gate(call, root, urgency=5):
    return subscribe_gate.errors('mcp__Buffer__create_post', call, urgency, root)


class RuleTable(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.root = rules_root(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_the_table_equals_the_spec_and_is_off_here(self):
        from engine import intensity, route
        spec = json.loads((ROOT / 'specs' / 'subscribe-route.json').read_text(encoding='utf-8'))
        self.assertEqual(set(subscribe_gate.FIELD_RULES), {'instagram', 'facebook', 'substack-notes', 'youtube'})
        for channel, rule in subscribe_gate.FIELD_RULES.items():
            self.assertEqual(rule['field'], spec['link_field'][channel])
            self.assertEqual(rule['field'], route.LINK_FIELD[channel])
            self.assertEqual(rule['words_may_link'], rule['field'] in route.IN_WORDS)
        # Off until Krish's decision 20 and his yes on the link lines: turning it on changes what can go out.
        self.assertIs(intensity.bounds()['conversion']['link_field_rules_live'], False)
        self.assertFalse(subscribe_gate.rules_live())
        self.assertTrue(subscribe_gate.rules_live(self.root))

    def test_the_keyword_file_names_the_lines_in_use_and_arms_nothing(self):
        from engine.run import maker
        value = subscribe_gate.keywords()
        in_use = [e['line'] for e in value['profile_lines'] if e['status'] == 'in_use']
        self.assertEqual(in_use, [maker.PROFILE_ROUTE])  # the line the maker writes passes once the table is on
        [brief] = value['keywords']
        self.assertEqual((brief['keyword'], brief['channel'], brief['line'], brief['line_status'], brief['armed']),
                         ('BRIEF', 'instagram', BRIEF_LINE, 'approved', False))
        plan = (ROOT / 'docs' / 'plans' / '2026-11-13-keyword-dm-test.md').read_text(encoding='utf-8')
        self.assertIn(BRIEF_LINE, plan)
        self.assertEqual(subscribe_gate.ending_lines('instagram'), {'profile': [maker.PROFILE_ROUTE], 'keyword': []})

    def test_a_malformed_keyword_file_is_refused(self):
        for change in (lambda v: v.update(schema='mymu-keywords/0'),
                       lambda v: v['keywords'][0].update(armed='yes'),
                       lambda v: v['keywords'][0].update(line='Comment below.'),
                       lambda v: v['keywords'][0].update(line_status='proposed', armed=True),
                       lambda v: v['profile_lines'][0].update(status='maybe'),
                       lambda v: v['profile_lines'][0].update(channel='linkedin')):
            value = json.loads(json.dumps(KEYWORDS))
            change(value)
            with tempfile.TemporaryDirectory() as tmp:
                (Path(tmp) / 'specs').mkdir()
                (Path(tmp) / 'specs' / 'keywords.json').write_text(json.dumps(value), encoding='utf-8')
                with self.assertRaises(ValueError):
                    subscribe_gate.keywords(tmp)

    def test_while_off_every_channel_is_gated_as_before(self):
        with tempfile.TemporaryDirectory() as tmp:
            off = rules_root(tmp, live=False)
            # A link in Facebook's words, and an Instagram first comment, still pass as they always have.
            self.assertEqual(gate(post('facebook', 'Read it: ' + tagged('facebook')), off), [])
            call = post('instagram', 'TEST FIXTURE ONLY.', instagram={'type': 'reel', 'shouldShareToFeed': True,
                                                                      'firstComment': 'Free: ' + tagged('instagram')})
            self.assertEqual(gate(call, off), [])
            self.assertEqual(gate(post('instagram', 'TEST FIXTURE ONLY. Subscribe free: link in bio.'), off), [])
            self.assertEqual(gate(post('youtube', 'TEST FIXTURE ONLY.\nSubscribe: ' + tagged('youtube')), off), [])

    def test_instagram_takes_no_url_and_ends_on_the_profile_line(self):
        from engine.run import maker
        self.assertEqual(gate(post('instagram', 'TEST FIXTURE ONLY.\n' + maker.PROFILE_ROUTE), self.root), [])
        # Curly quotes and spacing fold; the line itself does not.
        self.assertEqual(gate(post('instagram', 'TEST FIXTURE ONLY.\n  ' + maker.PROFILE_ROUTE + '  \n'), self.root), [])
        for words in ('TEST FIXTURE ONLY. Subscribe free: link in bio.',  # the old pointer is not a listed line
                      'TEST FIXTURE ONLY.\nBrain Food, our free Saturday email, is on the link in our profile.',  # proposed
                      'TEST FIXTURE ONLY.\n' + BRIEF_LINE,  # BRIEF is not armed
                      'TEST FIXTURE ONLY.'):
            problems = gate(post('instagram', words), self.root)
            self.assertTrue(problems and problems[0].startswith('subscribe_route_missing: this instagram post'), problems)
        for words in ('Read it: ' + tagged('instagram') + '\n' + maker.PROFILE_ROUTE,
                      'See www.example.org\n' + maker.PROFILE_ROUTE):
            problems = gate(post('instagram', words), self.root)
            self.assertEqual(len(problems), 1, problems)
            self.assertIn('carries a URL in its words', problems[0])
        # A first comment no longer stands in: Instagram's comments are not clickable either.
        call = post('instagram', 'TEST FIXTURE ONLY.', instagram={'type': 'reel', 'shouldShareToFeed': True,
                                                                  'firstComment': 'Free: ' + tagged('instagram')})
        self.assertTrue(gate(call, self.root))
        # A story's link sticker is a URL too.
        call = post('instagram', 'TEST FIXTURE ONLY.\n' + maker.PROFILE_ROUTE,
                    instagram={'type': 'story', 'link': tagged('instagram')})
        self.assertTrue(gate(call, self.root))

    def test_an_armed_keyword_line_or_an_approved_profile_line_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            armed = rules_root(tmp, armed=True)
            self.assertEqual(gate(post('instagram', 'TEST FIXTURE ONLY.\n' + BRIEF_LINE.replace("'", '\u2019')), armed), [])
        with tempfile.TemporaryDirectory() as tmp:
            approved = rules_root(tmp, statuses=['in_use', 'approved'])
            words = 'TEST FIXTURE ONLY.\nBrain Food, our free Saturday email, is on the link in our profile.'
            self.assertEqual(gate(post('instagram', words), approved), [])

    def test_facebook_carries_its_link_in_the_first_comment_only(self):
        first = 'Free every Saturday: ' + tagged('facebook')
        self.assertEqual(gate(post('facebook', 'TEST FIXTURE ONLY.', facebook={'type': 'reel', 'firstComment': first}),
                               self.root), [])
        for call in (post('facebook', 'Read it: ' + tagged('facebook')),
                     post('facebook', 'Read it: ' + tagged('facebook'), facebook={'type': 'reel', 'firstComment': first}),
                     post('facebook', 'TEST FIXTURE ONLY.', facebook={'type': 'reel', 'firstComment': tagged('instagram')}),
                     post('facebook', 'TEST FIXTURE ONLY.', facebook={'type': 'post', 'linkAttachment': {'url': tagged('facebook')}})):
            problems = gate(call, self.root)
            self.assertTrue(problems and problems[0].startswith('subscribe_route_missing: this facebook post'), problems)

    def test_notes_carry_their_link_in_the_card_only(self):
        card = {'linkAttachment': {'url': tagged('substack')}}
        self.assertEqual(gate(post('substack-notes', 'TEST FIXTURE ONLY.', substack=card), self.root), [])
        for call in (post('substack-notes', 'Read it: ' + tagged('substack')),
                     post('substack-notes', 'Read it: ' + tagged('substack'), substack=card),
                     post('substack-notes', 'TEST FIXTURE ONLY.', substack={'linkAttachment': {'url': tagged('threads')}})):
            problems = gate(call, self.root)
            self.assertTrue(problems and problems[0].startswith('subscribe_route_missing: this substack-notes post'),
                            problems)

    def test_youtube_carries_its_link_in_the_description(self):
        self.assertEqual(gate(post('youtube', 'TEST FIXTURE ONLY.\nSubscribe: ' + tagged('youtube')), self.root), [])
        problems = gate(post('youtube', 'TEST FIXTURE ONLY.'), self.root)
        self.assertTrue(problems and 'in the description' in problems[0], problems)

    def test_the_counted_link_passes_in_its_field_too(self):
        from engine import route
        counted = 'https://makeyourmindup.ai/go/subscribe?from=fb&src=engine-2026-12-14-x&utm_content=' \
                  'engine-2026-12-14-x-facebook'
        self.assertEqual(route.FROM['facebook'], 'fb')
        self.assertEqual(gate(post('facebook', 'TEST FIXTURE ONLY.', facebook={'type': 'reel', 'firstComment': counted}),
                              self.root), [])

    def test_other_channels_urgency_and_ownership_are_unchanged(self):
        self.assertEqual(gate(post('threads', 'Read it: ' + tagged('threads')), self.root), [])
        self.assertTrue(gate(post('x', 'TEST FIXTURE ONLY.'), self.root))
        self.assertEqual(gate(post('tiktok', 'TEST FIXTURE ONLY. Subscribe free: link in bio.'), self.root), [])
        self.assertEqual(gate(post('facebook', 'Read it: ' + tagged('facebook')), self.root, urgency=1), [])
        call = {'channelId': LINKEDIN, 'schedulingType': 'automatic', 'text': 'TEST FIXTURE ONLY.'}
        [problem] = gate(call, self.root)
        self.assertTrue(problem.startswith(owners.HOLD + ': '), problem)


class LinkFieldWrite(unittest.TestCase):
    """buffer_api writes the one link in its field, never into the words."""

    def link(self, channel, url=None):
        return {'channel': channel, 'field': subscribe_gate.FIELD_RULES.get(channel, {'field': 'text'})['field'],
                'url': url or tagged(subscribe_gate.SERVICE.get(channel, channel)), 'in_words': False}

    def test_facebook_and_notes_are_written_in_their_field(self):
        from engine.run import buffer_api
        line = 'Free every Saturday: ' + tagged('facebook')
        meta = {'facebook': {'type': 'reel'}}
        out = buffer_api.with_link('facebook', meta, self.link('facebook'), line)
        self.assertEqual(out, {'facebook': {'type': 'reel', 'firstComment': line}})
        self.assertEqual(meta, {'facebook': {'type': 'reel'}})  # the caller's dict is never changed
        self.assertEqual(buffer_api.with_link('substack-notes', None, self.link('substack-notes')),
                         {'substack': {'linkAttachment': {'url': tagged('substack')}}})
        # Written again with the same link, nothing changes; a field holding something else is never overwritten.
        self.assertEqual(buffer_api.with_link('facebook', out, self.link('facebook'), line), out)
        for channel, held, code in (('facebook', {'facebook': {'firstComment': 'Other words.'}}, 'first_comment_set'),
                                    ('substack-notes', {'substack': {'linkAttachment': {'url': 'https://example.org'}}},
                                     'link_card_set')):
            with self.assertRaises(buffer_api.CarryHold) as caught:
                buffer_api.with_link(channel, held, self.link(channel))
            self.assertEqual(caught.exception.code, code)

    def test_the_words_and_the_profile_are_never_written(self):
        from engine.run import buffer_api
        for channel in ('youtube', 'instagram', 'threads'):
            link = dict(self.link(channel), field={'youtube': 'description', 'instagram': 'profile_or_keyword',
                                                   'threads': 'text'}[channel])
            self.assertIsNone(buffer_api.with_link(channel, None, link))
        for bad, code in ((dict(self.link('facebook'), channel='instagram'), 'link_refused'),
                          (dict(self.link('facebook'), url='http://home.makeyourmindup.ai/subscribe'), 'link_refused'),
                          (dict(self.link('facebook'), field='linkAttachment'), 'link_refused')):
            with self.assertRaises(buffer_api.CarryHold) as caught:
                buffer_api.with_link('facebook', None, bad)
            self.assertEqual(caught.exception.code, code)
        with self.assertRaises(buffer_api.CarryHold) as caught:
            buffer_api.with_link('facebook', None, self.link('facebook'), 'Free every Saturday, no link.')
        self.assertEqual(caught.exception.code, 'link_line_without_link')

    def test_the_edit_writes_the_field_and_keeps_the_signed_words(self):
        from engine.run import buffer_api
        words = 'TEST FIXTURE ONLY. A Note.'
        note = {'id': 'b' * 24, 'text': words, 'channelService': 'substack', 'assets': [],
                'metadata': {'__typename': 'SubstackPostMetadata', 'type': 'post', 'linkAttachment': None}}
        self.assertNotIn('metadata', buffer_api.edit_input(note, '2026-12-14T09:00:00-05:00'))
        payload = buffer_api.edit_input(note, '2026-12-14T09:00:00-05:00', link=self.link('substack-notes'))
        self.assertEqual(payload['text'], words)
        self.assertEqual(payload['metadata'], {'substack': {'linkAttachment': {'url': tagged('substack')}}})
        # A card already on the draft is carried only when it is this post's link; otherwise held, as before (F03).
        carded = dict(note, metadata=dict(note['metadata'], linkAttachment={'url': tagged('substack')}))
        with self.assertRaises(buffer_api.CarryHold) as caught:
            buffer_api.edit_input(carded, '2026-12-14T09:00:00-05:00')
        self.assertEqual(caught.exception.code, 'link_preview_held')
        again = buffer_api.edit_input(carded, '2026-12-14T09:00:00-05:00', link=self.link('substack-notes'))
        self.assertEqual(again['metadata'], payload['metadata'])
        self.assertEqual(again['text'], words)


class GateInCode(unittest.TestCase):
    """The gate runs in code on the maker's draft save and the release's edit, not only in a session hook."""

    def drafts(self):
        from engine.run import buffer_drafts

        class Recorded(buffer_drafts.DraftBuffer):
            def __init__(self):
                super().__init__('synthetic-key')
                self.sent = []

            def _graphql(self, operation, query, variables=None, retry=True):
                self.sent.append((operation, variables))
                return {'createPost': {'__typename': 'PostActionSuccess', 'post': {'id': 'c' * 24, 'status': 'draft'}}}
        return Recorded()

    def test_the_draft_save_refuses_a_draft_with_no_route_before_any_request(self):
        from engine.run.buffer_api import BufferError
        buffer = self.drafts()
        with self.assertRaises(BufferError) as caught:
            buffer.create_draft('x', BUFFER_CHANNEL_ID['x'], 'TEST FIXTURE ONLY. No route.', [], urgency=5)
        self.assertEqual(caught.exception.code, subscribe_gate.HOLD)
        self.assertEqual(buffer.sent, [])
        buffer.create_draft('x', BUFFER_CHANNEL_ID['x'], 'TEST FIXTURE ONLY. ' + tagged('x'), [], urgency=5)
        self.assertEqual([op for op, _ in buffer.sent], ['CreateDraft'])
        buffer.create_draft('x', BUFFER_CHANNEL_ID['x'], 'TEST FIXTURE ONLY. No route.', [], urgency=1)
        self.assertEqual(len(buffer.sent), 2)  # below the conversion urgency nothing is required

    def test_the_draft_save_writes_a_link_only_while_the_rules_are_on(self):
        from engine.run import maker
        from engine.run.buffer_api import BufferError
        buffer = self.drafts()
        link = {'channel': 'instagram', 'field': 'profile_or_keyword', 'url': 'https://makeyourmindup.ai/go/subscribe'
                '?from=ig&src=bio', 'in_words': False}
        with self.assertRaises(BufferError) as caught:
            buffer.create_draft('instagram', BUFFER_CHANNEL_ID['instagram'], 'TEST FIXTURE ONLY.\n' + maker.PROFILE_ROUTE,
                                [], link=link, urgency=5)
        self.assertEqual(caught.exception.code, 'link_field_rules_off')
        with tempfile.TemporaryDirectory() as tmp:
            on = rules_root(tmp)
            buffer.create_draft('instagram', BUFFER_CHANNEL_ID['instagram'], 'TEST FIXTURE ONLY.\n' + maker.PROFILE_ROUTE,
                                [], link=link, urgency=5, root=on)
            [(_, variables)] = buffer.sent
            self.assertEqual(variables['input']['text'], 'TEST FIXTURE ONLY.\n' + maker.PROFILE_ROUTE)
            self.assertNotIn('metadata', variables['input'])  # the profile carries Instagram's link
            with self.assertRaises(BufferError) as caught:
                buffer.create_draft('instagram', BUFFER_CHANNEL_ID['instagram'],
                                    'TEST FIXTURE ONLY. ' + tagged('instagram') + '\n' + maker.PROFILE_ROUTE, [],
                                    link=link, urgency=5, root=on)
            self.assertEqual(caught.exception.code, subscribe_gate.HOLD)
        self.assertEqual(len(buffer.sent), 1)

    def test_the_release_calls_the_gate_on_its_line_and_on_the_exact_edit(self):
        from engine.run import autorelease
        calls = []
        real = subscribe_gate.errors
        try:
            subscribe_gate.errors = lambda *a, **k: calls.append(a) or real(*a, **k)
            line = {'buffer_channel_id': BUFFER_CHANNEL_ID['threads'], 'words': 'TEST FIXTURE ONLY.',
                    'meta': {'metadata': {}}}
            self.assertTrue(autorelease.line_gate_errors(line, 5, ROOT))
            self.assertEqual(autorelease.gate_errors(BUFFER_CHANNEL_ID['threads'], 'Read it: ' + tagged('threads'),
                                                     None, 5, ROOT), [])
        finally:
            subscribe_gate.errors = real
        self.assertEqual([c[0] for c in calls], ['create_post', 'create_post'])
        text = (ROOT / 'engine' / 'run' / 'autorelease.py').read_text(encoding='utf-8')
        self.assertEqual(text.count("gate_errors(post.get('channelId'), payload['text'], payload.get('metadata')"), 2)
        self.assertEqual(text.count('if line_gate_errors('), 2)
        self.assertNotIn('route.line_errors', text)


if __name__ == '__main__':
    unittest.main()
