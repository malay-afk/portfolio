"""Build static experimental figures and the offline visual demo.

Usage: python experiments/plot_results.py [--results experiments/results.csv]
Requires the optional matplotlib dependency; all inputs are saved run artifacts.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
IMAGE_ORDER = ["gradient", "disk", "checker", "rings", "still_life"]
LABELS = {"gradient": "Asymmetric gradient", "disk": "Offset disk",
          "checker": "Periodic checker", "rings": "Radial rings",
          "still_life": "Synthetic still life"}
METHOD = "studio"
METHOD_LABELS = {METHOD: "Evo Image Studio"}
COLOR = "#1c6485"
METRICS = ["mse", "psnr", "ssim", "elapsed_seconds", "nodes", "depth", "evaluations"]


def load_results(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError(f"No experiment rows in {path}")
    identities = set()
    for row in rows:
        row["image"] = Path(row["image"]).stem
        row["seed"] = int(row["seed"])
        identity = (row["image"], row["method"], row["seed"])
        if identity in identities:
            raise ValueError(f"Duplicate experimental run: {identity}")
        identities.add(identity)
        if row["image"] not in IMAGE_ORDER or row["method"] != METHOD:
            raise ValueError(f"Unknown experimental condition: {identity}")
        for key in METRICS:
            # An exact fit stores PSNR as an empty cell; treat it as infinite.
            row[key] = math.inf if key == "psnr" and row[key] == "" else float(row[key])
    return rows


def run_path(root: Path, row: dict) -> Path:
    return root / "runs" / row["image"] / row["method"] / f"seed_{row['seed']}"


def save_figure(fig: plt.Figure, directory: Path, stem: str) -> None:
    for suffix in ("png", "svg"):
        fig.savefig(directory / f"{stem}.{suffix}", dpi=180,
                    bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def finish_axes(axis: plt.Axes) -> None:
    axis.spines[["top", "right"]].set_visible(False)
    axis.spines[["left", "bottom"]].set_color("#bbc6cd")
    axis.grid(axis="y", color="#e0e5e8", linewidth=0.65)
    axis.set_axisbelow(True)


def show(axis: plt.Axes, path: Path) -> None:
    with Image.open(path) as picture:
        axis.imshow(np.asarray(picture.convert("L")), cmap="gray", vmin=0,
                    vmax=255, interpolation="nearest")
    axis.set_xticks([])
    axis.set_yticks([])
    for spine in axis.spines.values():
        spine.set_color("#d5dce0")


def gallery(rows: list[dict], root: Path, output: Path, seed: int) -> None:
    lookup = {(r["image"], r["seed"]): r for r in rows}
    fig, axes = plt.subplots(len(IMAGE_ORDER), 2, figsize=(7.2, 14.2))
    fig.suptitle("Reconstructing images with expression trees", x=0.07,
                 ha="left", y=0.992, fontsize=18, fontweight="bold")
    fig.text(0.07, 0.957, f"Fixed seed {seed} for every image", color="#596a76", fontsize=11)
    for column, title in enumerate(["Target", "Evo Image Studio"]):
        axes[0, column].set_title(title, fontsize=12, pad=12, fontweight="bold")
    for i, name in enumerate(IMAGE_ORDER):
        row = lookup.get((name, seed))
        if row is None:
            raise ValueError(f"Missing fixed-seed example: {name}, {seed}")
        show(axes[i, 0], run_path(root, row) / "target.png")
        axes[i, 0].set_xlabel(LABELS[name], fontsize=10, labelpad=7)
        show(axes[i, 1], run_path(root, row) / "reconstruction.png")
        axes[i, 1].set_xlabel(f"MSE {row['mse']:.3g}  ·  PSNR {row['psnr']:.1f} dB\n"
                              f"SSIM {row['ssim']:.3f}  ·  {row['nodes']:.0f} nodes",
                              fontsize=10, labelpad=7)
    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.07, top=0.915,
                        wspace=0.12, hspace=0.35)
    fig.text(0.07, 0.01, "Metrics use the saved program’s floating-point output; PNG previews are rounded to 8-bit grayscale.",
             fontsize=8.5, color="#596a76")
    save_figure(fig, output, f"gallery_seed{seed}")


def report_examples(rows, root, output):
    lookup = {(r["image"], r["seed"]): r for r in rows}
    fig, axes = plt.subplots(2, 2, figsize=(6, 6.5))
    for i, name in enumerate(("disk", "still_life")):
        row = lookup[(name, 11)]
        for j, filename in enumerate(("target.png", "reconstruction.png")):
            show(axes[i, j], run_path(root, row) / filename)
            if i == 0:
                axes[i, j].set_title("Target" if j == 0 else "Evo Image Studio", fontsize=12)
            axes[i, j].set_xlabel(LABELS[name] if j == 0 else f"MSE {row['mse']:.4f} | SSIM {row['ssim']:.3f}", fontsize=10)
    fig.subplots_adjust(left=0.025, right=0.98, bottom=0.065, top=0.92, wspace=0.2, hspace=0.3)
    save_figure(fig, output, "report_examples")
    fig, axes = plt.subplots(1, 4, figsize=(11, 3.3))
    for axis, seed in zip(axes, (None, 11, 29, 47)):
        row = lookup[("checker", 11 if seed is None else seed)]
        show(axis, run_path(root, row) / ("target.png" if seed is None else "reconstruction.png"))
        axis.set_title("Target" if seed is None else f"Seed {seed}")
        if seed is not None:
            axis.set_xlabel(f"SSIM {row['ssim']:.3f}", fontsize=11)
    fig.subplots_adjust(left=0.015, right=0.985, bottom=0.15, top=0.87, wspace=0.14)
    save_figure(fig, output, "checker_variability")


def history(path: Path) -> tuple[np.ndarray, np.ndarray]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        records = list(csv.DictReader(handle))
    if not records:
        raise ValueError(f"Empty convergence history: {path}")
    metric = next((name for name in ("full_mse", "validation_mse", "mse")
                   if name in records[0]), None)
    if metric is None or "evaluations" not in records[0]:
        raise ValueError(f"History needs evaluations and full_mse: {path}")
    xs = np.asarray([float(r["evaluations"]) for r in records])
    ys = np.asarray([float(r[metric]) for r in records])
    order = np.argsort(xs, kind="stable")
    return xs[order], ys[order]


def convergence(rows: list[dict], root: Path, output: Path) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(13.4, 8.6), sharey=True)
    fig.suptitle("Search progress at a common image resolution", x=0.065,
                 ha="left", y=0.97, fontsize=19, fontweight="bold")
    for axis, name in zip(axes.flat, IMAGE_ORDER):
        series = [history(run_path(root, r) / "history.csv")
                  for r in rows if r["image"] == name]
        if not series:
            continue
        # Forward-fill the last observed incumbent so all seeds share one grid.
        end = max(r["evaluations"] for r in rows if r["image"] == name)
        grid = np.unique(np.concatenate([x for x, _ in series] + [np.asarray([end])]))
        start = max(x[0] for x, _ in series)
        grid = grid[grid >= start]
        values = np.stack([y[np.clip(np.searchsorted(x, grid, side="right") - 1,
                                      0, len(y) - 1)] for x, y in series])
        axis.plot(grid, values.mean(axis=0), color=COLOR, linewidth=1.9)
        axis.fill_between(grid, values.min(axis=0), values.max(axis=0),
                          color=COLOR, alpha=0.14, linewidth=0)
        axis.set_yscale("log")
        axis.set_title(LABELS[name], loc="left", fontweight="bold", pad=11)
        axis.set_xlabel("Candidate evaluations")
        axis.ticklabel_format(axis="x", style="sci", scilimits=(4, 4))
        finish_axes(axis)
    axes[0, 0].set_ylabel("Full-resolution MSE (log scale)")
    axes[1, 0].set_ylabel("Full-resolution MSE (log scale)")
    axes[1, 2].axis("off")
    axes[1, 2].text(0.05, 0.90,
                    "How to read this figure\n\n"
                    "Line: mean across random seeds.\n"
                    "Shading: minimum–maximum spread,\n"
                    "not a confidence interval.\n\n"
                    "Every panel uses the same MSE scale.\n"
                    "Evaluation count measures search effort;\n"
                    "candidate costs can differ by tree size.",
                    va="top", fontsize=10.4, linespacing=1.5, color="#596a76")
    fig.subplots_adjust(left=0.075, right=0.97, top=0.89, bottom=0.08,
                        hspace=0.45, wspace=0.24)
    save_figure(fig, output, "convergence")


def quality(rows: list[dict], output: Path) -> None:
    fig, axis = plt.subplots(figsize=(11, 6.2))
    fig.suptitle("Reconstruction error across the five test images", x=0.08,
                 ha="left", y=0.98, fontsize=19, fontweight="bold")
    groups = [[r["mse"] for r in rows if r["image"] == name] for name in IMAGE_ORDER]
    if any(not group for group in groups):
        raise ValueError("Missing result group")
    means = np.asarray([np.mean(group) for group in groups])
    deviations = np.asarray([np.std(group, ddof=1) if len(group) > 1 else 0
                             for group in groups])
    centers = np.arange(len(IMAGE_ORDER))
    axis.bar(centers, means, width=0.5, color=COLOR, alpha=0.88, edgecolor=COLOR)
    axis.errorbar(centers, means, yerr=deviations, fmt="none", ecolor="#26343e",
                  capsize=4, linewidth=1)
    for pos, value, spread in zip(centers, means, deviations):
        axis.annotate(f"{value:.3g}", (pos, value + spread), xytext=(0, 7),
                      textcoords="offset points", ha="center", fontsize=9)
    axis.set_xticks(centers, [LABELS[name].replace(" ", "\n", 1) for name in IMAGE_ORDER])
    axis.set_ylabel("Mean squared error · intensities in [0, 1]")
    finish_axes(axis)
    axis.margins(y=0.23)
    lower, upper = axis.get_ylim()
    axis.set_ylim(min(0, lower), upper)
    fig.text(0.08, 0.025, "Bars: arithmetic mean over seeds. Whiskers: ±1 sample standard deviation (not confidence intervals). Lower is better.",
             fontsize=9.4, color="#596a76")
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.17, top=0.88)
    save_figure(fig, output, "quality_overview")


def efficiency(rows: list[dict], output: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13.0, 5.6))
    fig.suptitle("Runtime and final program size", x=0.07, ha="left", y=0.985,
                 fontsize=19, fontweight="bold")
    for axis, key, title in zip(axes, ["elapsed_seconds", "nodes"],
                                ["Optimization time (seconds)", "Final program nodes"]):
        groups = [[r[key] for r in rows if r["image"] == name] for name in IMAGE_ORDER]
        means = [np.mean(group) for group in groups]
        sd = [np.std(group, ddof=1) if len(group) > 1 else 0 for group in groups]
        centers = np.arange(len(IMAGE_ORDER))
        axis.barh(centers, means, height=0.5, color=COLOR, alpha=0.88)
        axis.errorbar(means, centers, xerr=sd, fmt="none", ecolor="#26343e",
                      capsize=3, linewidth=1)
        axis.set_yticks(centers, [LABELS[name] for name in IMAGE_ORDER])
        axis.invert_yaxis()
        axis.set_xlabel(title)
        finish_axes(axis)
        axis.grid(axis="y", visible=False)
        axis.grid(axis="x", color="#e0e5e8", linewidth=0.65)
        axis.set_xlim(left=0)
    fig.text(0.07, 0.025, "Bars: arithmetic mean over seeds. Whiskers: ±1 sample standard deviation. Runtime depends on the measured machine and software.",
             fontsize=9.2, color="#596a76")
    fig.subplots_adjust(left=0.15, right=0.975, bottom=0.16, top=0.87, wspace=0.64)
    save_figure(fig, output, "runtime_and_size")


def build_demo(rows: list[dict], root: Path) -> None:
    destination = ROOT / "demo" / "manifest.js"
    demo_rows = []
    for row in rows:
        directory = run_path(root, row)
        # Demo links are portable and require the result directory inside ROOT.
        relative = "../" + directory.relative_to(ROOT).as_posix()
        program = json.loads((directory / "program.json").read_text(encoding="utf-8-sig"))
        metrics = {key: None if isinstance(row[key], float) and math.isinf(row[key]) else row[key]
                   for key in ["image", "method", "seed", *METRICS]}
        demo_rows.append({**metrics, "path": relative, "program": program})
    payload = {"images": IMAGE_ORDER, "labels": LABELS, "methods": METHOD_LABELS,
               "runs": demo_rows}
    destination.parent.mkdir(parents=True, exist_ok=True)
    # A script assignment works under file:// without fetch or a local server.
    destination.write_text("window.EVO_RESULTS = " + json.dumps(payload, indent=2,
                                                               allow_nan=False) + ";\n",
                           encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=ROOT / "experiments" / "results.csv")
    parser.add_argument("--seed", type=int, default=11, help="fixed gallery seed")
    args = parser.parse_args()
    path = args.results.resolve()
    rows = load_results(path)
    directory = path.parent / "figures"
    directory.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                         "text.color": "#1c2e3a", "axes.labelcolor": "#344956",
                         "xtick.color": "#596a76", "ytick.color": "#596a76",
                         "svg.fonttype": "none", "figure.facecolor": "#ffffff"})
    gallery(rows, path.parent, directory, args.seed)
    convergence(rows, path.parent, directory)
    quality(rows, directory)
    efficiency(rows, directory)
    report_examples(rows, path.parent, directory)
    build_demo(rows, path.parent)
    print(f"Wrote figures to {directory}")
    print("Updated demo/manifest.js; open demo/index.html in a browser.")


if __name__ == "__main__":
    main()
