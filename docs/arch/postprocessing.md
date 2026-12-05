# Postprocessing Architecture

Postprocessing converts model probability maps into binary semantic masks and, when needed, integer-labeled instance masks. It is part of the evaluated pipeline, not a cosmetic output step.

## Role In The Pipeline

```mermaid
graph LR
    logits[Model Logits] --> sigmoid[Sigmoid Probability Map]
    sigmoid --> threshold[Semantic Threshold]
    threshold --> binary[Binary Nucleus Mask]

    binary --> cc[Connected Components]
    binary --> ws[Watershed]
    sigmoid --> ws
    distance[Optional Distance Map] --> ws

    cc --> instance[Instance Mask]
    ws --> instance
    instance --> metrics[AJI / PQ / SQ / DQ / TP / FP / FN]
    binary --> semantic[Dice / IoU]
```

With `threshold_method="fixed"`, the semantic threshold is selected during evaluation by adaptive threshold search on mean Dice. After the best threshold is selected, the full semantic and instance metric set is computed once. With `threshold_method="otsu"`, connected components and generic watershed instead use an automatic histogram threshold independently per image; global threshold search is skipped.

## Current Methods

The component is selected explicitly by the run's `postprocessing` configuration. The same saved selection is reused by eval, test, prediction, and exported inference releases. For backward compatibility, older configs without this field use the historical default for their model.

### Connected Components

Usually paired with semantic-only models such as `unet`, but it is not hard-coded to a model name.

```text
probability map
  -> threshold
  -> binary foreground mask
  -> connected components
  -> small object removal
  -> relabeled instance mask
```

This gives a simple instance interpretation of a binary U-Net prediction. It cannot split touching nuclei unless the semantic mask already separates them.

### Watershed

Usually paired with `distancemap_unet`. If a learned distance map is available it is used for marker extraction; otherwise watershed derives markers from the binary foreground distance transform.

```text
probability map + distance map
  -> thresholded foreground
  -> marker extraction from distance map
  -> watershed
  -> small object removal
  -> relabeled instance mask
```

This can split touching nuclei more effectively, but it introduces postprocessing parameters such as marker threshold and minimum instance size.

### StarDist polygon NMS

StarDist uses its native polygon reconstruction path. Candidate centers are selected from the object-probability map, radial predictions define star-convex polygons, overlap-based NMS removes duplicates, and the surviving polygons are rasterized into the instance mask. The semantic mask is derived from the final instance labels.

### HoVer-Net And CellViT HV Reconstruction

The `hovernet` and `cellvit` processors use a nuclei-probability map and horizontal/vertical maps for marker formation and watershed reconstruction. Their marker threshold, Sobel kernel and minimum size are model-specific saved settings. Both derive semantic foreground from the reconstructed instance labels.

### Cellpose Flow Reconstruction

The `cellpose` processor reconstructs instances from nuclei probabilities and Y/X flows, with configured dynamics iterations, flow-consistency filtering and size constraints. Its semantic result is also derived from the reconstructed instances.

### Semantic View And Computation

Connected components and generic watershed return the thresholded semantic foreground after any configured opening, closing and hole filling. Minimum instance size still affects the instance labels only; Dice/IoU and AJI/PQ therefore assess these two distinct masks. The four native instance processors return instance-derived foreground. Their current `include_instances=False` behavior suppresses the instance-map return value, but still runs reconstruction to obtain the semantic mask. Skipping instance metric calculation therefore does not establish a cheaper semantic inference path.

### Classical Thresholding And Cleanup

Before thresholding or model-native instance reconstruction, `postprocessing_filter`
optionally applies the same named intensity algorithms as preprocessing: `clahe`,
`median`, `negate`, `gamma`, `logarithmic`, `grayscale`, `equalize`, `average`,
`gaussian`, `sobel`, `laplacian`, `erosion`, `dilation`, `opening`, or `closing`.
The default is `none`. These implementations accept a finite HxW scalar prediction
in [0,1] and produce an HxW float32 map in [0,1]. They never operate on reference
annotations or arbitrary instance label IDs. Only the decoded probability map is
processed; flow, radial, HV and learned distance outputs retain their values.

Parameters are independent from preprocessing and use the `postprocessing_`
prefix, for example `postprocessing_gamma`, `postprocessing_filter_radius`,
`postprocessing_gaussian_sigma` and `postprocessing_median_kernel_size`.
The saved configuration is reused by eval, test, prediction and Python releases.
The optional scalar-map stage is shared by all six reconstruction strategies.
Disabling it preserves the previous model-native behavior. ONNX describes it in
metadata but leaves it outside the raw-forward graph.

Gamma and logarithmic transforms use normalized versions of the C# definitions;
ordinary smoothing does not quantize probabilities to display bytes. Scalar
grayscale is identity. Global equalization uses the coursework's 256-bin CDF
(a constant map becomes zero); CLAHE uses a 16-bit histogram. Sobel and Laplacian
return clipped edge responses and are experimental segmentation inputs. These
transformed maps should not be assumed to remain calibrated probabilities.

