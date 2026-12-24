"""The documents a session reads agree with the code, and a newcomer can reach every one of them.

On 24 December 2026 the current documents were wrong about the engagement taps at U5 (20, the code allows 25), the
Substack Notes a day (two, the code allows four) and the clock of the measure job, and six of them were linked from
neither README.md nor AGENTS.md. Offline: this reads files in this repository only.
"""
import json
import os
from pathlib import Path
import re
import unittest

from engine import social

ROOT = Path(__file__).resolve().parents[1]
# Code samples, and the canon block, which is rendered from ai-harness.
SKIP = re.compile(r'```.*?```|<!-- krish-canon:start.*?<!-- krish-canon:end -->', re.S)
LINK = re.compile(r'\]\(([^)\s]+)\)')
CRON = re.compile(r"cron: '(\S+) (\S+) (\S+) (\S+) (\S+)'")
TAPS = re.compile(r'(\d+), (\d+) and (\d+)\s+at U3, U4\s+and U5')
# These say how things were on their date; a link in one may name a file that has since gone.
RECORDS = ('docs/history/', 'docs/plans/', 'docs/reviews/', 'docs/briefs/', 'docs/research/', 'docs/ai-answers/',
           'now-notes/', 'vendor/', 'CHANGES.md', 'research.md', 'docs/CONTROL_CENTER_HANDOFF.md',
           'docs/CHANNEL-AUDIT-VALIDATION.md')


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def current():
    """Every current Markdown document, as repository paths."""
    found = [ROOT / name for name in ('README.md', 'AGENTS.md', 'CLAUDE.md', 'BROWSER.md', 'PLAYBOOK.md')]
    for folder in ('docs', 'jobs', 'crew', 'social', 'knowledge'):
        found += sorted((ROOT / folder).rglob('*.md'))
    names = [path.relative_to(ROOT).as_posix() for path in found]
    return [name for name in names if not name.startswith(RECORDS)]


def broken(name, text):
    """The relative links in a document that reach no file here."""
    folder = os.path.dirname(name)
    links = [link.split('#')[0] for link in LINK.findall(SKIP.sub('', text)) if not re.match(r'[a-z]+:|#', link)]
    return [link for link in links if not (ROOT / folder / link).exists()]


def clocks(text):
    """The times of day a workflow starts at, as HH:MM. One that repeats through the day (*, a step or a range) has
    none: the table says how often it runs in words."""
    times = []
    for minutes, hours, _day, _month, _week in CRON.findall(text):
        if re.fullmatch(r'[\d,]+', minutes) and re.fullmatch(r'[\d,]+', hours):
            times += ['{:02d}:{:02d}'.format(int(hour), int(minute))
                      for hour in hours.split(',') for minute in minutes.split(',')]
    return times


class CurrentDocuments(unittest.TestCase):
    def test_every_link_in_a_current_document_reaches_a_file(self):
        names = current()
        self.assertGreater(len(names), 60)
        self.assertEqual([(name, broken(name, read(name))) for name in names if broken(name, read(name))], [])
        self.assertEqual(broken('docs/LANES.md', 'See [the plan](NO-SUCH-FILE.md) and [the key](KEY.md#top).'),
                         ['NO-SUCH-FILE.md'])

    def test_the_readme_reaches_every_document_in_docs(self):
        readme = read('README.md')
        missing = [path.name for path in sorted((ROOT / 'docs').glob('*.md')) if 'docs/' + path.name not in readme]
        self.assertEqual(missing, [], 'add a line for each to "Every current document" in README.md')

    def test_the_documents_give_the_volume_the_code_allows(self):
        by_urgency = json.loads(read('intensity.json'))['engagement_taps']['by_urgency']
        allowed = tuple(str(by_urgency[level]) for level in ('3', '4', '5'))
        found = 0
        for name in ('docs/ENGINE.md', 'docs/ENGAGEMENT-LOOP.md'):
            for said in TAPS.findall(read(name)):
                found += 1
                self.assertEqual(said, allowed, name)
        self.assertGreaterEqual(found, 3)
        word = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five'}.get(social.NOTES_MAX, str(social.NOTES_MAX))
        self.assertIn('Notes take up to ' + word, read('docs/PUBLISHING-AUTHORITY.md'))
        for card in ('crew/substack/card.md', 'crew/release-gate/card.md'):
            self.assertIn('at most ' + word + ' a day', read(card), card)

    def test_the_lanes_page_gives_the_clock_each_workflow_runs_on(self):
        rows = [line for line in read('docs/LANES.md').splitlines() if line.startswith('| ')]
        checked = 0
        for path in sorted((ROOT / '.github' / 'workflows').glob('*.yml')):
            row = next((line for line in rows if '`' + path.name + '`' in line or path.name == 'maker.yml'
                        and '[maker](MAKER.md)' in line), None)
            if row is None:
                continue  # the housekeeping workflows are described below the table
            for time in clocks(path.read_text(encoding='utf-8')):
                checked += 1
                self.assertIn(time, row, path.name)
        self.assertGreaterEqual(checked, 9)

    def test_a_clock_is_read_from_every_form_a_schedule_takes(self):
        self.assertEqual(clocks("- cron: '11 7,13 * * *'"), ['07:11', '13:11'])
        self.assertEqual(clocks("- cron: '7,37 5 * * 1'"), ['05:07', '05:37'])
        for repeats in ("- cron: '7,37 * * * *'", "- cron: '0 */6 * * *'", "- cron: '*/15 9-17 * * *'"):
            self.assertEqual(clocks(repeats), [], repeats)


if __name__ == '__main__':
    unittest.main()
