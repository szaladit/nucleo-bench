class Dataset:
    def __init__(self, backend, transform=None):
        self.backend = backend
        self.transform = transform

    def __len__(self):
        return len(self.backend)

    def __getitem__(self, idx):
        image = self.backend.load_image(idx)
        mask = self.backend.load_mask(idx)

        if self.transform is not None:
            image, mask = self.transform(image, mask)

        return image, mask
