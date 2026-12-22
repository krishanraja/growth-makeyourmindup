"""The stray guard merges a pull request only when every check on its head commit is finished and green.

Until 22 December 2026 it counted only the runs named in CI_WORKFLOW, so another workflow on the same pull request could
be red and the guard still merged it (makeyourmindup #72, on 29 November 2026). These run the guard's own main() against a stand-in for gh.
"""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / '.github' / 'workflows'
CI_WORKFLOW = re.search(r'\n {10}CI_WORKFLOW: (.+)\n', (WORKFLOWS / 'stray-guard.yml').read_text(encoding='utf-8')).group(1)
# Every workflow that runs on a pull request here, read from the files: each one must have run before a merge.
REQUIRED = sorted(re.search(r'^name: (.+)$', text, re.M).group(1).strip()
                  for text in (path.read_text(encoding='utf-8') for path in WORKFLOWS.glob('*.yml'))
                  if re.search(r'^  pull_request:', text, re.M))
SHA = 'a' * 40


def load():
    env = {'REPO': 'owner/synthetic', 'CI_WORKFLOW': CI_WORKFLOW, 'CI_FILE': '', 'DRY_RUN': 'false'}
    with mock.patch.dict(os.environ, env):
        spec = importlib.util.spec_from_file_location('stray_guard', ROOT / '.github' / 'scripts' / 'stray_guard.py')
        guard = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(guard)
    return guard


def run(name, conclusion='success', status='completed', event='pull_request'):
    return {'name': name, 'event': event, 'status': status, 'conclusion': conclusion}


def green():
    return [run(name) for name in REQUIRED]


class StrayGuard(unittest.TestCase):
    def guard(self, runs, check_runs=(), statuses=(), labels=(), more=0):
        """Run the guard over one branch with one ready pull request; True when it merged it."""
        guard = load()
        calls = []

        def gh(*args, ok=False):
            calls.append(args)
            path = args[1] if args[0] == 'api' else ''
            if args[:2] == ('api', '--paginate'):
                return json.dumps({'name': 'claude/x', 'commit': {'sha': SHA}})
            if '/compare/' in path:
                return json.dumps({'ahead_by': 1, 'last': '2026-12-22T00:00:00Z', 'subject': 'x'})
            if '/actions/runs' in path:
                return json.dumps({'total_count': len(runs) + more, 'workflow_runs': list(runs)})
            if '/check-runs' in path:
                return json.dumps({'total_count': len(check_runs), 'check_runs': list(check_runs)})
            if path.split('?')[0].endswith('/status'):
                return json.dumps({'total_count': len(statuses), 'statuses': list(statuses)})
            if args[0] == 'api':
                return json.dumps({'default_branch': 'main'})
            if args[:2] == ('pr', 'list'):
                return json.dumps([{'number': 7, 'state': 'OPEN', 'isDraft': False, 'updatedAt': '2026-12-22T00:00:00Z',
                                    'headRefOid': SHA, 'mergedAt': None, 'isCrossRepository': False,
                                    'labels': [{'name': name} for name in labels]}])
            return '[]' if args[:2] == ('issue', 'list') else ''

        self.said = io.StringIO()
        with mock.patch.object(guard, 'gh', gh), contextlib.redirect_stdout(self.said):
            guard.main()
        self.merges = [args for args in calls if args[:2] == ('pr', 'merge')]
        self.wrote = [args for args in calls if args[0] == 'pr' and args[1] != 'list']
        return bool(self.merges)

    def test_merges_when_every_check_is_finished_and_green(self):
        self.assertTrue(self.guard(green()))
        self.assertTrue(self.guard(green() + [run('Another check'), run('A skipped one', 'skipped')],
                                   [run('fold', 'skipped'), run('Outside app', 'neutral')],
                                   [{'context': 'Outside status', 'state': 'success'}]))
        self.assertIn(('--match-head-commit', SHA), list(zip(self.merges[0], self.merges[0][1:])))

    def test_never_merges_past_a_red_check_whatever_its_name(self):
        for conclusion in ('failure', 'cancelled', 'timed_out', 'action_required', 'startup_failure', 'stale', None):
            for name in ['Another check'] + REQUIRED:
                others = [r for r in green() if r['name'] != name]
                self.assertFalse(self.guard(others + [run(name, conclusion)]), (name, conclusion))
                self.assertIn(f'{name}: {conclusion or "no conclusion"}', self.said.getvalue())
            self.assertFalse(self.guard(green(), [run('Outside app', conclusion)]), conclusion)
        for state in ('failure', 'error'):
            self.assertFalse(self.guard(green(), statuses=[{'context': 'Outside status', 'state': state}]), state)

    def test_waits_for_every_check_still_queued_or_running(self):
        for status in ('queued', 'in_progress', 'waiting', 'pending', 'requested'):
            self.assertFalse(self.guard(green() + [run('Another check', None, status)]), status)
            self.assertFalse(self.guard(green(), [run('Outside app', None, status)]), status)
        self.assertFalse(self.guard(green(), statuses=[{'context': 'Outside status', 'state': 'pending'}]))

    def test_judges_a_check_run_left_in_progress_by_its_conclusion_once_it_has_finished(self):
        # content-engine #1065: now-md-untouched ended in success and still said in_progress three weeks later.
        def left(conclusion, completed_at='2026-12-01T21:57:48Z', status='in_progress'):
            return dict(run('Left running', conclusion, status), completed_at=completed_at)
        for conclusion in ('success', 'skipped', 'neutral'):
            for status in ('in_progress', 'queued'):
                self.assertTrue(self.guard(green(), [left(conclusion, status=status)]), (conclusion, status))
        for conclusion in ('failure', 'cancelled', 'timed_out', 'action_required', 'startup_failure', 'stale'):
            self.assertFalse(self.guard(green(), [left(conclusion)]), conclusion)
            self.assertIn(f'Left running: {conclusion}', self.said.getvalue())
        # With no conclusion, or no time it ended, it is still running; so is a workflow run, which GitHub gives no such time.
        for running in (left(None), left(''), left(None, None), left('success', None), left('success', '')):
            self.assertFalse(self.guard(green(), [running]), running)
            self.assertIn('Left running: pending', self.said.getvalue())
        self.assertFalse(self.guard(green() + [left('success')]))

    def test_never_merges_until_every_required_workflow_has_run_and_succeeded(self):
        self.assertFalse(self.guard([]))
        self.assertFalse(self.guard([run('Another check')], [run('Outside app')]))
        for name in REQUIRED:
            others = [r for r in green() if r['name'] != name]
            self.assertFalse(self.guard(others), f'{name} missing')
            self.assertFalse(self.guard(others, [run(name)]), f'only a job called {name}')
            self.assertFalse(self.guard(others + [run(name, 'skipped')]), f'{name} skipped')
            self.assertFalse(self.guard(green() + [run(name, 'failure', event='push')]), f'one copy of {name} red')

    def test_holds_when_there_are_more_checks_than_it_reads(self):
        self.assertFalse(self.guard(green(), more=1))

    def test_never_touches_a_pull_request_labelled_keep(self):
        for label in ('keep', 'Keep', 'KEEP'):
            self.assertFalse(self.guard(green(), labels=[label]), label)
            self.assertEqual(self.wrote, [], label)
        self.assertTrue(self.guard(green(), labels=['docs']))

    def test_every_workflow_that_checks_a_pull_request_is_required(self):
        self.assertTrue(REQUIRED)
        self.assertEqual(sorted(name.strip() for name in CI_WORKFLOW.split(',')), REQUIRED)


if __name__ == '__main__':
    unittest.main()
