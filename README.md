# Toby Lovick — Talks

A collection of academic presentations on Bayesian methods in cosmology, strong gravitational lensing, and related topics. Each talk lives on its own branch.

## Talks

| Branch | Topic | Venue / Date |
|--------|-------|--------------|
| [`hierarchical-lensing-group-mar-2026`](../../tree/hierarchical-lensing-group-mar-2026) | Hierarchical strong lensing | Lensing group, March 2026 |
| [`pixel-lensing-dec-2025`](../../tree/pixel-lensing-dec-2025) | Pixel lensing | December 2025 |
| [`gpu-ns-hierarchical-2025`](../../tree/gpu-ns-hierarchical-2025) | GPU-accelerated nested sampling | 2025 |
| [`FLIWORKSHOP-Nov-25`](../../tree/FLIWORKSHOP-Nov-25) | FLI workshop | November 2025 |
| [`CMB-LSS-nov-25`](../../tree/CMB-LSS-nov-25) | CMB & large-scale structure | November 2025 |

## Viewing the slides

Each talk branch contains a compiled `toby_lovick.pdf` that you can download directly — no LaTeX needed.

## Building from source

Requires a LaTeX distribution with `latexmk` and the packages listed in `toby_lovick.sty`.

```bash
git checkout <branch-name>
latexmk -pdf toby_lovick.tex
```

## Template

The presentations use a modular Beamer template. Shared assets (style files, logos, collaborator photos) live on `main`; each talk branch contains only the content changes on top of that base.

## Contact

[Toby Lovick](https://tobylovick.github.io/) — Institute of Astronomy, University of Cambridge
