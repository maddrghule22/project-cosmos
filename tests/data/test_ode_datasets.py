import numpy as np
import pandas as pd
import pytest

from cosmos.generators import ODE_BENCHMARKS, generate_ode_dataset


@pytest.mark.parametrize("dataset_id", list(ODE_BENCHMARKS.keys()))
def test_ode_trajectories_increasing_time_and_finite(dataset_id):
    bundle = generate_ode_dataset(dataset_id, n_trajectories=3, n_points=100, seed=42)
    df = bundle["df"]
    spec = bundle["spec"]

    assert df["trajectory_id"].nunique() == 3
    for _, grp in df.groupby("trajectory_id"):
        t = grp["time"].to_numpy()
        assert np.all(np.diff(t) > 0), "Time must be strictly increasing"
        for var in spec.state_variables:
            assert np.all(np.isfinite(grp[var].to_numpy()))


def test_ode_analytical_exponential_decay():
    bundle = generate_ode_dataset("O01", n_trajectories=1, n_points=100, seed=42)
    df = bundle["df"]
    t = df["time"].to_numpy()
    expected = 10.0 * np.exp(-0.5 * t)
    assert np.allclose(df["x_clean"].to_numpy(), expected, atol=1e-7)


def test_ode_noise_and_missingness():
    bundle = generate_ode_dataset("O03", n_trajectories=2, n_points=200, noise_level=0.1, missing_rate=0.2, seed=5)
    df = bundle["df"]
    # Fewer than 400 total rows due to missingness
    assert len(df) < 400
    for _, grp in df.groupby("trajectory_id"):
        assert np.all(np.diff(grp["time"].to_numpy()) > 0)


def test_saved_ode_files_exist():
    for oid in ODE_BENCHMARKS:
        df = pd.read_csv(f"data/synthetic/ode/{oid}/trajectories.csv")
        assert len(df) == 5 * 200
