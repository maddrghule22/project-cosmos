import numpy as np

from cosmos.generators.ode import load_and_generate_ode


def test_harmonic_oscillator_analytical_and_energy():
    bundle = load_and_generate_ode("configs/datasets/ode_O03.yaml")
    df = bundle["trajectories_df"]
    omega = 2.0

    # Trajectory 0 has IC [1.0, 0.0] -> exact x(t) = cos(2*t)
    t0_df = df[df["trajectory_id"] == 0]
    t = t0_df["time"].to_numpy()
    x_num = t0_df["x_true"].to_numpy()
    v_num = t0_df["v_true"].to_numpy()

    x_exact = np.cos(omega * t)
    rmse = float(np.sqrt(np.mean((x_num - x_exact) ** 2)))
    assert rmse < 1e-8

    energy = 0.5 * (v_num ** 2) + 0.5 * (omega ** 2) * (x_num ** 2)
    rel_drift = np.max(np.abs(energy - energy[0])) / energy[0]
    assert rel_drift < 1e-7

    # Preserves both original and first-order representations
    assert bundle["equation_json"]["original_equation"] == "d2x/dt2 = -w**2*x"
    assert len(bundle["equation_json"]["first_order_system"]) == 2
