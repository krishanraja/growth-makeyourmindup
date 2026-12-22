"""Files another repository copies byte for byte (specs/vendored-copies.json).

On 22 December 2026 a wording change to specs/subscribe-route.json merged here with nobody told that content-engine's
pinned copy was now behind. That copy's own tests cannot see it, so the change itself must fail here until the record
is updated. Offline only: this proves the record is current, not that the other repository has caught up.
"""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
RECORD = 'specs/vendored-copies.json'


def sha256(data):
    """The hash of the bytes git holds: a Windows checkout may turn LF into CRLF."""
    return hashlib.sha256(data.replace(b'\r\n', b'\n')).hexdigest()


def behind(entry, data):
    """What to update when a copied file has changed, or an empty string when its recorded hash still holds."""
    now = sha256(data)
    if now == entry['sha256']:
        return ''
    places = '; '.join(copy['repo'] + ': copy it to ' + copy['path'] + ' and put the hash in '
                       + ', '.join(copy['pinned_in']) for copy in entry['copies'])
    return (entry['path'] + ' changed, so copies elsewhere are behind. Put ' + now + ' in ' + RECORD
            + ', then update ' + places)


class VendoredCopiesTests(unittest.TestCase):
    def setUp(self):
        self.files = json.loads((ROOT / RECORD).read_text(encoding='utf-8'))['files']

    def test_no_copied_file_has_changed_without_its_record(self):
        for entry in self.files:
            self.assertEqual(behind(entry, (ROOT / entry['path']).read_bytes()), '')

    def test_the_two_files_content_engine_copies_are_on_the_record(self):
        self.assertEqual({entry['path'] for entry in self.files}, {'specs/subscribe-route.json', 'mix.json'})
        for entry in self.files:
            self.assertTrue(entry['copies'], entry['path'])
            for copy in entry['copies']:
                self.assertTrue(copy['repo'] and copy['path'] and copy['pinned_in'], entry['path'])

    def test_a_change_names_every_place_to_update(self):
        for entry in self.files:
            data = (ROOT / entry['path']).read_bytes() + b' '
            message = behind(entry, data)
            self.assertIn(sha256(data), message)
            for copy in entry['copies']:
                for place in [copy['repo'], copy['path']] + copy['pinned_in']:
                    self.assertIn(place, message)

    def test_a_windows_checkout_has_the_same_hash(self):
        self.assertEqual(sha256(b'{\r\n}\r\n'), sha256(b'{\n}\n'))


if __name__ == '__main__':
    unittest.main()
