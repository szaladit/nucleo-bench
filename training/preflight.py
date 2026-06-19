import gc

import torch

from training.trainer import compute_loss


class CudaMemoryError(RuntimeError):
    pass


def check_cuda_training_memory(model_factory, loader, learning_rate, device):
    if device.type != "cuda":
        return

    try:
        images, masks = next(iter(loader))
    except StopIteration as error:
        raise ValueError("Cannot train on an empty dataset.") from error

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

        predictions = model(images)
        loss = compute_loss(predictions, masks)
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
        del loss, predictions, optimizer, model, masks, images
        gc.collect()
        torch.cuda.empty_cache()
