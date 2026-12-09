import numpy as np
import pandas as pd
import sympy as sp
import pytest

from cosmos.generators import ALGEBRAIC_BENCHMARKS, generate_algebraic_dataset


@pytest.mark.parametrize("dataset_id", list(ALGEBRAIC_BENCHMARKS.keys()))
def test_algebraic_clean_matches_sympy(dataset_id):
    bundle = generate_algebraic_dataset(dataset_id, sample_count=100, seed=42)
    df = bundle["df"]
    spec = bundle["spec"]

    assert len(df) == 100
    assert np.all(np.isfinite(df["y_clean"].to_numpy()))

    # Re-evaluate SymPy ground truth against clean observations
    syms = [sp.Symbol(v) for v in spec.variables]
    expr = sp.sympify(spec.sympy_str, locals={v: sp.Symbol(v) for v in spec.variables})
    fn = sp.lambdify(syms, expr, modules="numpy")
    args = [df[v].to_numpy() for v in spec.variables]
    y_sympy = np.asarray(fn(*args), dtype=float)
    assert np.allclose(df["y_clean"].to_numpy(), y_sympy, atol=1e-10)


def test_algebraic_noise_missing_and_dummy_vars():
    bundle = generate_algebraic_dataset(
        "A02", sample_count=500, noise_level=0.1, missing_rate=0.2, n_dummy_vars=3, seed=7
    )
    df = bundle["df"]
    assert "dummy_1" in df.columns
    assert "dummy_2" in df.columns
    assert "dummy_3" in df.columns
    # Verify missingness rate is close to 20% on observed columns
    obs_cols = ["x", "dummy_1", "dummy_2", "dummy_3", "y"]
    actual_missing = df[obs_cols].isna().to_numpy().mean()
    assert 0.14 < actual_missing < 0.26
    # Verify noise magnitude is roughly 0.1 * std(y_clean) where y is not NaN
    valid = df["y"].notna()
    emp_noise_std = np.std(df.loc[valid, "y"] - df.loc[valid, "y_clean"])
    expected_std = 0.1 * np.std(df["y_clean"])
    assert abs(emp_noise_std - expected_std) / expected_std < 0.25


def test_saved_algebraic_files_exist():
    for aid in ALGEBRAIC_BENCHMARKS:
        df = pd.read_csv(f"data/synthetic/algebraic/{aid}/observations.csv")
        assert len(df) == 500
        assert not df.isna().any().any()
