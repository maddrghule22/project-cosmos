import numpy as np

from cosmos.generators import generate_algebraic_dataset, generate_ode_dataset


def test_algebraic_reproducibility_same_seed():
    b1 = generate_algebraic_dataset("A07", sample_count=200, noise_level=0.1, missing_rate=0.1, n_dummy_vars=2, seed=123)
    b2 = generate_algebraic_dataset("A07", sample_count=200, noise_level=0.1, missing_rate=0.1, n_dummy_vars=2, seed=123)
    assert b1["df"].equals(b2["df"])


def test_algebraic_different_seeds_differ():
    b1 = generate_algebraic_dataset("A03", sample_count=100, noise_level=0.1, seed=1)
    b2 = generate_algebraic_dataset("A03", sample_count=100, noise_level=0.1, seed=2)
    assert not np.allclose(b1["df"]["y"].to_numpy(), b2["df"]["y"].to_numpy())


def test_ode_reproducibility_same_seed():
    o1 = generate_ode_dataset("O04", n_trajectories=3, n_points=150, noise_level=0.05, missing_rate=0.1, seed=99)
    o2 = generate_ode_dataset("O04", n_trajectories=3, n_points=150, noise_level=0.05, missing_rate=0.1, seed=99)
    assert o1["df"].equals(o2["df"])
