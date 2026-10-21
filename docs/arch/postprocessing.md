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

The semantic threshold is selected during evaluation by adaptive threshold search on mean Dice. After the best threshold is selected, the full semantic and instance metric set is computed once.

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

Connected components and generic watershed return the directly thresholded semantic foreground. The four native instance processors return instance-derived foreground. Their current `include_instances=False` behavior suppresses the instance-map return value, but still runs reconstruction to obtain the semantic mask. Skipping instance metric calculation therefore does not establish a cheaper semantic inference path.

## Code Locations

- `pipeline/postprocessing/thresholding.py`: converts probability maps into binary masks.
- `pipeline/postprocessing/connected_components.py`: connected-component instance extraction and relabeling.
- `pipeline/postprocessing/watershed.py`: watershed-based instance extraction.
- `pipeline/postprocessing/stardist.py`: StarDist polygon reconstruction and NMS.
- `pipeline/postprocessing/instance_extraction.py`: low-level method dispatch for connected components and watershed.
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
