"""Metric checks against direct, independently computed window statistics."""

import math
import unittest

import numpy as np

from evo_image_studio.metrics import measure


def reference_ssim(a, b):
    scores = []
    for row in range(a.shape[0] - 6):
        for col in range(a.shape[1] - 6):
            av = a[row:row + 7, col:col + 7].ravel().tolist()
            bv = b[row:row + 7, col:col + 7].ravel().tolist()
            ma, mb = sum(av) / 49, sum(bv) / 49
            va = sum((v - ma)**2 for v in av) / 48
            vb = sum((v - mb)**2 for v in bv) / 48
            cov = sum((u - ma) * (v - mb) for u, v in zip(av, bv)) / 48
            scores.append((2 * ma * mb + 0.0001) * (2 * cov + 0.0009) /
                          ((ma**2 + mb**2 + 0.0001) * (va + vb + 0.0009)))
    return sum(scores) / len(scores)


class MetricsTests(unittest.TestCase):
    def test_identical_image(self):
        image = np.random.default_rng(11).random((9, 10))
        metrics = measure(image, image)
        self.assertEqual(metrics["mse"], 0)
        self.assertIsNone(metrics["psnr"])
        self.assertAlmostEqual(metrics["ssim"], 1, places=12)

    def test_black_versus_white_known_case(self):
        metrics = measure(np.zeros((7, 7)), np.ones((7, 7)))
        self.assertEqual(metrics["mse"], 1)
        self.assertEqual(metrics["psnr"], 0)
        self.assertAlmostEqual(metrics["ssim"], 0.0001 / 1.0001, places=12)

    def test_constant_error_psnr(self):
        metrics = measure(np.full((8, 9), 0.25), np.full((8, 9), 0.5))
        self.assertEqual(metrics["mse"], 0.0625)
        self.assertAlmostEqual(metrics["psnr"], 10 * math.log10(16), places=12)

    def test_ssim_matches_direct_unbiased_window_reference(self):
        rng = np.random.default_rng(193)
        a, b = rng.random((10, 12)), rng.random((10, 12))
        self.assertAlmostEqual(measure(a, b)["ssim"], reference_ssim(a, b), places=12)

    def test_invalid_metrics_inputs(self):
        good = np.zeros((7, 7))
        for bad in (np.zeros((6, 7)), np.zeros((7, 7, 1)),
                    np.full((7, 7), np.nan), np.full((7, 7), np.inf),
                    np.full((7, 7), -0.1), np.full((7, 7), 1.1)):
            with self.subTest(shape=bad.shape):
                with self.assertRaises(ValueError):
                    measure(good, bad)


if __name__ == "__main__":
    unittest.main()
