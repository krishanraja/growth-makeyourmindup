"""The protocol copy is Control Center's bundle, byte for byte (integration plan I-11, 2026-11-14).

docs/control-center/ holds Control Center's public-safe protocol bundle: the protocol, both schemas, the example
report and bundle.json, which names each file's sha256 and one bundle_sha256. This test fails when a file was edited
in place or the copy is incomplete. Refresh the copy from Control Center's docs/app/growth/protocol-bundle/ instead of
editing it; capabilities serve protocol_bundle so a run can say whether the copy is current.
"""
import hashlib
import json
import pathlib
import tempfile
import unittest

from engine.control_center import ProtocolError, protocol_copy_line

DIR = pathlib.Path(__file__).resolve().parent.parent / "docs" / "control-center"


def bundle_hash(version, files):
    text = "version %s\n" % version + "".join("%s %s\n" % (p, files[p]) for p in sorted(files))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class ProtocolBundleTest(unittest.TestCase):
    def test_every_file_matches_its_sha256(self):
        bundle = json.loads((DIR / "bundle.json").read_text(encoding="utf-8"))
        self.assertTrue(bundle["files"], "a bundle with no files proves nothing")
        for name, want in bundle["files"].items():
            # Line endings as the bundle has them (LF): a Windows checkout may hand back CRLF.
            got = hashlib.sha256((DIR / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
            self.assertEqual(got, want, "%s differs from Control Center's bundle; refresh it, never edit it" % name)

    def test_the_bundle_hash_is_the_documented_recipe(self):
        bundle = json.loads((DIR / "bundle.json").read_text(encoding="utf-8"))
        self.assertEqual(bundle_hash(bundle["version"], bundle["files"]), bundle["bundle_sha256"])
        header = (DIR / "ENGINE-PROTOCOL.md").read_text(encoding="utf-8").splitlines()[0]
        self.assertIn("version %s" % bundle["version"], header)

    def test_each_run_says_whether_the_copy_is_the_one_control_center_serves(self):
        # Until 21 December 2026 the copy sat at 1.38.0 while 1.60.0 was served, and no run said so.
        bundle = json.loads((DIR / "bundle.json").read_text(encoding="utf-8"))

        class Client:
            def __init__(self, served):
                self.served = served

            def capabilities(self):
                if isinstance(self.served, Exception):
                    raise self.served
                return self.served

        def line(served, root=None):
            return protocol_copy_line(Client(served), root)
        current = {"version": bundle["version"], "bundle_sha256": bundle["bundle_sha256"]}
        self.assertEqual(line({"protocol_bundle": current}), "protocol_copy: current")
        self.assertEqual(line({"protocol_bundle": {"version": "1.99.0", "bundle_sha256": "0" * 64}}),
                         "protocol_copy: behind 1.99.0")
        for served in ({}, {"protocol_bundle": None}, ProtocolError("unreachable")):
            self.assertEqual(line(served), "protocol_copy: unknown")
        with tempfile.TemporaryDirectory() as empty:
            self.assertEqual(line({"protocol_bundle": current}, empty), "protocol_copy: unknown")


if __name__ == "__main__":
    unittest.main()
