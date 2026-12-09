import numpy as np

from cosmos.generators import generate_ode_dataset
from cosmos.models.baselines.ode import SparseODEBaseline, estimate_ode_derivatives


def test_sparse_ode_baseline_harmonic_oscillator():
    bundle = generate_ode_dataset("O03", n_trajectories=5, n_points=200, noise_level=0.0, seed=42)
    df = bundle["df"]
    train_df = df[df["trajectory_id"] < 4]
    test_df = df[df["trajectory_id"] == 4].sort_values("time")

    X_tr, dX_tr = estimate_ode_derivatives(train_df, ["x_clean", "v_clean"], method="gradient")
    model = SparseODEBaseline(degree=2, method="lasso", alpha=0.001)
    model.fit(X_tr, dX_tr, state_names=["x", "v"])

    X_te = test_df[["x_clean", "v_clean"]].to_numpy()
    t_te = test_df["time"].to_numpy()
    X_sim = model.simulate_trajectory(X_te[0], t_te)
    traj_rmse = float(np.sqrt(np.mean((X_te - X_sim) ** 2)))
    assert traj_rmse < 0.05
    assert model.count_active_terms() >= 2
