"""Integrity of the files listed in MANIFEST.sha256, compared as raw bytes."""

import hashlib
from pathlib import Path
import unittest


PROJECT = Path(__file__).resolve().parents[1]


class ManifestTests(unittest.TestCase):
    def test_every_entry_exists_and_matches(self):
        # Nothing is normalized: a CRLF checkout of a text file must fail here.
        lines = (PROJECT / "MANIFEST.sha256").read_bytes().decode("utf-8").split("\n")
        self.assertEqual(lines.pop(), "", "The manifest must end with a newline")
        self.assertTrue(lines, "The manifest is empty")
        for number, line in enumerate(lines, 1):
            with self.subTest(line=number, entry=line[66:]):
                self.assertRegex(line, r"\A[0-9a-f]{64}  [^\r]+\Z")
                path = PROJECT / line[66:]
                self.assertTrue(path.is_file(), "Listed file is missing")
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), line[:64])


if __name__ == "__main__":
    unittest.main()
