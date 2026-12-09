import numpy as np

from cosmos.generators.splitting import split_algebraic_dataset, split_ode_trajectories


def test_algebraic_split_proportions():
    labels, counts = split_algebraic_dataset(1000, train_frac=0.6, val_frac=0.2, seed=42)
    assert counts == {"train": 600, "val": 200, "test": 200}
    assert len(labels) == 1000


def test_ode_split_no_trajectory_leakage():
    traj_ids = np.repeat(np.arange(5), 100)
    labels, counts = split_ode_trajectories(traj_ids, train_frac=0.6, val_frac=0.2, seed=42)
    assert counts["train_trajectories"] == 3
    assert counts["val_trajectories"] == 1
    assert counts["test_trajectories"] == 1
    # Every trajectory must belong to exactly one split
    for tid in range(5):
        unique_splits = set(labels[traj_ids == tid])
        assert len(unique_splits) == 1
