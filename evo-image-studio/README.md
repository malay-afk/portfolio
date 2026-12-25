# Evo Image Studio

**Malay Patel** · Personal project · [Live demo](https://malay-afk.github.io/portfolio/evo-image-studio/demo/) · [github.com/malay-afk](https://github.com/malay-afk)

Genetic programming and image reconstruction.

Evolve a compact mathematical program that draws a grayscale image from its
coordinates. The saved program contains an expression tree and two intensity
coefficients, so it can render again without the input image. NumPy evaluates
whole coordinate grids at once; Pillow handles images. No accounts, GPU, web
service or model download is required.

![Three seeds reveal both successful and failed checker reconstruction](experiments/figures/checker_variability.png)

## Measured result

The included benchmark runs five generated images with three seeds each (15 runs).
Every run gets the same budget of 20,608 candidate scores. Across all 15 runs the
mean normalized MSE is **0.0394**. Smooth shapes are fitted almost exactly; periodic
patterns are the weak spot. A run takes about **4.3 seconds** on average on the
recorded machine (one job at a time); timings are descriptive and depend on load.

| Image | MSE | PSNR dB | SSIM | Nodes | Time (s) |
|---|---:|---:|---:|---:|---:|
| Gradient | 0.000004 ± 0.000003 | 55.71 ± 3.94 | 0.999 ± 0.000 | 37.0 ± 5.3 | 4.33 ± 0.27 |
| Offset disk | 0.021708 ± 0.004530 | 16.70 ± 0.94 | 0.392 ± 0.092 | 20.7 ± 7.0 | 4.07 ± 0.69 |
| Checker | 0.087181 ± 0.059924 | 11.91 ± 4.79 | 0.316 ± 0.508 | 28.3 ± 8.1 | 4.53 ± 0.57 |
| Rings | 0.080063 ± 0.001214 | 10.97 ± 0.07 | 0.203 ± 0.031 | 27.7 ± 1.5 | 5.16 ± 0.64 |
| Synthetic still life | 0.007812 ± 0.000543 | 21.08 ± 0.30 | 0.544 ± 0.022 | 18.3 ± 2.1 | 3.43 ± 0.27 |

Values are **mean ± sample standard deviation**, with three seeds per image.
The exact values and all metrics are in [summary.csv](experiments/summary.csv) and
[results.csv](experiments/results.csv). The still life remains visually crude despite
its low MSE. Checker SSIM ranges from 0.012 to 0.902: showing only the successful
seed would hide the main limitation. Rings remain weak in all runs (SSIM 0.17 to 0.23).
See the [IEEE-format report](report/report.pdf) (LaTeX source: [report.tex](report/report.tex)).

## Windows quick start

Install Python 3.10 or later with `python` available on PATH, then open PowerShell
in the `evo-image-studio` folder. These commands avoid PowerShell activation-policy changes:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m evo_image_studio fit examples/disk.png --out runs/disk --seed 11
.\.venv\Scripts\python.exe -m evo_image_studio render runs/disk/program.json --out runs/disk-large.png --width 256 --height 256
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

If your installation exposes only `py`, use `py -3 -m venv .venv` for the second
command. The remaining commands are unchanged. Choose a new `--out` name when
repeating a run: existing output folders and images are protected from replacement.

Open the [live demo](https://malay-afk.github.io/portfolio/evo-image-studio/demo/) to explore the results,
or, after cloning, open [demo/index.html](demo/index.html) directly in a browser to use it
offline. Select any image and seed, drag the comparison slider, inspect metrics and expand the saved program. It displays completed runs; it
does not start training. There is no server or external script dependency.

## How it works

An immutable expression tree maps normalized coordinates `x, y ∈ [-1, 1]` to a
feature image. Eight operators keep the search language small: `add`, `sub`,
`mul`, `min`, `max`, `sin`, `abs` and `step`. Arithmetic intermediates are bounded.
For each candidate, ordinary least squares fits two scalar coefficients `a, b`:

```text
prediction(x, y) = clip(a * tree(x, y) + b, 0, 1)
selection_loss  = mean((target - prediction)^2) + 0.000002 * nodes
```

GP remains responsible for expression structure and internal constants; this
calibration only fits brightness and contrast. A constant feature receives the
target mean. Calibration minimizes error before clipping, so it need not be the
optimal clipped mapping. No pixel array or image lookup is stored in a program.

Initialization includes coordinates, a zero constant, quadratic expressions and
12 random sine expressions built on `x`, `y` or `x*x + y*y`, with frequencies in
[1, 16] and phases in [-π, π]. They are generic spatial priors and do not read
target pixels. Remaining individuals use ramped grow/full trees. This bias helps
some patterns and is explicitly part of the method, rather than hidden target
specific knowledge.

Tournament selection, three elites, subtree crossover and mixed mutation evolve
the population. Root edits are allowed. Mutation perturbs constants, changes
operators, replaces subtrees or shrinks them. Hard limits default to 63 nodes and
depth 7. Selection uses parsimony; a separate archive retains the lowest observed
full-grid MSE. A random seed fixes the search in the recorded environment.

All training pixels are evaluated. Coarse-to-fine optimization was deliberately
left out: at 48×48, a fixed grid is fast enough and avoids another objective and
normalization transition. Rendering at 256×256 resamples the learned expression;
it does not recover missing high-resolution detail.

## Command line and saved files

```powershell
.\.venv\Scripts\python.exe -m evo_image_studio --help
.\.venv\Scripts\python.exe -m evo_image_studio fit examples/gradient.png --out runs/gradient --size 48 --population 128 --generations 160 --patience 0 --seed 29
.\.venv\Scripts\python.exe -m evo_image_studio render runs/gradient/program.json --out runs/gradient-render.png
```

Default fitting uses population 96, 120 offspring generations, size 48, seed 11
and patience 50. `--patience 0` disables early stopping. Inputs are oriented using
EXIF, alpha-composited on white, converted to grayscale and resized to a square
with Lanczos. A nonsquare image will therefore change aspect ratio. Missing or
invalid input is an error, not a fallback target.

Each run saves `program.json`, `config.json`, `metrics.json`, `history.csv`, target
and reconstruction PNGs, and the exact floating-point arrays as `.npy` files.
Metrics describe those arrays before PNG rounding. JSON stores full-precision
constants and fixed calibration. Loading validates operators, arity, bounds and
schema; it never uses Python `eval` or pickle.

## Reproduce the experiments

The included benchmark uses 48×48 inputs, population 128, 160 offspring
generations, seeds 11/29/47 and no early stopping. That is 20,608 scoring requests
and 47,480,832 evaluated intensity values per run.

```powershell
.\.venv\Scripts\python.exe -m experiments.verify
.\.venv\Scripts\python.exe -m experiments.run --out experiments/recheck
.\.venv\Scripts\python.exe -m pip install -e ".[experiments]"
.\.venv\Scripts\python.exe experiments/plot_results.py
```

`experiments.verify` re-renders every saved program and recomputes all metrics from the
saved arrays; `--dir experiments/recheck` checks a rerun instead.
The report is `report/report.pdf`; rebuild it from `report/report.tex` with
`pdflatex report.tex` (run twice) inside `report/`. The plot command rebuilds the included
figures and the demo data from the included results. `--results experiments/recheck/results.csv`
plots a full rerun; this also points the demo at that run. `python -m experiments.summarize`
rebuilds summary.csv for the included benchmark. Generator: `python scripts/make_examples.py`.

MSE uses intensities in [0,1]; PSNR uses peak 1. SSIM is uniform 7×7, valid interior,
sample covariance, K1=.01 and K2=.03. It is implemented with NumPy and checked
against an independent loop reference. Exact zero MSE yields infinite PSNR,
stored as JSON `null`; no included benchmark run has this special case.

A focused 12-run initialization trial (generic spatial seeds off versus on, separate
development seeds 101/103) is kept in [experiments/development](experiments/development/README.md).
It is an exploratory comparison on two seeds, not a blinded test.

The included benchmark was produced on Linux with Python 3.10.12, NumPy 2.2.6 and
Pillow 12.3.0; figures were drawn with Matplotlib 3.10.9. An earlier execution of the same
configuration under Python 3.12.14 and NumPy 2.3.5 gave identical metrics for all 15 runs.
Seeds reproduce results within a fixed environment; floating-point and library changes can
still alter evolutionary choices. `experiments/requirements-locked.txt` lists the versions
used. The clean-install quick start was also tested with NumPy 2.5.3 and Pillow 12.3.0.

## Limits and project structure

This is a small synthetic benchmark, not a natural-image study or compression
standard. It fits and measures the same grid, so metrics do not establish
generalization. Three seeds cannot establish reliable success probabilities.
MSE rewards broad intensity agreement even when geometry is wrong. There is no
RGB support, perceptual training loss or GPU acceleration. Larger trees and
longer runs may help, but are not guaranteed to improve reconstruction.
The 20,608-score budget counts every scoring request, including elites and
unchanged offspring that are scored again in later generations, so it measures
compute rather than the number of distinct programs explored. The generic spatial
initialization was chosen in a development trial on three of the benchmark images
(disk, checker and rings, with separate seeds 101 and 103), so the benchmark is not
fully held out for that design choice.

| Folder | Purpose |
|---|---|
| `evo_image_studio/` | Trees, GP, image/program I/O, metrics and CLI |
| `tests/` | Numerical, genetic operator, metric and end-to-end tests |
| `examples/` | Fresh synthetic assets, generator hashes and provenance |
| `experiments/` | Configurations, runners, raw runs, validation and figures |
| `demo/` | Offline browser explorer of the saved runs |
| `report/` | IEEE-format paper (`report.pdf`) and its LaTeX source (`report.tex`) |
| `docs/` | Verification record |

## Attribution

MIT license, copyright 2026 Malay Patel. See [LICENSE](LICENSE),
[THIRD_PARTY.md](THIRD_PARTY.md) and [image provenance](examples/PROVENANCE.md).
All test images are generated by `scripts/make_examples.py`.
