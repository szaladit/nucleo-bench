# HoVer-Net integration notes

## Upstream reference

- Repository: <https://github.com/vqdang/hover_net>
- Local read-only checkout: `external/model_repositories/hover_net`
- Pinned commit: `67e2ce5e3f1a64a2ece77ad1c24233653a9e0901`
- License: MIT
- Official framework: PyTorch
- Paper: *HoVer-Net: Simultaneous Segmentation and Classification of Nuclei in Multi-Tissue Histology Images*

The official repository reports the following segmentation results on CoNSeP for its PyTorch implementation:

| Metric | Reported value |
| --- | ---: |
| Dice | 0.8504 |
| PQ | 0.5464 |
| AJI | 0.6009 |

These values are reproduction targets, not current NucleoBench results.

## Preserved model contract

The NucleoBench integration preserves the official segmentation-only model structure and checkpoint parameter names:

- pre-activation ResNet-50-style encoder;
- separate two-class nuclear-pixel (NP) and two-channel horizontal/vertical (HV) decoder branches;
- `original` geometry with `270 x 270` input and `80 x 80` output;
- `fast` geometry with `256 x 256` input and `164 x 164` output;
- per-instance normalized horizontal and vertical regression targets;
- NP cross-entropy plus Dice loss;
- HV MSE plus focused gradient MSE (MSGE) loss;
- Sobel-derived boundary response, marker construction and watershed instance reconstruction.

NucleoBench normalizes uint8 RGB images to `[0, 1]` in its shared input adapter. The upstream model performs the equivalent division inside `forward`. A state-dictionary and forward-equivalence check against the pinned upstream checkout found all 632 state keys identical and zero output difference for uint8-derived inputs when both models used the same weights.

## NucleoBench integration points

- Architecture: `models/hovernet.py`
- Registry and GUI schema: `models/model_factory.py`
- Target generation: `pipeline/training/hovernet_targets.py`
- Loss integration: `pipeline/training/trainer.py`
- Decoder: `pipeline/decoding/hovernet.py`
- Postprocessing: `pipeline/postprocessing/hovernet.py`
- Reference-aligned preset: `config/benchmark_presets/hovernet_consep_reference_aligned.json`

The common pipeline crops semantic and instance ground truth to the model-native output region during patch evaluation. Whole-image prediction selects the reusable `center_valid` strategy from the shared tiling registry. It uses reflected border padding, a regular stride-aligned output grid, valid-center stitching, and a final crop to the source shape. The last tile is not moved independently to the image edge, matching the official HoVer-Net tiling principle. This logic contains no HoVer-Net-specific branch: future cropped-output models can select the same strategy using `tiling_strategy`, `tile_size`, `tile_output_size`, `tile_stride`, and `tile_padding_mode`.

## Current fidelity and remaining gaps

The current state is `reference_aligned`, not `native_reproduction`. Before comparing against the reported CoNSeP result, the following differences must be resolved or quantified:

1. Obtain and verify the official segmentation-only CoNSeP checkpoint or the official ImageNet pre-activation ResNet-50 initialization.
2. Validate checkpoint loading and metric parity on the official CoNSeP test material.
3. Reproduce the official two-phase 50-epoch frozen plus 50-epoch unfrozen schedule, including scheduler behavior and checkpoint selection.
4. Align augmentation and patch extraction; the upstream trainer augments a larger patch before taking the model input crop.
5. Compare the OpenCV watershed execution used by NucleoBench with the upstream scikit-image watershed implementation.
6. Reconstruct and score complete CoNSeP images with the official valid-output stitching geometry; independently averaged patch metrics are not comparable to the official image-level table.
7. Add the optional type-prediction branch only after the class-map contract and compatible dataset taxonomies are finalized.
8. Record Dice, PQ and AJI gaps against the official PyTorch reference under matched data and metric rules.

No NucleoBench HoVer-Net accuracy claim should be made until these reproduction checks have been completed.
