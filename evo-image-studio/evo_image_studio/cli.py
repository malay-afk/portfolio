"""Command line interface; outputs go only to explicitly selected new paths."""

import argparse
from pathlib import Path
from .gp import Config, evolve
from .io import load_image, load_program, render, save_image, save_run


def main(argv=None):
    parser = argparse.ArgumentParser(description="Evolve a grayscale image as a compact mathematical program.")
    commands = parser.add_subparsers(dest="command", required=True)
    fit = commands.add_parser("fit", help="Evolve from an image and save a complete run")
    fit.add_argument("image", type=Path)
    fit.add_argument("--out", type=Path, default=Path("runs/latest"))
    fit.add_argument("--size", type=int, default=48, help="Square training resolution, 7..256 (default: 48)")
    fit.add_argument("--seed", type=int, default=11)
    fit.add_argument("--population", type=int, default=96)
    fit.add_argument("--generations", type=int, default=120)
    fit.add_argument("--max-depth", type=int, default=7)
    fit.add_argument("--max-nodes", type=int, default=63)
    fit.add_argument("--patience", type=int, default=50, help="Generations without MSE improvement; 0 disables")
    fit.add_argument("--quiet", action="store_true")
    draw = commands.add_parser("render", help="Render a saved program without the input image")
    draw.add_argument("program", type=Path)
    draw.add_argument("--out", type=Path, default=Path("render.png"))
    draw.add_argument("--width", type=int)
    draw.add_argument("--height", type=int)
    args = parser.parse_args(argv)
    try:
        if args.out.exists():
            raise ValueError(f"Output already exists: {args.out}. Choose a new --out path.")
        if args.command == "render":
            save_image(args.out, render(load_program(args.program), args.width, args.height))
            print(f"Rendered {args.out}")
            return
        target = load_image(args.image, args.size)
        config = Config(**{key: getattr(args, key) for key in
                          ("seed", "population", "generations", "max_depth", "max_nodes", "patience")})

        def progress(row):
            if not args.quiet and (row["generation"] % 10 == 0 or row["generation"] == args.generations):
                print(f"Generation {row['generation']:4d} | MSE {row['mse']:.6f} | "
                      f"nodes {row['nodes']:3d} | {row['elapsed_seconds']:.1f}s", flush=True)

        result = evolve(target, config, progress)
        save_run(args.out, result, target, {**config.as_dict(), "size": args.size,
                                         "image": args.image.name, "preprocessing": "EXIF orientation, white alpha, L, square Lanczos, /255"})
        psnr = "infinite" if result["psnr"] is None else f"{result['psnr']:.2f} dB"
        print(f"Saved {args.out} | MSE {result['mse']:.6f} | PSNR {psnr} | "
              f"SSIM {result['ssim']:.4f} | {result['stop_reason']}")
    except (OSError, ValueError) as error:
        parser.exit(2, f"Error: {error}\n")
