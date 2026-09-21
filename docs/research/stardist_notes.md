# StarDist integration notes

## Reference

- Repository: `https://github.com/stardist/stardist`
- Local reference commit: `e80c6de700693bc228ed3c9ba1dc19c3785667ee`
- Describe output: `0.9.2-1-ge80c6de`
- License: BSD-3-Clause
- Official framework: TensorFlow/Keras

The local upstream checkout under `external/model_repositories/stardist` was used
as a read-only behavioral reference. NucleoBench contains an independent PyTorch
implementation and does not import the TensorFlow package at runtime.

## Implemented contract

The 2D model predicts a normalized per-pixel object probability and `n_rays`
radial distances. Training derives the probability target from a normalized
per-instance Euclidean distance transform and computes radial boundary targets
from integer instance masks. The loss combines binary cross entropy for object
probability with a foreground-masked radial MAE and background regularization.

Inference clips radial distances to a positive epsilon, creates polygon
candidates above the selected probability threshold, applies overlap-based
non-maximum suppression, rasterizes surviving polygons, and derives the semantic
mask from the final instance map. The evaluation-stage threshold search therefore
selects the StarDist object-probability threshold; test and prediction reuse it.
For predictable runtime at the zero endpoint of adaptive threshold search, the
implementation retains at most the 4096 highest-scoring polygon candidates per
image. This ceiling is configurable and is intended to be inactive for normal
256-by-256 nucleus patches.

## Fidelity boundary

This is a reference-aligned PyTorch port, not a bit-identical native reproduction.
It keeps the central representation and official default choices of 32 rays,
three U-Net levels, base width 32, probability/radial loss weights 1.0/0.2, and
background regularization 1e-4. The reference-aligned preset also uses 400 epochs,
a batch size of 4, and an Adam learning rate of 3e-4. The shared NucleoBench data pipeline, optimizer,
threshold selection, metric implementation, tiling, and artifact formats remain
in control so that comparisons with the other integrated models are consistent.