`histogram()` and `feature_points()` are analysis functions on these maps.
`postprocessing_save_histogram` / `postprocessing_save_feature_points` save
numerical arrays and separate PNGs under `<run>/image_processing/postprocessing/<eval|test>/`.
`postprocessing_diagnostics_limit` bounds final-stage samples; diagnostics are not
generated for every threshold candidate. Feature thresholds use the same 0-255
scale as preprocessing. Prediction exports both analysis stages under its own
`image_processing/` directory and records their paths in image metadata.

For `connected_components` and `watershed`, the shared order is:

```text
probability map -> optional scalar-map processing -> fixed threshold or Otsu
  -> opening -> closing -> hole filling
  -> connected components or watershed -> minimum instance size -> instance labels
```

Otsu estimates a threshold from a 16-bit histogram of probabilities in [0,1]. It
does not inspect annotations. The semantic artifact's metadata records the actual
per-image threshold, also saved in the `effective_threshold` column of eval/test
metric CSVs and per-image prediction metadata. A constant positive map is classified as foreground by this
histogram rule, so Otsu is an experimental alternative, not a guaranteed
improvement. The run's numeric `prediction_threshold=0.5` is an API placeholder
when using Otsu; `threshold_selection_metric="otsu_per_image"` records the rule,
and test/prediction ignore the placeholder. There is no threshold-search CSV for
Otsu. A final test still requires an eval-completed source run.

`morphology_opening_size` and `morphology_closing_size` are odd elliptical kernel
widths in pixels. Zero disables an operation and one is identity. Opening is
erosion followed by dilation; closing reverses that order. The border is treated
as background. `fill_holes` fills enclosed background regions using four-connected
background, preserving regions connected to the outside of the image.

These settings are shown in Train & Eval for the two generic instance extractors.
StarDist, HoVer-Net, Cellpose and CellViT keep their own native reconstruction
paths; these generic cleanup settings do not modify those paths. Defaults retain
the previous fixed-threshold behavior with all cleanup disabled. Old saved runs
receive these historical defaults rather than the current user settings.

## Code Locations

- `pipeline/image_processing/`: shared classical algorithms, settings and helpers used by preprocessing and postprocessing.
- `pipeline/image_processing/scalar.py`: the classical algorithms, each with its own named function: `fixed_threshold()`, `otsu_threshold()`, `erosion()`, `dilation()`, `opening()`, `closing()`, `fill_holes()`, `connected_components()`, `distance_transform()`, `watershed()`, `watershed_from_distance_map()` and `remove_small_objects()`.
- The same module implements the RGB coursework counterparts on scalar maps: `clahe()`, `median_filter()`, `negate()`, `gamma()`, `logarithmic()`, `grayscale()`, `histogram_equalization()`, `averaging_filter()`, `gaussian_filter()`, `sobel()`, `laplacian()`, `histogram()` and `feature_points()`.
- The same module contains aggregation helpers: `threshold_probability_map()` selects thresholding, `clean_binary_mask()` combines morphology, and `binary_mask_to_instances()` selects the instance extractor.
- `pipeline/postprocessing/stardist.py`: StarDist polygon reconstruction and NMS.
- `pipeline/postprocessing/postprocessor.py`: component contract, registry, configuration resolution, and normalized semantic/instance output.
- `pipeline/evaluation/main.py`: resolves the configured component once for eval or test.
- `pipeline/evaluation/scoring.py`: applies that component before metric calculation.
- `usecases/predict.py`: applies the same component to unannotated inference images.

The shared `pipeline/postprocessing/` package is the reuse point for benchmark evaluation, test, and inference, so their mask-generation behavior cannot drift apart.

## Benchmark Interpretation

A model comparison includes the explicitly configured postprocessing component. Typical defaults are:

```text
U-Net + optimized semantic threshold + connected components
vs
DistanceMap U-Net + optimized semantic threshold + watershed
```

Other combinations can be selected for controlled experiments, for example U-Net plus watershed. Therefore the benchmark compares full segmentation pipelines. This is important for the thesis wording: a better AJI or PQ score may come from the model representation, the postprocessing strategy, or the interaction between both.

## Configuration

- `postprocessing`: registry name (`connected_components` or `watershed`);
- `instance_min_size`: removes smaller predicted instances;
- `instance_marker_threshold`: marker threshold when watershed receives a learned distance map;
- `watershed_distance_threshold_ratio`: fallback marker ratio when no learned distance map is present.
- `threshold_method`: `fixed` or `otsu`, for connected components and generic watershed;
- `morphology_opening_size`, `morphology_closing_size`: cleanup kernels (default 0, disabled);
- `fill_holes`: fill enclosed background after morphology (default false).

Changing the component changes the final character of the run's pipeline code (`C` or `W`) independently of the model code.

## Release Considerations

For inference release, postprocessing must be explicit and reproducible:

- save the selected semantic threshold in run metadata;
- save instance postprocessing parameters;
- export semantic masks and instance masks with stable file naming;
- keep integer instance IDs in the instance mask output;
- document whether the output came from connected components or watershed.

## Related Documents

- [Evaluation](evaluation.md)
- [Pipeline architecture](pipeline_architecture.md)
- [High-level architecture](highlevel_architecture.md)
