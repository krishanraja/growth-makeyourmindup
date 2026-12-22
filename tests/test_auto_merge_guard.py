"""Own-pull-requests-only auto-merge (Ruling, Krish, 2026-11-14, decision 1.11).

Runs the real jq rule .github/workflows/auto-merge.yml runs: only a ready pull
request of ours, at the commit whose checks passed, merges itself.
"""
import importlib.util
import json
import os
import pathlib
import re
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
RULE = ROOT / '.github' / 'scripts' / 'auto-merge-pick.jq'
WORKFLOW = ROOT / '.github' / 'workflows' / 'auto-merge.yml'
STRAY = ROOT / '.github' / 'scripts' / 'stray_guard.py'
SHA = 'a' * 40
OWNER = 'krishanraja'
OURS = {'number': 7, 'headRefOid': SHA, 'isDraft': False, 'isCrossRepository': False,
        'author': {'login': 'krishanraja'}, 'headRepositoryOwner': {'login': OWNER}}


def pick(prs):
    out = subprocess.run(['jq', '-r', '--arg', 'sha', SHA, '--arg', 'owner', OWNER, '-f', str(RULE)],
                         input=json.dumps(prs), capture_output=True, text=True, check=True)
    return out.stdout.strip()


def but(**changes):
    return {**OURS, **changes}


class AutoMergeGuard(unittest.TestCase):
    def test_merges_our_own_ready_pull_request(self):
        self.assertEqual(pick([OURS]), '7')

    def test_merges_a_pull_request_the_actions_bot_opened(self):
        self.assertEqual(pick([but(author={'login': 'app/github-actions', 'is_bot': True})]), '7')

    def test_never_merges_a_fork(self):
        self.assertEqual(pick([but(isCrossRepository=True)]), '')
        self.assertEqual(pick([but(headRepositoryOwner={'login': 'stranger'})]), '')

    def test_never_merges_a_stranger(self):
        self.assertEqual(pick([but(author={'login': 'stranger'})]), '')
        self.assertEqual(pick([but(author=None)]), '')

    def test_leaves_drafts_and_other_commits_alone(self):
        self.assertEqual(pick([but(isDraft=True)]), '')
        self.assertEqual(pick([but(headRefOid='b' * 40)]), '')
        self.assertEqual(pick([]), '')

    def test_never_merges_a_pull_request_labelled_keep(self):
        # The canon's merge rule: a pull request labelled keep waits for Krish to merge it by hand.
        for name in ('keep', 'Keep', 'KEEP'):
            self.assertEqual(pick([but(labels=[{'name': name}])]), '', name)
        self.assertEqual(pick([but(labels=[{'name': 'docs'}, {'name': 'keep'}])]), '')
        self.assertEqual(pick([but(labels=[{'name': 'docs'}])]), '7')
        self.assertEqual(pick([but(labels=[])]), '7')

    def test_the_stray_guard_leaves_a_keep_pull_request_alone(self):
        os.environ.setdefault('REPO', 'owner/synthetic')
        spec = importlib.util.spec_from_file_location('stray_guard', STRAY)
        guard = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(guard)
        self.assertTrue(guard.kept({'labels': [{'name': 'keep'}]}))
        self.assertFalse(guard.kept({'labels': [{'name': 'docs'}]}))
        self.assertFalse(guard.kept({'labels': None}))
        self.assertFalse(guard.kept({}))
        text = STRAY.read_text(encoding='utf-8')
        # Every pull request list the guard acts on asks for labels, and the keep check comes before ready or merge.
        self.assertIn("'number,state,isDraft,updatedAt,headRefOid,mergedAt,isCrossRepository,labels'", text)
        self.assertIn("'number,isDraft,updatedAt,headRefOid,labels'", text)
        self.assertLess(text.index('if kept(pr):'), text.index("'pr', 'ready'"))
        self.assertLess(text.index('if kept(pr):'), text.index("'pr', 'merge'"))

    def test_workflow_waits_on_this_repositorys_own_checks(self):
        wf = WORKFLOW.read_text(encoding='utf-8')
        self.assertIn('workflows: ["check"]', wf)
        self.assertRegex(wf, r'CHECKS: check\n')
        self.assertIn('workflow_run.head_repository.full_name == github.repository', wf)
        self.assertIn("workflow_run.event == 'pull_request'", wf)
        # Both copies of check may merge, so the last green one always can (17 Nov: a push-event last run was skipped).
        self.assertIn("(github.event.workflow_run.event == 'pull_request' || github.event.workflow_run.event == 'push')", wf)
        self.assertIn("the last green one merges", wf)
        self.assertIn('-f .github/scripts/auto-merge-pick.jq', wf)
        self.assertIn('isCrossRepository,author,headRepositoryOwner,labels', wf)

    def merges(self, runs, more=0, labels=()):
        """Run the workflow's own merge step, its real shell and jq, against a stand-in gh; True when it merged."""
        wf = WORKFLOW.read_text(encoding='utf-8')
        step = re.sub(r'(?m)^ {10}', '', re.search(r'\n {8}run: \|\n((?: {10}[^\n]*\n|\n)+)', wf).group(1))
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            (folder / 'prs.json').write_text(json.dumps([but(labels=[{'name': name} for name in labels])]))
            (folder / 'runs.json').write_text(json.dumps({'total_count': len(runs) + more, 'workflow_runs': runs}))
            (folder / 'gh').write_text(
                '#!/bin/sh\necho "$*" >> "$STUB/calls"\ncase "$1 $2" in\n  "pr list") cat "$STUB/prs.json" ;;\n'
                '  "api "*) q=.; while [ $# -gt 0 ]; do [ "$1" = --jq ] && q=$2; shift; done; jq -r "$q" "$STUB/runs.json" ;;\n'
                'esac\n')
            (folder / 'gh').chmod(0o755)
            env = {**os.environ, 'PATH': tmp + os.pathsep + os.environ['PATH'], 'STUB': tmp, 'REPO': OWNER + '/repo',
                   'SHA': SHA, 'BRANCH': 'claude/x', 'OWNER': OWNER, 'CHECKS': re.search(r'\n {10}CHECKS: (.+)\n', wf).group(1)}
            subprocess.run(['bash', '-e', '-c', step], cwd=ROOT, env=env, check=True, capture_output=True, timeout=60)
            return 'pr merge 7 ' in (folder / 'calls').read_text()

    @unittest.skipIf(os.name == 'nt', 'the merge step runs on Linux, and its stand-in gh is a shell script')
    def test_merges_only_when_no_check_on_the_commit_failed_or_is_still_running(self):
        def run(name='check', conclusion='success', status='completed', event='pull_request'):
            return {'name': name, 'event': event, 'status': status, 'conclusion': conclusion}
        self.assertTrue(self.merges([run(), run(event='push'), run('Another check'), run('A skipped one', 'skipped')]))
        for conclusion in ('failure', 'cancelled', 'timed_out', 'action_required', 'startup_failure'):
            self.assertFalse(self.merges([run(), run('Another check', conclusion)]), conclusion)
            self.assertFalse(self.merges([run(), run(event='push', conclusion=conclusion)]), conclusion)
        for status in ('queued', 'in_progress', 'waiting'):
            self.assertFalse(self.merges([run(), run('Another check', None, status)]), status)
        self.assertFalse(self.merges([]))
        self.assertFalse(self.merges([run('Another check')]))
        self.assertFalse(self.merges([run()], more=1))
        self.assertFalse(self.merges([run()], labels=['keep']))


if __name__ == '__main__':
    unittest.main()
