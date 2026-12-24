# Example-image provenance

Author: **Malay Patel**

All five images were created for Evo Image Studio by the original generator
[`scripts/make_examples.py`](../scripts/make_examples.py). They contain no images,
photographs, or other material copied from an external source. They are supplied under the same licence as this
project. No external image attribution is required.

| File | Construction and purpose |
| --- | --- |
| `gradient.png` | An asymmetric polynomial ramp; tests smooth, low-frequency reconstruction. |
| `disk.png` | An off-centre bright disk on a dark field; tests geometry and a hard boundary. |
| `checker.png` | Four sinusoidal periods in each direction with a smooth threshold; tests repeated high-contrast structure. |
| `rings.png` | Off-centre radial cosine rings; tests nonlinear radius and periodic structure. |
| `still_life.png` | A synthetic scene with a shaded sphere, ceramic vase, three-faced cube, occlusion, cast shadow and slight grain; tests a deliberately difficult combination of local structure and texture. This is **not a photograph**. |

The released examples are 256 × 256, 8-bit grayscale PNGs. The generator uses
pixel-centre coordinates, deterministic analytic geometry and NumPy's
`default_rng(2026)` for the still-life grain. `manifest.json` records dimensions,
the seed and SHA-256 hashes. Re-running the generator with the documented
dependencies reproduces the image bytes. Changing image size changes both
sampling and the texture field.

Run from the project directory:

```powershell
python scripts/make_examples.py
```

The evolutionary search receives the rendered image only. Fixture formulas are
not injected into the population as candidate programs or privileged initial
solutions. These small synthetic fixtures are controlled test cases, not a
representative benchmark of natural photography.
