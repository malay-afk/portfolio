"""Recompute every published metric and rerender each saved program from its JSON."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
from evo_image_studio.io import render
from evo_image_studio.metrics import measure
from evo_image_studio.tree import from_dict

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=ROOT / "experiments", help="benchmark output directory to verify")
    directory = parser.parse_args().dir
    configuration = json.loads((directory / "resolved_config.json").read_text())
    with (directory / "results.csv").open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    expected = {(i, m, s) for i in configuration["images"] for m in configuration["methods"] for s in configuration["seeds"]}
    observed = {(r["image"], r["method"], int(r["seed"])) for r in rows}
    assert observed == expected and len(rows) == len(expected), "Missing or duplicated runs"
    budget = configuration["population"] * (configuration["generations"] + 1)
    hashes = {}
    for row in rows:
        path = directory / "runs" / row["image"] / row["method"] / f"seed_{row['seed']}"
        program = json.loads((path / "program.json").read_text())
        target = np.load(path / "target.npy", allow_pickle=False)
        saved = np.load(path / "reconstruction.npy", allow_pickle=False)
        rendered = render(program)
        np.testing.assert_allclose(rendered, saved, rtol=0, atol=1e-12)
        measured = measure(target, rendered)
        for metric in ("mse", "psnr", "ssim"):
            if metric == "psnr" and measured[metric] is None and row[metric] == "":
                continue  # An exact fit (MSE 0) has no finite PSNR and an empty cell.
            assert measured[metric] is not None and row[metric] != "", (path, metric, "Only the PSNR of an exact fit may be blank")
            assert abs(measured[metric] - float(row[metric])) < 1e-10, (path, metric)
        assert int(row["evaluations"]) == budget
        config = json.loads((path / "config.json").read_text())
        digest = hashlib.sha256(target.tobytes()).hexdigest()
        assert digest == config["target_sha256"]
        assert hashes.setdefault(row["image"], digest) == digest, "Preprocessing differs between runs"
        tree = from_dict(program["tree"])
        assert tree.size == int(row["nodes"]) <= config["max_nodes"]
        assert tree.depth == int(row["depth"]) <= config["max_depth"]
        with (path / "history.csv").open(newline="", encoding="utf-8") as stream:
            history = list(csv.DictReader(stream))
        assert len(history) == configuration["generations"] + 1
        assert int(history[-1]["evaluations"]) == budget
        assert abs(float(history[-1]["mse"]) - float(row["mse"])) < 1e-12
    environment = json.loads((directory / "environment.json").read_text())
    for filename, digest in environment["core_sha256"].items():
        # Hash with LF line endings so a CRLF checkout (Git on Windows) verifies the same source.
        source = (ROOT / "evo_image_studio" / filename).read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(source).hexdigest() == digest, filename
    print(f"Verified {len(rows)} runs: programs, metrics, common targets, budgets, histories, limits, and source hashes.")


if __name__ == "__main__":
    main()
