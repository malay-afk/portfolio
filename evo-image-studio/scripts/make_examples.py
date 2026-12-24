"""Create the project's original, deterministic, redistributable test images.

Run from any directory: python scripts/make_examples.py
Only NumPy and Pillow are required. No external assets are read.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
TEXTURE_SEED = 2026


def make_images(size: int = 256) -> dict[str, np.ndarray]:
    """Return grayscale images on [0, 1] sampled at pixel centers."""
    if size < 32 or size > 4096:
        raise ValueError("size must be between 32 and 4096")
    v, u = np.meshgrid((np.arange(size) + 0.5) / size,
                       (np.arange(size) + 0.5) / size, indexing="ij")
    x, y = 2 * u - 1, 2 * v - 1
    images = {
        "gradient": 0.1 + 0.48 * u + 0.24 * v + 0.12 * u * v,
        "disk": np.where((x + 0.18) ** 2 + (y - 0.12) ** 2 < 0.47 ** 2,
                         0.88, 0.16),
        "checker": 0.5 + 0.43 * np.tanh(
            5 * np.sin(8 * np.pi * u) * np.sin(8 * np.pi * v)),
        "rings": 0.5 + 0.43 * np.cos(
            5 * np.pi * np.sqrt((x + 0.13) ** 2 + (y - 0.07) ** 2)),
    }

    # A freshly composed procedural still life: floor, cube, vase and sphere.
    # Depth ordering, hard edges, cast shadows and stochastic texture make it
    # deliberately less compatible with a compact global expression tree.
    rng = np.random.default_rng(TEXTURE_SEED)
    grain = rng.normal(0, 0.007, (size, size))
    scene = 0.74 - 0.12 * v + 0.025 * np.sin(4.4 * u + 1.1 * v)
    floor = v > 0.64
    scene = np.where(floor, 0.54 + 0.16 * (v - 0.64), scene)
    scene += grain
    shadow = np.exp(-(((u - 0.56) / 0.33) ** 2
                       + ((v - 0.78) / 0.045) ** 2))
    scene -= 0.23 * shadow

    def polygon_mask(points: list[tuple[float, float]]) -> np.ndarray:
        from PIL import ImageDraw
        mask = Image.new("L", (size, size))
        ImageDraw.Draw(mask).polygon([(int(px * size), int(py * size))
                                     for px, py in points], fill=255)
        return np.asarray(mask) > 0

    # Three cube faces, placed behind the other objects.
    faces = [
        ([(0.62, 0.48), (0.81, 0.42), (0.94, 0.51), (0.75, 0.58)], 0.79),
        ([(0.62, 0.48), (0.75, 0.58), (0.75, 0.78), (0.62, 0.68)], 0.51),
        ([(0.75, 0.58), (0.94, 0.51), (0.94, 0.71), (0.75, 0.78)], 0.32),
    ]
    for points, value in faces:
        mask = polygon_mask(points)
        scene[mask] = (value - 0.08 * (v - 0.5) + grain)[mask]

    # Curved ceramic vase with a narrow neck, lit from upper left.
    vase_height = (v - 0.27) / 0.50
    half_width = (0.036 + 0.067 * np.exp(-((vase_height - 0.69) / 0.28) ** 2)
                  + 0.016 * np.exp(-((vase_height - 0.03) / 0.06) ** 2))
    horizontal = (u - 0.43) / half_width
    vase = (v >= 0.27) & (v < 0.77) & (np.abs(horizontal) < 1)
    curvature = np.sqrt(np.maximum(0, 1 - horizontal * horizontal))
    ceramic = (0.20 + 0.40 * curvature - 0.19 * horizontal
               + 0.13 * np.exp(-((horizontal + 0.38) / 0.15) ** 2))
    scene[vase] = (ceramic + 0.3 * grain)[vase]
    mouth = ((u - 0.43) / 0.052) ** 2 + ((v - 0.271) / 0.009) ** 2 < 1
    scene[mouth] = 0.15

    # Foreground sphere; an analytic normal field produces continuous shading.
    nx, ny = (u - 0.25) / 0.135, (v - 0.72) / 0.135
    radius2 = nx * nx + ny * ny
    sphere = radius2 < 1
    nz = np.sqrt(np.maximum(0, 1 - radius2))
    diffuse = np.maximum(0, -0.42 * nx - 0.57 * ny + 0.70 * nz)
    ball = 0.10 + 0.73 * diffuse + 0.12 * diffuse ** 25
    scene[sphere] = (ball + 0.2 * grain)[sphere]
    images["still_life"] = scene
    return {name: np.clip(values, 0, 1) for name, values in images.items()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, default=256)
    parser.add_argument("--output", type=Path, default=ROOT / "examples")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    manifest = {"size": args.size, "texture_seed": TEXTURE_SEED,
                "generator": "scripts/make_examples.py", "images": {}}
    for name, values in make_images(args.size).items():
        output = args.output / f"{name}.png"
        Image.fromarray(np.rint(values * 255).astype(np.uint8)).save(output,
                                                                  optimize=False)
        manifest["images"][output.name] = hashlib.sha256(output.read_bytes()).hexdigest()
        print(output.name)
    (args.output / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
