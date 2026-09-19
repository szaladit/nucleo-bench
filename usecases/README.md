# Use cases

This package contains the application workflows presented by the CLI and GUI.
It composes reusable components from `pipeline/` and does not implement model,
metric, decoder, or postprocessing algorithms itself.

- `train_eval.py`: preprocessing, training, validation inference, tuning, and evaluation.
- `test.py`: held-out test with the configuration frozen during validation.
- `predict.py`: inference, automatic decoding, shared postprocessing, and export.

Prediction and test are directly executable module entry points:

```powershell
python -m usecases.predict <run> --input <image-or-folder>
python -m usecases.test <run>
```

Prediction writes semantic and instance masks, overlays, probability maps,
optional distance maps, previews, and per-image metadata under
`generated_files/predictions/Prediction_<timestamp>` by default. It uses the
validated threshold saved in the source run unless an explicit ad-hoc override
is supplied.

The test use case requires a validation-completed source run. It uses the saved
checkpoint and frozen threshold, prepares the held-out test data when needed,
and creates a new run without modifying its source.
