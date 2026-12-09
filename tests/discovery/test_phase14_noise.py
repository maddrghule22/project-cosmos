import numpy as np

from cosmos.generators import generate_ode_dataset
from cosmos.preprocessing.noise import (
    add_gaussian_noise,
    add_uniform_noise,
    add_relative_gaussian_noise,
    outlier_noise,
)
from cosmos.preprocessing.denoising import moving_average, savitzky_golay, smoothing_spline
from cosmos.preprocessing.derivatives import (
    finite_difference_derivative,
    savgol_derivative,
    spline_derivative,
)
from cosmos.preprocessing.smoothing import smooth_signal
from cosmos.evaluation.noise_robustness import calculate_noise_robustness, robustness_degradation
from cosmos.discovery.ode.weak_form import estimate_decay_constant_weak, WeakFormODEDiscovery
from cosmos.discovery.ode.sparse_discovery import SparseODEDiscovery


def test_noise_models():
    rng = np.random.default_rng(42)
    x = np.linspace(-2, 2, 500)
    y = 2 * x**2 + 3 * x + 1
    yg = add_gaussian_noise(y, 0.10, rng)
    yu = add_uniform_noise(y, 0.10, rng)
    yr = add_relative_gaussian_noise(y, 0.10, noise_floor=0.01, rng=rng)
    yo = outlier_noise(y, probability=0.05, magnitude=5.0, rng=rng)
    assert np.std(yg - y) > 0 and np.std(yu - y) > 0 and np.std(yr - y) > 0 and np.std(yo - y) > 0

    ma = moving_average(yg, window=5)
    sg = savitzky_golay(yg, window=9, polynomial_order=2)
    sp = smoothing_spline(x, yg)
    assert ma.shape == y.shape and sg.shape == y.shape and sp.shape == y.shape


def test_derivatives_and_smoothing():
    rng = np.random.default_rng(42)
    t = np.linspace(0, 10, 500)
    x_clean = np.exp(-0.5 * t)
    x_noisy = x_clean + rng.normal(0, 0.02, size=len(t))
    true_d = -0.5 * x_clean
    fd_rmse = np.sqrt(np.mean((finite_difference_derivative(x_noisy, t) - true_d) ** 2))
    sg_rmse = np.sqrt(np.mean((savgol_derivative(x_noisy, t[1] - t[0], window_length=21) - true_d) ** 2))
    sp_rmse = np.sqrt(np.mean((spline_derivative(x_noisy, t) - true_d) ** 2))
    assert sg_rmse < fd_rmse
    assert sp_rmse < fd_rmse
    sm = smooth_signal(x_noisy, window_length=15, polyorder=3)
    assert sm.shape == x_noisy.shape


def test_weak_form_decay_and_library():
    t = np.linspace(0, 10, 500)
    x = np.exp(-0.5 * t)
    k_hat = estimate_decay_constant_weak(t, x)
    assert abs(k_hat - 0.5) < 1e-4

    bundle = generate_ode_dataset("O03", n_trajectories=5, n_points=200, noise_level=0.10, seed=42)
    df = bundle["df"]
    tr = df[df["trajectory_id"] < 4]
    te = df[df["trajectory_id"] == 4].sort_values("time")

    wf = WeakFormODEDiscovery(degree=2, threshold=0.2).fit(tr, ["x", "v"])
    sim = wf.simulate_trajectory(te[["x_clean", "v_clean"]].to_numpy()[0], te["time"].to_numpy())
    traj_rmse = float(np.sqrt(np.mean((te[["x_clean", "v_clean"]].to_numpy() - sim) ** 2)))
    assert traj_rmse < 0.25

    sp_fd = SparseODEDiscovery(degree=2, threshold=0.2, diff_method="fd").fit(tr, ["x", "v"])
    assert sp_fd.count_active_terms() >= 2


def test_noise_robustness_metric():
    gt = np.array([1.0, 2.0, 3.0, 4.0])
    res = calculate_noise_robustness(gt, gt + 0.01, tolerance=0.05)
    assert res["within_tolerance"] is True
    assert robustness_degradation(0.5, 0.1) == 0.4
