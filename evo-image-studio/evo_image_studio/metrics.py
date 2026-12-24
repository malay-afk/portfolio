"""Metrics on continuous normalized grayscale intensities, not PNG rounding."""

import math
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


def measure(target, prediction):
    a, b = np.asarray(target, dtype=np.float64), np.asarray(prediction, dtype=np.float64)
    if a.shape != b.shape or a.ndim != 2 or min(a.shape) < 7:
        raise ValueError("Metrics need matching grayscale arrays at least 7 by 7")
    if not (np.isfinite(a).all() and np.isfinite(b).all()):
        raise ValueError("Metrics require finite intensities")
    if min(a.min(), b.min()) < 0 or max(a.max(), b.max()) > 1:
        raise ValueError("Metrics require intensities in [0, 1]")
    mse = float(np.mean((a - b) ** 2))
    # Uniform 7x7 windows, valid interior, sample covariance (N / (N - 1)).
    # This matches structural_similarity's default grayscale window convention.
    wa, wb = sliding_window_view(a, (7, 7)), sliding_window_view(b, (7, 7))
    axes = (-1, -2)
    ma, mb = wa.mean(axis=axes), wb.mean(axis=axes)
    va = np.maximum(0, (np.mean(wa * wa, axis=axes) - ma * ma) * 49 / 48)
    vb = np.maximum(0, (np.mean(wb * wb, axis=axes) - mb * mb) * 49 / 48)
    cov = (np.mean(wa * wb, axis=axes) - ma * mb) * 49 / 48
    ssim = float(np.mean(((2 * ma * mb + 0.01**2) * (2 * cov + 0.03**2)) /
                         ((ma * ma + mb * mb + 0.01**2) * (va + vb + 0.03**2))))
    # Infinity is represented as null in strict JSON; CLI/report label it exact.
    return {"mse": mse, "psnr": None if mse == 0 else -10 * math.log10(mse), "ssim": ssim}
