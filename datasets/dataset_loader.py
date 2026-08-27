import os

from datasets.all_datasets_parser import AllDatasetsParser
from datasets.consep_parser import ConSepParser
from datasets.cpm17_parser import CPM17Parser
from datasets.dataset import Dataset
from datasets.lizard_parser import LizardParser
from datasets.monusac_parser import MoNuSACParser
from datasets.monuseg_parser import MoNuSegParser
from datasets.nuinsseg_parser import NuInsSegParser
from datasets.pannuke_parser import PanNukeParser
from datasets.preprocessed_parser import PreprocessedParser


def load_raw_dataset(name, root, split="Train"):
    name = name.lower()

    if name == "consep":
        backend = ConSepParser(root=os.path.join(root, "ConSep"), split=split)
    elif name == "monuseg":
        backend = MoNuSegParser(root=os.path.join(root, "MoNuSeg"))
    elif name == "monusac":
        backend = MoNuSACParser(root=os.path.join(root, "MoNuSAC"))
    elif name == "cpm17":
        backend = CPM17Parser(root=os.path.join(root, "cpm17"), split=split)
    elif name == "pannuke":
        backend = PanNukeParser(root=os.path.join(root, "PanNuke"), split=split)
    elif name == "lizard":
        backend = LizardParser(root=os.path.join(root, "Lizard"))
    elif name == "nuinsseg":
        backend = NuInsSegParser(root=os.path.join(root, "NuInsSeg"))
    elif name == "all_dataset":
        backend = AllDatasetsParser(root=os.path.join(root, "AllDatasets"), split=split)
    else:
        raise ValueError(f"Unknown dataset: {name}")

    return Dataset(backend)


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
