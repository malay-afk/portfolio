"""Run the fixed-budget benchmark serially, saving every seed and configuration.

Do not run concurrent jobs: wall-clock timings assume one job at a time.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import platform
import random
import sys
from datetime import datetime, timezone

import numpy as np
from PIL import __version__ as pillow_version
from evo_image_studio.gp import Config, evolve
from evo_image_studio.io import load_image, save_json, save_run

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["method", "image", "seed", "mse", "psnr", "ssim", "elapsed_seconds", "nodes", "depth", "evaluations", "best_generation", "stop_reason"]


def source_sha256(path):
    """Fingerprint a source file independently of its line endings."""
    # Hash with LF line endings, as verify.py does, so a CRLF copy gives the same digest.
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def core_sha256(directory):
    """Fingerprint every Python source file directly inside a directory."""
    return {p.name: source_sha256(p) for p in sorted(directory.glob("*.py"))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "experiments/benchmark.json")
    parser.add_argument("--out", type=Path, default=ROOT / "experiments")
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf-8"))
    methods = config["methods"]
    jobs = [(image, method, seed) for image in config["images"] for seed in config["seeds"] for method in methods]
    random.Random(config["order_seed"]).shuffle(jobs)
    # Fail before computation if any target output would be overwritten.
    if (args.out / "results.csv").exists() or (args.out / "runs").exists():
        parser.error("Output already contains a benchmark. Choose a fresh --out directory.")
    args.out.mkdir(parents=True, exist_ok=True)
    save_json(args.out / "resolved_config.json", {**config, "methods": methods})
    save_json(args.out / "environment.json", {
        "python": platform.python_version(), "numpy": np.__version__, "pillow": pillow_version,
        "platform": platform.system(), "release": platform.release(), "machine": platform.machine(),
        "processor": platform.processor(), "started_utc": datetime.now(timezone.utc).isoformat(),
        "timing": "Serial shuffled order; perf_counter wall time; excludes image loading, metrics, and file writes",
        "jobs": [{"image": i, "method": m, "seed": s} for i, m, s in jobs],
        "core_sha256": core_sha256(ROOT / "evo_image_studio")})
    with (args.out / "results.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        stream.flush()
        for number, (image, method, seed) in enumerate(jobs, 1):
            target = load_image(ROOT / "examples" / f"{image}.png", config["size"])
            print(f"[{number}/{len(jobs)}] {image} / {method} / seed {seed}", flush=True)
            run_config = {"method": method, "image": image, "seed": seed, "size": config["size"],
                          "population": config["population"], "generations": config["generations"],
                          "input_sha256": hashlib.sha256((ROOT / "examples" / f"{image}.png").read_bytes()).hexdigest(),
                          "target_sha256": hashlib.sha256(target.tobytes()).hexdigest(),
                          "sampled_pixel_values_per_candidate": int(target.size)}
            settings = Config(seed=seed, population=config["population"], generations=config["generations"], **config["studio"])
            result = evolve(target, settings)
            run_config.update(settings.as_dict())
            save_run(args.out / "runs" / image / method / f"seed_{seed}", result, target, run_config)
            row = {"method": method, "image": image, "seed": seed,
                   **{key: result[key] for key in FIELDS[3:]}}
            writer.writerow(row)
            stream.flush()
            print(f"  MSE {result['mse']:.6f}; SSIM {result['ssim']:.4f}; "
                  f"{result['elapsed_seconds']:.2f}s; {result['nodes']} nodes", flush=True)
    print(f"Saved {len(jobs)} complete runs to {args.out}", flush=True)


if __name__ == "__main__":
    main()
