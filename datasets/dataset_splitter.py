import hashlib
import random

from datasets.dataset_wrappers import DatasetSubset


SPLIT_ROLES = ("train", "eval", "test")


def validate_split_ratios(ratios):
    missing = [role for role in SPLIT_ROLES if role not in ratios]
    if missing:
        raise ValueError(f"Missing split ratio(s): {', '.join(missing)}")

    values = [float(ratios[role]) for role in SPLIT_ROLES]
    if any(value < 0 for value in values) or sum(values) <= 0:
        raise ValueError("Split ratios must be non-negative and have a positive sum.")
    return {role: float(ratios[role]) / sum(values) for role in SPLIT_ROLES}


def _stable_seed(seed, namespace):
    digest = hashlib.sha256(f"{seed}:{namespace}".encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


def split_dataset_indices(dataset, ratios, seed, namespace=""):
    ratios = validate_split_ratios(ratios)
    groups = {}
    strata = {}

    for index in range(len(dataset)):
        group_id = str(dataset.get_group_id(index))
        groups.setdefault(group_id, []).append(index)
        strata.setdefault(str(dataset.get_stratum(index)), []).append(group_id)

    assignments = {role: [] for role in SPLIT_ROLES}
    for stratum, group_ids in sorted(strata.items()):
        unique_group_ids = sorted(set(group_ids))
        rng = random.Random(_stable_seed(seed, f"{namespace}:{stratum}"))
        rng.shuffle(unique_group_ids)

        group_count = len(unique_group_ids)
        active_roles = [role for role in SPLIT_ROLES if ratios[role] > 0]
        target_samples = {
            role: sum(len(groups[group_id]) for group_id in unique_group_ids) * ratios[role]
            for role in active_roles
        }
        current_samples = {role: 0 for role in active_roles}
        role_groups = {role: [] for role in SPLIT_ROLES}

        rng.shuffle(active_roles)
        unique_group_ids.sort(key=lambda group_id: len(groups[group_id]), reverse=True)
        for group_index, group_id in enumerate(unique_group_ids):
            empty_roles = [role for role in active_roles if not role_groups[role]]
            groups_left = group_count - group_index
            if empty_roles and groups_left <= len(empty_roles):
                selected_role = empty_roles[0]
            else:
                group_size = len(groups[group_id])

                def assignment_score(role):
                    return sum(
                        (
                            (
                                current_samples[candidate]
                                + (group_size if candidate == role else 0)
                                - target_samples[candidate]
                            )
                            / max(target_samples[candidate], 1.0)
                        ) ** 2
                        for candidate in active_roles
                    )

                selected_role = min(active_roles, key=assignment_score)

            role_groups[selected_role].append(group_id)
            current_samples[selected_role] += len(groups[group_id])

        for role, selected_groups in role_groups.items():
            for group_id in selected_groups:
                assignments[role].extend(groups[group_id])

    return {role: sorted(indices) for role, indices in assignments.items()}


def split_dataset(dataset, role, ratios, seed, namespace=""):
    if role not in SPLIT_ROLES:
        raise ValueError(f"Unknown split role: {role}")
    indices = split_dataset_indices(dataset, ratios, seed, namespace=namespace)[role]
    return DatasetSubset(dataset, indices)
