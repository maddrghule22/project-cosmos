"""Unit tests for Phase 19 uncertainty estimation and confidence reporting."""

import numpy as np

from cosmos.generators import generate_ode_dataset
from cosmos.reporting.confidence_report import build_confidence_report
from cosmos.uncertainty import (
    bootstrap_linear_coefficient,
    calibration_curve_empirical,
    conformal_radius,
    evaluate_equation_ensemble,
    prediction_interval,
    propagate_ode_parameter_uncertainty,
    trajectory_bootstrap_ode,
)


def test_bootstrap_linear_and_ode_trajectory():
    rng = np.random.default_rng(0)
    x = rng.uniform(-2, 2, size=100)
    y = 2.0 * x + 1.0 + rng.normal(0, 0.1, size=100)
    res = bootstrap_linear_coefficient(x, y, n_bootstrap=100, seed=0)
    assert abs(res["mean"][0] - 2.0) < 0.1
    assert res["lower_95"][0] < 2.0 < res["upper_95"][0]

    b = generate_ode_dataset("O01", n_trajectories=3, n_points=100, noise_level=0.02, seed=0)
    ode_res = trajectory_bootstrap_ode(b["df"][["trajectory_id", "time", "x"]], ["x"], degree=1, threshold=0.05, n_bootstrap=10, seed=0)
    assert ode_res["mean"].shape == (1, 2)


def test_ensemble_conformal_and_ode_propagation():
    x = np.linspace(0, 3, 50)
    preds = np.vstack([x, np.sin(x)])
    ens = evaluate_equation_ensemble(preds)
    assert ens["structural_disagreement"][-1] > ens["structural_disagreement"][0] * 100

    rng = np.random.default_rng(1)
    y_cal = rng.normal(0, 0.1, size=200)
    q = conformal_radius(y_cal, np.zeros_like(y_cal), alpha=0.05)
    lo, hi = prediction_interval(np.zeros(200), q)
    cov = np.mean((rng.normal(0, 0.1, size=200) >= lo) & (rng.normal(0, 0.1, size=200) <= hi))
    assert cov >= 0.88

    curve = calibration_curve_empirical(y_cal, np.zeros_like(y_cal), rng.normal(0, 0.1, 200), np.zeros(200))
    assert len(curve) == 5

    prop = propagate_ode_parameter_uncertainty([0.48, 0.50, 0.52], x0=10.0, t_end=5.0, n_points=50)
    assert prop["std"][-1] > prop["std"][0]

    rep = build_confidence_report("dx/dt = -0.5*x", "ODE", {"k_mean": 0.5, "k_std": 0.01}, 0.95, 0.003, 0.008)
    assert rep["uncertainty_status"] == "strongly_supported"
