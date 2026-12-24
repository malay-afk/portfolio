# Verification record

Last updated 19 December 2026.

## Implemented and exercised

- All 40 unittest cases pass (`python -m unittest discover -s tests`), including the
  complete CLI workflow, deterministic programs and pixel arrays, numerical limits,
  malformed program rejection, an independent SSIM reference, and a tiny node-budget
  regression. They also check that source hashes do not depend on line endings, that
  `experiments.verify` handles `--dir` and blank metric cells correctly on a tiny generated
  run, and that every file listed in `MANIFEST.sha256` matches its recorded hash.
- The README quick-start disk fit (`fit examples/disk.png --seed 11`) runs to completion
  with MSE 0.016172, PSNR 17.91 dB and SSIM 0.4530. It uses different defaults from the
  fixed-budget benchmark.
- The benchmark was rerun from scratch on Linux (Python 3.10.12, NumPy 2.2.6, Pillow 12.3.0).
  All 15 runs reproduced the MSE, PSNR, SSIM, node count, depth and best-generation values
  of an earlier execution under Python 3.12.14 and NumPy 2.3.5 exactly; only wall-clock
  times differ.
- `python -m experiments.verify` re-renders all 15 saved programs and recomputes MSE, PSNR
  and SSIM from the exact arrays. It checks target hashes, evaluation budgets, history
  endings, tree limits and the hashes of the core source files.
- A clean virtual-environment install with `pip install -e .` succeeded on Python 3.12.14,
  NumPy 2.5.3 and Pillow 12.3.0 (recorded 24 September 2026).
- Generator outputs were regenerated and matched the documented PNG hashes.

## Scope and limitations

These checks establish implementation behavior and the integrity of the included
measurements. They do not establish good reconstruction for every input, exact
cross-platform stochastic trajectories, a speed advantage, natural-image generalization
or a compression advantage.
