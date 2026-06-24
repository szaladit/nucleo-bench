class Dataset:
    def __init__(self, backend):
        self.backend = backend

    def __len__(self):
        return len(self.backend)

    def __getitem__(self, idx):
        image = self.backend.load_image(idx)
        mask = self.backend.load_mask(idx)
        return image, mask

    def load_instance_mask(self, idx):
        if not hasattr(self.backend, "load_instance_mask"):
            return None

        return self.backend.load_instance_mask(idx)
