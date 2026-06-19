import numpy as np
import torch


class ModelInputAdapter:
    def prepare_image(self, image):
        image = np.asarray(image, dtype=np.float32) / 255.0

        if image.ndim == 3:
            image = np.transpose(image, (2, 0, 1))

        return torch.from_numpy(np.ascontiguousarray(image))

    def prepare_mask(self, mask):
        mask = np.asarray(mask, dtype=np.float32)

        if mask.ndim == 2:
            mask = np.expand_dims(mask, axis=0)

        return torch.from_numpy(np.ascontiguousarray(mask))

    def prepare_sample(self, image, mask):
        return self.prepare_image(image), self.prepare_mask(mask)

    def prepare_batch(self, samples):
        prepared_samples = [self.prepare_sample(image, mask) for image, mask in samples]
        images, masks = zip(*prepared_samples)
        return torch.stack(images), torch.stack(masks)


DEFAULT_INPUT_ADAPTER = ModelInputAdapter()