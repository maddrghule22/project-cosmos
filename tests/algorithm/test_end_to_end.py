"""End-to-end tests for Track A (Algebraic) and Track B (ODE) via cosmos_discover."""

import numpy as np
import pandas as pd

from cosmos.algorithm import COSMOSConfig, cosmos_discover
from cosmos.physics import simulate_harmonic_oscillator


def test_end_to_end_track_a_algebraic():
    rng = np.random.default_rng(42)
    x = rng.uniform(-3.0, 3.0, size=200)
    dummy_1 = rng.normal(0.0, 1.0, size=200)
    y = 2.0 * x**2 + 3.0 * x + 1.0
    df = pd.DataFrame({"x": x, "dummy_1": dummy_1, "y": y})

    x_ood = rng.uniform(4.0, 7.0, size=100)
    ood_df = pd.DataFrame({"x": x_ood, "dummy_1": rng.normal(0, 1, 100), "y": 2.0 * x_ood**2 + 3.0 * x_ood + 1.0})

    cfg = COSMOSConfig(
        seeds=[0, 1],
        niterations=18,
        populations=4,
        population_size=24,
        unary_operators=["square"],
        ground_truth="2*x**2 + 3*x + 1",
    )
    res = cosmos_discover({"df": df, "ood_df": ood_df}, track="algebraic", config=cfg)
    assert res.selected_candidate_id is not None
    assert "x" in res.experiment_metadata["variable_report"]["selected"]
    assert "dummy_1" not in res.experiment_metadata["variable_report"]["selected"]
    ev = next(e for e in res.evaluations if e.equation_id == res.selected_candidate_id)
    assert ev.test_rmse < 1e-4
    assert ev.ood_rmse < 1e-3


def test_end_to_end_track_b_ode():
    frames = []
    for tid, (x0, v0) in enumerate([(1.0, 0.0), (0.0, 2.0), (1.5, -1.0)]):
        t, st = simulate_harmonic_oscillator(x0=x0, v0=v0, omega=2.0, t_end=10.0, n_points=250)
        frames.append(pd.DataFrame({"trajectory_id": tid, "time": t, "x": st[:, 0], "v": st[:, 1]}))
    df = pd.concat(frames, ignore_index=True)

    t_ood, st_ood = simulate_harmonic_oscillator(x0=1.2, v0=0.5, omega=2.0, t_end=12.0, n_points=250)
    ood_df = pd.DataFrame({"trajectory_id": 99, "time": t_ood, "x": st_ood[:, 0], "v": st_ood[:, 1]})

    cfg = COSMOSConfig(ode_degree=2, ode_threshold=0.1, parameters={"omega": 2.0})
    res = cosmos_discover({"df": df, "ood_df": ood_df}, track="ode", config=cfg)
    assert res.selected_candidate_id is not None
    ev = next(e for e in res.evaluations if e.equation_id == res.selected_candidate_id)
    assert ev.validation_rmse < 0.05
    assert ev.ood_rmse < 0.05
    assert ev.physical_status == "Pass"
