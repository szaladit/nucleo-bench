import os
from datasets.consep_parser import ConSepParser
from datasets.monuseg_parser import MoNuSegParser
from datasets.dataset import Dataset


def load_dataset(name, root, split="Train"):
    name = name.lower()

    if name == "consep":
        backend = ConSepParser(
            root=os.path.join(root, "consep"),
            split=split
        )

    elif name == "monuseg":
        backend = MoNuSegParser(
            root=os.path.join(root, "monuseg")
        )

    else:
        raise ValueError(f"Unknown dataset: {name}")

    return Dataset(backend)