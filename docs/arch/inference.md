# Inference Architecture

Inference applies a saved training run to new images without requiring ground truth annotations. The development entrypoint is `python -m usecases.predict`; exported releases use a root `NucleoBench.py` launcher.

`tools/export_release.py` can export a saved run into a portable inference release folder. The release keeps a root `NucleoBench.py` launcher and a user-editable `config.json` visible, while the checkpoint, saved config, saved summary, prediction code, and supporting modules live under `nucleo_core/`.

## Inference Flow

```mermaid
graph LR
    run[Saved Run Directory] --> config[config.json]
    run --> checkpoint[checkpoint.pth]
    run --> summary[summary.json]

    input[Input Image or Folder] --> predict[usecases/predict.py]
    config --> predict
    checkpoint --> predict
    summary --> threshold[Prediction Threshold]
    threshold --> predict

    predict --> semantic[semantic_masks]
    predict --> instance[instance_masks]
    predict --> overlay[overlays]
    predict --> probability[probability_maps]
    predict --> distance[distance_maps optional]
    predict --> metadata[metadata JSON]
```

## Inputs

`predict.py` accepts:

- a run ID or run directory;
- one image file or a directory of images;
- an optional output directory;
- an optional threshold override;
- optional recursive directory scanning;
- optional device override.

The tool loads the saved run config and checkpoint, then uses the run `summary.json` prediction threshold when available. If no saved threshold exists, it falls back to `0.5`.

## Prediction Strategy

The input image is converted to RGB and normalized with the same model input adapter used by training and evaluation.

If the saved run config has tiling enabled, inference uses tiled prediction with the saved `tile_size` and `tile_stride`. Overlapping tile probabilities are averaged back into one full-size probability map. If tiling is disabled, the image is padded to the model downsampling factor and cropped back after prediction.

## Postprocessing

The inference tool resolves the saved run's explicit `postprocessing` selection through the shared `pipeline/postprocessing/` registry:

- `connected_components` extracts instances from the thresholded semantic mask;
- `watershed` uses a predicted distance map when available and a foreground distance transform otherwise;
- `stardist` reconstructs star-convex polygons from radial predictions and resolves overlaps with NMS;
- marker threshold, fallback distance ratio, and minimum instance size come from the saved run config.

Older run configs without an explicit selection retain their historical model-based default. New runs always save the component selection.

This keeps benchmark evaluation and release inference aligned.

## Outputs

The default output root is:

```text
generated_files/predictions/Prediction_<timestamp>/
```

Each input image can produce:

- `semantic_masks/<name>.png`: binary foreground mask;
- `instance_masks/<name>.png`: integer-labeled instance mask;
- `overlays/<name>.png`: semantic overlay on the original RGB image;
- `instance_overlays/<name>.png`: colored instance overlay on the original RGB image;
- `probability_maps/<name>.png`: uint8 visualization of the predicted probability map;
- `distance_maps/<name>.png`: uint8 visualization of the predicted distance map when available;
- `instance_previews/<name>.png`: colored preview of instance IDs;
- `metadata/<name>.json`: per-image metadata and output paths.

The directory also contains `prediction_summary.json` with run-level prediction metadata.
Common inference settings are stored once under `settings`, while `results` keeps only
per-image fields such as source path, image shape, and predicted instance count.

## Release Export

The export flow creates:

```text
generated_files/releases/<release_name>/
    NucleoBench.py
    config.json
    generated_files/
        predictions/
    nucleo_core/
        model/
            checkpoint.pth
            config.json
            summary.json
            dataset_manifests.json optional
        usecases/
            predict.py
        config/
        models/
        pipeline/
        utils/
    requirements.txt
    README.md
    release_metadata.json
```

From inside the release folder, prediction uses the root launcher:

```powershell
py NucleoBench.py --input path\to\image_or_folder
py NucleoBench.py
```

The second command reads input and optional inference settings from the root `config.json`.
Without an explicit output directory, release predictions are stored under
`generated_files/predictions/Prediction_<timestamp>` inside the release folder.

This is lighter than Docker, but it still requires a compatible Python environment and PyTorch installation on the target machine.

## Related Documents

- [Postprocessing](postprocessing.md)
- [Evaluation](evaluation.md)
- [Pipeline architecture](pipeline_architecture.md)
