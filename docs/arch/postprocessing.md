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

### Connected Components

Used for semantic-only models such as `unet`.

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

Used for `distancemap_unet`.

```text
probability map + distance map
  -> thresholded foreground
  -> marker extraction from distance map
  -> watershed
  -> small object removal
  -> relabeled instance mask
```

This can split touching nuclei more effectively, but it introduces postprocessing parameters such as marker threshold and minimum instance size.

## Code Locations

- `postprocessing/thresholding.py`: converts probability maps into binary masks.
- `postprocessing/connected_components.py`: connected-component instance extraction and relabeling.
- `postprocessing/watershed.py`: watershed-based instance extraction.
- `postprocessing/instance_extraction.py`: method selection wrapper for connected components and watershed.
- `evaluation/evaluator.py`: currently contains evaluation-specific connected-component and watershed helpers used by the benchmark path.

The last point is intentional documentation of the current state: release cleanup should eventually make evaluation reuse the shared `postprocessing/` package directly, so the inference tool and benchmark evaluator cannot drift apart.

## Benchmark Interpretation

A model comparison includes postprocessing:

```text
U-Net + optimized semantic threshold + connected components
vs
DistanceMap U-Net + optimized semantic threshold + watershed
```

Therefore the benchmark compares full segmentation pipelines. This is important for the thesis wording: a better AJI or PQ score may come from the model representation, the postprocessing strategy, or the interaction between both.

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
