"""Out-of-distribution (OOD) dataset splitting utilities."""

from typing import Dict, Tuple
import numpy as np


def algebraic_ood_split(
    n_train: int = 1000,
    n_id_test: int = 300,
    n_ood_test: int = 500,
    train_range: Tuple[float, float] = (-2.0, 2.0),
    ood_range: Tuple[float, float] = (-5.0, 5.0),
    seed: int = 42,
) -> Dict[str, np.ndarray]:
    """Generate disjoint in-domain train/test and two-sided OOD test inputs.

    OOD samples are strictly outside `train_range` within `ood_range`.
    """
    rng = np.random.default_rng(seed)
    X_train = rng.uniform(train_range[0], train_range[1], size=n_train)
    X_id_test = rng.uniform(train_range[0], train_range[1], size=n_id_test)

    left_size = n_ood_test // 2 if ood_range[0] < train_range[0] else 0
    right_size = n_ood_test - left_size if ood_range[1] > train_range[1] else 0

    parts = []
    if left_size > 0:
        parts.append(rng.uniform(ood_range[0], train_range[0], size=left_size))
    if right_size > 0:
        parts.append(rng.uniform(train_range[1], ood_range[1], size=right_size))
    if not parts:
        raise ValueError(f"ood_range {ood_range} does not extend beyond train_range {train_range}")

    X_ood = np.concatenate(parts)
    rng.shuffle(X_ood)
    return {
        "X_train": X_train.reshape(-1, 1),
        "X_id_test": X_id_test.reshape(-1, 1),
        "X_ood": X_ood.reshape(-1, 1),
    }
