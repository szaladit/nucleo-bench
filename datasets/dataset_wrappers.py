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

    def load_type_mask(self, idx):
        if not hasattr(self.backend, "load_type_mask"):
            return None

        return self.backend.load_type_mask(idx)

    def get_sample_id(self, idx):
        if hasattr(self.backend, "get_sample_id"):
            return self.backend.get_sample_id(idx)
        return str(idx)

    def get_group_id(self, idx):
        if hasattr(self.backend, "get_group_id"):
            return self.backend.get_group_id(idx)
        return self.get_sample_id(idx)

    def get_stratum(self, idx):
        if hasattr(self.backend, "get_stratum"):
            return self.backend.get_stratum(idx)
        return ""

    def get_source_files(self):
        if hasattr(self.backend, "get_source_files"):
            return self.backend.get_source_files()
        return []

    @property
    def has_instance_masks(self):
        return bool(getattr(self.backend, "has_instance_masks", hasattr(self.backend, "load_instance_mask")))


class DatasetSubset:
    def __init__(self, dataset, indices):
        self.dataset = dataset
        self.indices = list(indices)

    def __len__(self):
        return len(self.indices)

    def __getitem__(self, idx):
        return self.dataset[self.indices[idx]]

    def load_instance_mask(self, idx):
        if not hasattr(self.dataset, "load_instance_mask"):
            return None

        return self.dataset.load_instance_mask(self.indices[idx])

    def load_type_mask(self, idx):
        if not hasattr(self.dataset, "load_type_mask"):
            return None
        return self.dataset.load_type_mask(self.indices[idx])

    def get_sample_id(self, idx):
        return self.dataset.get_sample_id(self.indices[idx])

    def get_group_id(self, idx):
        return self.dataset.get_group_id(self.indices[idx])

    def get_stratum(self, idx):
        return self.dataset.get_stratum(self.indices[idx])

    def get_source_files(self):
        return self.dataset.get_source_files()

    @property
    def has_instance_masks(self):
        return self.dataset.has_instance_masks


class CombinedDataset:
    def __init__(self, datasets):
        self.datasets = [dataset for dataset in datasets if len(dataset) > 0]
        self.offsets = []
        total = 0
        for dataset in self.datasets:
            self.offsets.append(total)
            total += len(dataset)
        self.length = total

    def __len__(self):
        return self.length

    def _resolve_index(self, idx):
        if idx < 0:
            idx += self.length
        if idx < 0 or idx >= self.length:
            raise IndexError(idx)

        for dataset_index in range(len(self.datasets) - 1, -1, -1):
            if idx >= self.offsets[dataset_index]:
                return self.datasets[dataset_index], idx - self.offsets[dataset_index]
        raise IndexError(idx)

    def __getitem__(self, idx):
        dataset, local_index = self._resolve_index(idx)
        return dataset[local_index]

    def load_instance_mask(self, idx):
        dataset, local_index = self._resolve_index(idx)
        return dataset.load_instance_mask(local_index)

    def load_type_mask(self, idx):
        dataset, local_index = self._resolve_index(idx)
        return dataset.load_type_mask(local_index)

    def get_sample_id(self, idx):
        dataset, local_index = self._resolve_index(idx)
        return dataset.get_sample_id(local_index)

    def get_group_id(self, idx):
        dataset, local_index = self._resolve_index(idx)
        return dataset.get_group_id(local_index)

    def get_stratum(self, idx):
        dataset, local_index = self._resolve_index(idx)
        return dataset.get_stratum(local_index)

    def get_source_files(self):
        return sorted({path for dataset in self.datasets for path in dataset.get_source_files()})

    @property
    def has_instance_masks(self):
        return bool(self.datasets) and all(dataset.has_instance_masks for dataset in self.datasets)
