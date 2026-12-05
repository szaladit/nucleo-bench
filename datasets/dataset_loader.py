import os

from config.sys_config import (
    GENERATED_SPLIT_RATIOS,
    GENERATED_SPLIT_SEED,
    SPLIT_STRATEGIES,
)
from datasets.dataset_wrappers import CombinedDataset, Dataset
from datasets.dataset_parsers import (
    CPM17Parser,
    ConSepParser,
    LizardParser,
    MoNuSACParser,
    MoNuSegParser,
    NuInsSegParser,
    PanNukeParser,
    PreprocessedParser,
)
from datasets.dataset_splitter import SPLIT_ROLES, split_dataset


DATASET_NAMES = (
    "consep",
    "monuseg",
    "monusac",
    "cpm17",
    "pannuke",
    "lizard",
    "nuinsseg",
)


def _native_datasets(name, root):
    name = name.lower()

    if name == "consep":
        dataset_root = os.path.join(root, "ConSep")
        return {
            "train": Dataset(ConSepParser(dataset_root, split="Train")),
            "test": Dataset(ConSepParser(dataset_root, split="Test")),
        }
    if name == "cpm17":
        dataset_root = os.path.join(root, "cpm17")
        return {
            "train": Dataset(CPM17Parser(dataset_root, split="train")),
            "test": Dataset(CPM17Parser(dataset_root, split="test")),
        }
    if name == "pannuke":
        dataset_root = os.path.join(root, "PanNuke")
        return {
            "train": Dataset(PanNukeParser(dataset_root, split="train")),
            "eval": Dataset(PanNukeParser(dataset_root, split="eval")),
            "test": Dataset(PanNukeParser(dataset_root, split="test")),
        }
    if name == "monuseg":
        return {"full": Dataset(MoNuSegParser(os.path.join(root, "MoNuSeg")))}
    if name == "monusac":
        return {"full": Dataset(MoNuSACParser(os.path.join(root, "MoNuSAC")))}
    if name == "lizard":
        return {"full": Dataset(LizardParser(os.path.join(root, "Lizard")))}
    if name == "nuinsseg":
        return {"full": Dataset(NuInsSegParser(os.path.join(root, "NuInsSeg")))}

    available = ", ".join(DATASET_NAMES + ("all_dataset",))
    raise ValueError(f"Unknown dataset: {name}. Available: {available}")


def _combine_native_datasets(native_datasets):
    order = ("train", "eval", "test", "full")
    return CombinedDataset([
        native_datasets[key]
        for key in order
        if key in native_datasets
    ])


def load_native_datasets(name, root):
    """Open original dataset partitions without assigning train/eval/test roles."""
    return _native_datasets(name.lower(), root)


def _load_generated_dataset(name, root, role, ratios, seed):
    full_dataset = _combine_native_datasets(_native_datasets(name, root))
    return split_dataset(
        full_dataset,
        role,
        ratios,
        seed,
        namespace=f"{name}:generated",
    )


def _load_official_dataset(name, root, role, ratios, seed):
    native = _native_datasets(name, root)

    if all(native_role in native for native_role in SPLIT_ROLES):
        return native[role]

    if "train" in native and "test" in native:
        if role == "test":
            return native["test"]

        development_total = ratios["train"] + ratios["eval"]
        development_ratios = {
            "train": ratios["train"] / development_total,
            "eval": ratios["eval"] / development_total,
            "test": 0.0,
        }
        return split_dataset(
            native["train"],
            role,
            development_ratios,
            seed,
            namespace=f"{name}:official-development",
        )

    return split_dataset(
        native["full"],
        role,
        ratios,
        seed,
        namespace=f"{name}:official-fallback",
    )


def load_raw_dataset(
    name,
    root,
    role="train",
    split_strategy="official",
    split_ratios=None,
    split_seed=GENERATED_SPLIT_SEED,
):
    name = name.lower()
    role = role.lower()
    split_strategy = split_strategy.lower()
    split_ratios = dict(split_ratios or GENERATED_SPLIT_RATIOS)

    if role not in SPLIT_ROLES:
        raise ValueError(f"Unknown dataset role: {role}. Available: {', '.join(SPLIT_ROLES)}")
    if split_strategy not in SPLIT_STRATEGIES:
        available = ", ".join(sorted(SPLIT_STRATEGIES))
        raise ValueError(f"Unknown split strategy: {split_strategy}. Available: {available}")

    if name == "all_dataset":
        return CombinedDataset([
            load_raw_dataset(
                dataset_name,
                root,
                role=role,
                split_strategy=split_strategy,
                split_ratios=split_ratios,
                split_seed=split_seed,
            )
            for dataset_name in DATASET_NAMES
        ])

    if split_strategy == "generated":
        return _load_generated_dataset(name, root, role, split_ratios, split_seed)
    return _load_official_dataset(name, root, role, split_ratios, split_seed)


def load_preprocessed_dataset(name, preprocessed_root, split):
    root = os.path.join(preprocessed_root, name.lower(), split)
    try:
        return Dataset(PreprocessedParser(root))
    except FileNotFoundError as error:
        split_label = f" ({split} split)" if split else ""
        raise FileNotFoundError(
            f"Preprocessed data is unavailable for dataset '{name}'{split_label}: {root}. "
            "Run preprocessing first with CONFIG['mode'] set to "
            f"['preprocess'] or ['all']. Details: {error}"
        ) from error
