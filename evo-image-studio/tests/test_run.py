import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from experiments.run import ROOT, core_sha256


class RunFingerprintTests(unittest.TestCase):
    def test_line_endings_do_not_change_fingerprints(self):
        source = b"import math\n\n\ndef area(r):\n    return math.pi * r * r\n"
        with tempfile.TemporaryDirectory() as directory:
            lf, crlf = Path(directory) / "lf", Path(directory) / "crlf"
            lf.mkdir()
            crlf.mkdir()
            (lf / "shape.py").write_bytes(source)
            (crlf / "shape.py").write_bytes(source.replace(b"\n", b"\r\n"))
            expected = {"shape.py": hashlib.sha256(source).hexdigest()}
            self.assertEqual(core_sha256(lf), expected)
            self.assertEqual(core_sha256(crlf), expected)

    def test_current_sources_match_recorded_fingerprints(self):
        environment = json.loads((ROOT / "experiments/environment.json").read_text(encoding="utf-8"))
        self.assertEqual(core_sha256(ROOT / "evo_image_studio"), environment["core_sha256"])


if __name__ == "__main__":
    unittest.main()
