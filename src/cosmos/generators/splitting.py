"""Train, validation, and test splitting utilities for PROJECT COSMOS."""

from typing import Dict, Tuple
import numpy as np
import pandas as pd


def split_algebraic_dataset(
    n_samples: int,
    train_frac: float = 0.6,
    val_frac: float = 0.2,
    seed: int = 42,
) -> Tuple[np.ndarray, Dict[str, int]]:
    """Assign each algebraic sample to train (60%), val (20%), or test (20%)."""
    if not np.isclose(train_frac + val_frac, 0.8) and (train_frac + val_frac >= 1.0):
        raise ValueError("train_frac + val_frac must be < 1.0")
    rng = np.random.default_rng(seed)
    perm = rng.permutation(n_samples)
    n_train = int(round(n_samples * train_frac))
    n_val = int(round(n_samples * val_frac))
    labels = np.empty(n_samples, dtype=object)
    labels[perm[:n_train]] = "train"
    labels[perm[n_train:n_train + n_val]] = "val"
    labels[perm[n_train + n_val:]] = "test"
    counts = {
        "train": int(np.sum(labels == "train")),
        "val": int(np.sum(labels == "val")),
        "test": int(np.sum(labels == "test")),
    }
    return labels, counts


def split_ode_trajectories(
    trajectory_ids: np.ndarray,
    train_frac: float = 0.6,
    val_frac: float = 0.2,
    seed: int = 42,
) -> Tuple[np.ndarray, Dict[str, int]]:
    """Split ODE data strictly by trajectory_id (never splitting within a trajectory)."""
    unique_ids = np.unique(trajectory_ids)
    n_traj = len(unique_ids)
    if n_traj < 3:
        raise ValueError("Need at least 3 trajectories to split into train/val/test")
    rng = np.random.default_rng(seed)
    perm = rng.permutation(unique_ids)
    n_train = max(1, int(round(n_traj * train_frac)))
    n_val = max(1, int(round(n_traj * val_frac)))
    if n_train + n_val >= n_traj:
        n_train = max(1, n_traj - 2)
        n_val = 1
    traj_map: Dict[int, str] = {}
    for tid in perm[:n_train]:
        traj_map[int(tid)] = "train"
    for tid in perm[n_train:n_train + n_val]:
        traj_map[int(tid)] = "val"
    for tid in perm[n_train + n_val:]:
        traj_map[int(tid)] = "test"

    labels = np.array([traj_map[int(t)] for t in trajectory_ids], dtype=object)
    counts = {
        "train_trajectories": n_train,
        "val_trajectories": n_val,
        "test_trajectories": n_traj - n_train - n_val,
    }
    return labels, counts
