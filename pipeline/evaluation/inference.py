"""Backward-compatible imports for the inference package.

New code should import from :mod:`pipeline.inference`.
"""

from pipeline.inference.runner import (
    decode_dataset_predictions,
    iter_prediction_batches,
    run_dataset_inference,
)


def predict_dataset(
    model,
    dataset,
    device,
    batch_size,
    phase_label,
    monitor=None,
    output_adapter=DEFAULT_OUTPUT_ADAPTER,
):
    raw = run_dataset_inference(
        model,
        dataset,
        device,
        batch_size,
        phase_label,
        monitor=monitor,
        output_adapter=output_adapter,
    )
    return decode_dataset_predictions(raw, dataset, model)
