"""Portable images, versioned JSON programs, and inspectable run artifacts."""

import csv
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
from .tree import from_dict


def grid(width, height):
    if isinstance(width, bool) or isinstance(height, bool) or not isinstance(width, int) or not isinstance(height, int):
        raise ValueError("Image dimensions must be integers")
    if not (7 <= width <= 2048 and 7 <= height <= 2048):
        raise ValueError("Image dimensions must be between 7 and 2048")
    return np.meshgrid(np.linspace(-1, 1, width), np.linspace(-1, 1, height))


def load_image(path, size=48):
    if isinstance(size, bool) or not isinstance(size, int) or not 7 <= size <= 256:
        raise ValueError("Training size must be an integer from 7 to 256")
    with Image.open(path) as source:
        image = ImageOps.exif_transpose(source)
        # Define alpha handling explicitly; transparent pixels use a white background.
        rgba = image.convert("RGBA")
        background = Image.new("RGBA", rgba.size, "white")
        image = Image.alpha_composite(background, rgba).convert("L")
        image = image.resize((size, size), Image.Resampling.LANCZOS)
        return np.asarray(image, dtype=np.float64) / 255.0


def save_image(path, array):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.rint(np.clip(array, 0, 1) * 255).astype(np.uint8)).save(path)


def save_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def validate_program(program):
    if not isinstance(program, dict) or type(program.get("schema_version")) is not int or program.get("schema_version") != 1 or program.get("kind") != "studio-gp":
        raise ValueError("Unsupported reconstruction program schema")
    node = from_dict(program.get("tree"))
    for key in ("scale", "offset"):
        value = program.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or abs(value) > 1e12 or not math.isfinite(value):
            raise ValueError(f"Invalid {key}")
    shape = program.get("training_shape")
    if not isinstance(shape, list) or len(shape) != 2:
        raise ValueError("Missing training shape")
    grid(shape[1], shape[0])
    return node


def load_program(path):
    path = Path(path)
    if path.stat().st_size > 100_000:
        raise ValueError("Program file is too large")
    try:
        program = json.loads(path.read_text(encoding="utf-8"))
        validate_program(program)
    except (RecursionError, json.JSONDecodeError) as error:
        raise ValueError("Malformed program JSON") from error
    return program


def render(program, width=None, height=None):
    node = validate_program(program)
    h, w = program["training_shape"]
    x, y = grid(w if width is None else width, h if height is None else height)
    return np.clip(program["scale"] * node.evaluate(x, y) + program["offset"], 0, 1)


def save_run(directory, result, target, config):
    """Caller must reserve a new directory; never erase existing results."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    save_json(directory / "program.json", result["program"])
    save_json(directory / "config.json", config)
    metrics = {k: result[k] for k in ("mse", "psnr", "ssim", "elapsed_seconds", "nodes", "depth", "evaluations", "best_generation", "stop_reason")}
    save_json(directory / "metrics.json", metrics)
    save_image(directory / "target.png", target)
    save_image(directory / "reconstruction.png", result["reconstruction"])
    # Keep exact arrays: metrics describe these, while PNGs are 8-bit previews.
    np.save(directory / "reconstruction.npy", result["reconstruction"], allow_pickle=False)
    np.save(directory / "target.npy", target, allow_pickle=False)
    history = result["history"]
    with (directory / "history.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(history[0]))
        writer.writeheader()
        writer.writerows(history)
