"""Verify that COSMOSConfig ablation flags genuinely bypass disabled modules."""

import numpy as np
import pandas as pd

from cosmos.algorithm import COSMOSConfig, cosmos_discover
from cosmos.validation import ACCELERATION, LENGTH, TIME


def test_ablation_flags_bypass_modules():
    rng = np.random.default_rng(7)
    x = rng.uniform(-2.0, 2.0, size=120)
    d1 = rng.normal(0.0, 1.0, size=120)
    y = 2.0 * x**2 + 3.0 * x + 1.0
    df = pd.DataFrame({"x": x, "dummy_1": d1, "y": y})
    ood_df = pd.DataFrame({"x": rng.uniform(3.0, 5.0, 60), "dummy_1": rng.normal(0, 1, 60), "y": 0.0})
    ood_df["y"] = 2.0 * ood_df["x"] ** 2 + 3.0 * ood_df["x"] + 1.0

    # A1: variable screening disabled -> dummy_1 remains in selected variables
    res_a1 = cosmos_discover(
        {"df": df, "ood_df": ood_df},
        track="algebraic",
        config=COSMOSConfig(
            seeds=[0], niterations=8, populations=2, population_size=16,
            unary_operators=["square"], use_variable_screening=False,
        ),
    )
    assert "dummy_1" in res_a1.experiment_metadata["variable_report"]["selected"]

    # A3: uncertainty disabled -> stability_score fixed at 0.5
    res_a3 = cosmos_discover(
        {"df": df, "ood_df": ood_df},
        track="algebraic",
        config=COSMOSConfig(
            seeds=[0, 1], niterations=8, populations=2, population_size=16,
            unary_operators=["square"], use_uncertainty_estimation=False,
        ),
    )
    assert all(e.stability_score == 0.5 for e in res_a3.evaluations)

    # A4: physics validation disabled -> physical_status stays default "Pass" without check
    res_a4 = cosmos_discover(
        {"df": df, "ood_df": ood_df},
        track="algebraic",
        config=COSMOSConfig(
            seeds=[0], niterations=8, populations=2, population_size=16,
            unary_operators=["square"], use_physics_validation=False,
            lhs_symbol="a", symbol_dims={"a": ACCELERATION, "x": LENGTH, "t": TIME},
        ),
    )
    assert all(e.physical_status == "Pass" for e in res_a4.evaluations)

    # A5: OOD evaluation disabled -> ood_rmse is None inside DiscoveryResult
    res_a5 = cosmos_discover(
        {"df": df, "ood_df": ood_df},
        track="algebraic",
        config=COSMOSConfig(
            seeds=[0], niterations=8, populations=2, population_size=16,
            unary_operators=["square"], use_ood_evaluation=False,
        ),
    )
    assert all(e.ood_rmse is None for e in res_a5.evaluations)
