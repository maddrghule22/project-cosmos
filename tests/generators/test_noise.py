import numpy as np

from cosmos.generators.noise import add_gaussian_noise, add_uniform_noise, add_relative_gaussian_noise


def test_gaussian_noise_scale():
    rng = np.random.default_rng(0)
    y = rng.normal(0.0, 10.0, size=5000)
    y_noisy = add_gaussian_noise(y, noise_level=0.1, seed=42)
    emp_std = np.std(y_noisy - y)
    expected_std = 0.1 * np.std(y)
    assert abs(emp_std - expected_std) / expected_std < 0.05


def test_uniform_and_relative_noise():
    y = np.linspace(1.0, 10.0, 2000)
    y_uni = add_uniform_noise(y, noise_level=0.1, seed=42)
    y_rel = add_relative_gaussian_noise(y, noise_level=0.05, seed=42)
    assert np.std(y_uni - y) > 0
    assert np.std(y_rel - y) > 0
