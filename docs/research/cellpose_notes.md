# Cellpose v3 integration notes

## Pinned reference

- Repository: <https://github.com/MouseLand/cellpose>
- Local read-only checkout: `external/model_repositories/cellpose`
- Selected release: `v3.1.1.3`
- Commit: `e6eec1537501436c48a2c75d23f2aa61f8d715fd`
- License: BSD-3-Clause
- Framework: PyTorch

The selected baseline is the classic CPnet generation, not Cellpose v4 CP-SAM. This preserves the method represented in the thesis as a learned vector-field instance segmentation approach and keeps it methodologically distinct from the transformer-based CellViT baseline.

## Preserved method contract

- residual CPnet encoder-decoder with the official `[nchan, 32, 64, 128, 256]` channel layout;
- normalized global style vector injected into decoder blocks;
- two-channel Y/X flow prediction and one-channel cell-probability logit;
- per-instance diffusion-flow target generation;
- MSE against five-times-scaled flows, divided by two;
- binary cross-entropy cell-probability loss;
- Euler flow integration, convergence histogram, minimum-size filtering and optional flow-consistency rejection.

The NucleoBench architecture has all 313 state-dictionary entries required by the pinned official CPnet and accepts its state dictionary with strict loading when `in_channels` matches the checkpoint. This was checked with the official two-channel CPnet as well as the three-channel RGB variant. With identical random weights and input, the direct outputs and style vector agree exactly in the tested CPU forward pass.

The reference-aligned NucleoBench preset uses three RGB channels for training on histology data. The published Cellpose v3 checkpoints normally use two selected input channels, so an official-checkpoint experiment additionally requires a documented RGB-to-Cellpose channel-selection and normalization adapter; changing only `in_channels` is not sufficient for a defensible reproduction.

## Integration points

- Architecture: `models/cellpose.py`
- Target generation: `pipeline/training/cellpose_targets.py`
- Loss: `pipeline/training/trainer.py`
- Decoder: `pipeline/decoding/cellpose.py`
- Flow dynamics: `pipeline/postprocessing/cellpose.py`
- Reference-aligned preset: `config/benchmark_presets/cellpose_v3_reference_aligned.json`

## Current fidelity and remaining gaps

The current integration is `reference_aligned`, not `native_reproduction`.

1. Add the official two-channel input preprocessing and validate an official v3 CPnet checkpoint end to end.
2. Compare diffusion-flow targets numerically with the official Numba implementation on representative masks.
3. Compare convergence masks and flow-quality rejection against official Cellpose dynamics.
4. Add Cellpose percentile normalization as a selectable input-normalization strategy.
5. Add diameter-based rescaling and record the physical-scale policy used by each dataset.
6. Reproduce official random rotation, resizing and channel augmentation.
7. Add selectable optimizer and learning-rate schedule support before claiming native training parity; the current common trainer uses Adam.
8. Benchmark complete original images with the official tiling and augmentation-at-inference settings where relevant.

Cellpose v4 CP-SAM remains a separate possible future generalist/pretrained model and must not be reported as the same benchmark subject.
