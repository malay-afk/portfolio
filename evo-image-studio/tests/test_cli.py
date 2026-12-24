"""End-to-end tests use only temporary local files and the running Python."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image


PROJECT = Path(__file__).resolve().parents[1]


class CLITests(unittest.TestCase):
    def command(self, *arguments):
        return subprocess.run([sys.executable, "-m", "evo_image_studio", *map(str, arguments)],
                              cwd=PROJECT, capture_output=True, text=True, timeout=30)

    def assert_clean_error(self, result):
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("Error:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_fit_then_render_without_target_and_refuse_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            target = directory / "target.png"
            pixels = np.tile(np.linspace(0, 255, 12, dtype=np.uint8), (12, 1))
            Image.fromarray(pixels).save(target)
            run = directory / "results"
            result = self.command("fit", target, "--out", run, "--size", 12,
                                  "--population", 8, "--generations", 2, "--seed", 71, "--quiet")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("Saved", result.stdout)
            metrics = json.loads((run / "metrics.json").read_text())
            self.assertLess(metrics["mse"], 0.001)
            before = (run / "program.json").read_bytes()
            self.assert_clean_error(self.command("fit", target, "--out", run))
            self.assertEqual(before, (run / "program.json").read_bytes())
            target.unlink()
            rendered = directory / "rerender.png"
            result = self.command("render", run / "program.json", "--out", rendered,
                                  "--width", 23, "--height", 17)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            with Image.open(rendered) as image:
                self.assertEqual(image.size, (23, 17))
            before = rendered.read_bytes()
            self.assert_clean_error(self.command("render", run / "program.json", "--out", rendered))
            self.assertEqual(before, rendered.read_bytes())

    def test_missing_image_and_invalid_training_size_are_clean_errors(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            self.assert_clean_error(self.command("fit", directory / "missing.png", "--out", directory / "missing-run"))
            self.assert_clean_error(self.command("fit", directory / "missing.png", "--size", 0,
                                                 "--out", directory / "invalid-run"))
            self.assertFalse((directory / "missing-run").exists())
            self.assertFalse((directory / "invalid-run").exists())

    def test_malformed_or_oversized_number_program_is_clean_error(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            path = directory / "bad.json"
            for content in ("{", json.dumps({"schema_version": 1, "kind": "studio-gp",
                               "tree": {"op": "const", "value": 10**400},
                               "scale": 1, "offset": 0, "training_shape": [7, 7]})):
                path.write_text(content, encoding="utf-8")
                self.assert_clean_error(self.command("render", path, "--out", directory / "out.png"))
                self.assertFalse((directory / "out.png").exists())


if __name__ == "__main__":
    unittest.main()
