import gc

import torch

from pipeline.training.trainer import compute_loss


class CudaMemoryError(RuntimeError):
    pass


def check_cuda_training_memory(model_factory, loader, learning_rate, device):
    if device.type != "cuda":
        return

    try:
        batch = next(iter(loader))
    except StopIteration as error:
        raise ValueError("Cannot train on an empty dataset.") from error

    type_masks = None
    if len(batch) == 4:
        images, masks, instance_masks, type_masks = batch
    elif len(batch) == 3:
        images, masks, instance_masks = batch
    else:
        images, masks = batch
        instance_masks = None

    batch_shape = tuple(images.shape)
    suggested_batch_size = max(1, batch_shape[0] // 2)
    model = None
    optimizer = None
    predictions = None
    loss = None

    try:
        model = model_factory().to(device)
        optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
        images = images.to(device)
        masks = masks.to(device)
        if instance_masks is not None:
            instance_masks = instance_masks.to(device)
        if type_masks is not None:
            type_masks = type_masks.to(device)

        predictions = model(images)
        loss = compute_loss(
            predictions,
            masks,
            instance_masks=instance_masks,
            type_masks=type_masks,
        )
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        torch.cuda.synchronize()
        print(f"CUDA memory preflight passed: batch shape {batch_shape}")
        print()
    except (torch.OutOfMemoryError, RuntimeError) as error:
        if not isinstance(error, torch.OutOfMemoryError) and "out of memory" not in str(error).lower():
            raise

        gpu_name = torch.cuda.get_device_name(device)
        raise CudaMemoryError(
            "CUDA memory preflight failed before training started.\n"
            f"GPU: {gpu_name}\n"
            f"Input batch shape: {batch_shape}\n"
            f"Configured batch size: {batch_shape[0]}\n"
            f"Try train_batch_size={suggested_batch_size} or enable tiling and rerun preprocessing.\n"
            "No training state or checkpoint was modified."
        ) from None
    finally:
        del loss, predictions, optimizer, model, masks, images, instance_masks, type_masks
        gc.collect()
        torch.cuda.empty_cache()
