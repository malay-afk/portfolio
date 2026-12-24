"""Aggregate saved runs without discarding weak seeds.

PSNR is summarised as the arithmetic mean of the per-seed dB values, not as the PSNR of
the mean MSE. An exact fit (MSE 0) has an empty PSNR cell, read as infinite PSNR.
"""
import csv
import math
from pathlib import Path
import statistics

ROOT = Path(__file__).resolve().parents[1]
METRICS = ("mse", "psnr", "ssim", "elapsed_seconds", "nodes", "depth")
IMAGES = ("gradient", "disk", "checker", "rings", "still_life")


def summarize(path=ROOT / "experiments/results.csv"):
    with Path(path).open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    summary = []
    for image in IMAGES:
        for method in ("studio",):
            selected = [r for r in rows if r["image"] == image and r["method"] == method]
            if not selected:
                continue
            result = {"image": image, "method": method, "seeds": len(selected)}
            for key in METRICS:
                values = []
                for r in selected:
                    if r[key] != "":
                        values.append(float(r[key]))
                    elif key == "psnr":
                        values.append(math.inf)
                    else:
                        raise ValueError(f"Blank {key} for {image} seed {r['seed']} in {path}; "
                                         "only PSNR may be blank (an exact fit)")
                if any(math.isinf(value) for value in values):
                    result[key + "_mean"], result[key + "_sd"] = math.inf, math.nan
                    continue
                result[key + "_mean"] = statistics.mean(values)
                result[key + "_sd"] = statistics.stdev(values) if len(values) > 1 else 0.0
            summary.append(result)
    return summary


if __name__ == "__main__":
    rows = summarize()
    with (ROOT / "experiments/summary.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for r in rows:
        print(f"{r['image']:12} {r['method']:6} MSE {r['mse_mean']:.6f} +/- {r['mse_sd']:.6f}; "
              f"PSNR {r['psnr_mean']:.2f}; SSIM {r['ssim_mean']:.4f}; {r['elapsed_seconds_mean']:.2f}s; nodes {r['nodes_mean']:.1f}")
