"""Reproduce the focused initialization trial on separate development seeds."""
import argparse
from pathlib import Path
from evo_image_studio.gp import Config, evolve
from evo_image_studio.io import load_image, save_json, save_run

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Choose a new output directory")
    rows = []
    for image in ("checker", "rings", "disk"):
        for seed in (101, 103):
            for spatial in (False, True):
                config = Config(population=96, generations=100, seed=seed, patience=0, spatial_init=spatial)
                target = load_image(ROOT / "examples" / f"{image}.png", 48)
                result = evolve(target, config)
                save_run(args.out / image / str(seed) / str(spatial), result, target, config.as_dict())
                row = dict(image=image, seed=seed, spatial_init=spatial, mse=result["mse"], ssim=result["ssim"], seconds=result["elapsed_seconds"])
                rows.append(row)
                print(row, flush=True)
    save_json(args.out / "results.json", rows)


if __name__ == "__main__":
    main()
