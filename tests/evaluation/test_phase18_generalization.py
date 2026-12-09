"""Unit tests for Phase 18 OOD generalization and active domain expansion."""

import numpy as np

from cosmos.discovery.generalization import (
    compute_candidate_disagreement,
    propose_next_sample_point,
)
from cosmos.evaluation.generalization_metrics import compute_generalization_metrics
from cosmos.evaluation.ode_generalization import (
    compute_harmonic_energy,
    generate_decay_trajectory,
    generate_harmonic_trajectory,
)
from cosmos.evaluation.ood_splits import algebraic_ood_split


def test_algebraic_ood_split_disjoint():
    splits = algebraic_ood_split(
        n_train=200, n_id_test=100, n_ood_test=100,
        train_range=(-2.0, 2.0), ood_range=(-5.0, 5.0), seed=0,
    )
    x_tr = splits["X_train"].ravel()
    x_id = splits["X_id_test"].ravel()
    x_ood = splits["X_ood"].ravel()
    assert np.all((x_tr >= -2.0) & (x_tr <= 2.0))
    assert np.all((x_id >= -2.0) & (x_id <= 2.0))
    assert np.all((x_ood < -2.0) | (x_ood > 2.0))


def test_ode_reference_trajectories_and_energy():
    t, x = generate_decay_trajectory(x0=2.0, k=0.5, t_end=4.0, n_points=50)
    assert np.allclose(x, 2.0 * np.exp(-0.5 * t), atol=1e-7)

    _, states = generate_harmonic_trajectory(x0=1.5, v0=0.0, omega=2.0, t_end=10.0, n_points=100)
    energy = compute_harmonic_energy(states, omega=2.0)
    assert np.max(np.abs(energy - energy[0])) < 1e-7


def test_generalization_metrics_and_active_expansion():
    y = np.array([1.0, 2.0, 3.0])
    m = compute_generalization_metrics(y, y, y, y + 0.1, y, y + 1.1)
    assert np.isclose(m["id_rmse"], 0.1)
    assert np.isclose(m["ood_rmse"], 1.1)
    assert np.isclose(m["generalization_gap"], 1.0)

    # sin(x) vs x: tiny disagreement near 0, large disagreement near +/-3
    dis = compute_candidate_disagreement(["x", "sin(x)"], np.array([0.01, 3.0]))
    assert dis["disagreement"][1] > dis["disagreement"][0] * 100
    prop = propose_next_sample_point(["x", "sin(x)"], search_range=(-3.0, 3.0), n_grid=201)
    assert abs(prop["proposed_x"]) > 2.5
