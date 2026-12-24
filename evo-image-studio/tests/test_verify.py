"""Benchmark verification on a tiny generated run, using only temporary files."""

import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from evo_image_studio.metrics import measure


PROJECT = Path(__file__).resolve().parents[1]


def command(module, *arguments):
    return subprocess.run([sys.executable, "-m", module, *map(str, arguments)],
                          cwd=PROJECT, capture_output=True, text=True, timeout=60)


def edit_csv(path, index, **values):
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    rows[index].update(values)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


class VerifyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        config = Path(temp.name) / "config.json"
        config.write_text(json.dumps({
            "size": 12, "population": 8, "generations": 2, "seeds": [11], "images": ["disk"],
            "methods": ["studio"], "order_seed": 2026,
            "studio": {"max_depth": 4, "max_nodes": 15, "patience": 0, "spatial_init": True}}))
        cls.generated = Path(temp.name) / "generated"
        result = command("experiments.run", "--config", config, "--out", cls.generated)
        assert result.returncode == 0, result.stdout + result.stderr
        # Record LF-normalized source hashes, as verify expects, on any checkout.
        path = cls.generated / "environment.json"
        environment = json.loads(path.read_text())
        for name in environment["core_sha256"]:
            source = (PROJECT / "evo_image_studio" / name).read_bytes().replace(b"\r\n", b"\n")
            environment["core_sha256"][name] = hashlib.sha256(source).hexdigest()
        path.write_text(json.dumps(environment))

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name) / "recheck"
        shutil.copytree(self.generated, self.directory)

    def make_exact(self):
        """Replace the target with the saved reconstruction and record the exact fit."""
        run = self.directory / "runs/disk/studio/seed_11"
        target = np.load(run / "reconstruction.npy")
        np.save(run / "target.npy", target)
        config = json.loads((run / "config.json").read_text())
        config["target_sha256"] = hashlib.sha256(target.tobytes()).hexdigest()
        (run / "config.json").write_text(json.dumps(config))
        edit_csv(run / "history.csv", -1, mse=0.0)
        edit_csv(self.directory / "results.csv", 0, mse=0.0, psnr="", ssim=measure(target, target)["ssim"])

    def assert_rejected(self, metric):
        result = command("experiments.verify", "--dir", self.directory)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("AssertionError", result.stderr)
        self.assertIn(f"'{metric}', 'Only the PSNR of an exact fit may be blank'", result.stderr)

    def test_dir_selects_a_generated_benchmark(self):
        result = command("experiments.verify", "--dir", self.directory)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Verified 1 runs:", result.stdout)

    def test_unknown_argument_is_refused(self):
        result = command("experiments.verify", "--out", self.directory)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)

    def test_exact_fit_with_blank_psnr_passes(self):
        self.make_exact()
        result = command("experiments.verify", "--dir", self.directory)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Verified 1 runs:", result.stdout)

    def test_blank_psnr_for_an_inexact_fit_fails(self):
        edit_csv(self.directory / "results.csv", 0, psnr="")
        self.assert_rejected("psnr")

    def test_recorded_psnr_for_an_exact_fit_fails(self):
        self.make_exact()
        edit_csv(self.directory / "results.csv", 0, psnr=99.0)
        self.assert_rejected("psnr")

    def test_blank_mse_or_ssim_fails_even_for_an_exact_fit(self):
        self.make_exact()
        for metric in ("mse", "ssim"):
            with self.subTest(metric=metric):
                edit_csv(self.directory / "results.csv", 0, **{"mse": 0.0, "ssim": 1.0, metric: ""})
                self.assert_rejected(metric)


if __name__ == "__main__":
    unittest.main()
