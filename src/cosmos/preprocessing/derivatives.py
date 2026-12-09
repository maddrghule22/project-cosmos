"""Numerical derivative estimation methods for noisy trajectories."""

import numpy as np
from scipy.interpolate import UnivariateSpline
from scipy.signal import savgol_filter


def finite_difference_derivative(x: np.ndarray, t: np.ndarray) -> np.ndarray:
    return np.gradient(np.asarray(x, dtype=float), np.asarray(t, dtype=float))


def savgol_derivative(
    x: np.ndarray,
    dt: float,
    window_length: int = 11,
    polyorder: int = 3,
) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    if window_length % 2 == 0:
        raise ValueError("Window length must be odd")
    if window_length > len(x):
        raise ValueError("Window too large")
    return savgol_filter(x, window_length=window_length, polyorder=polyorder, deriv=1, delta=dt)


def spline_derivative(
    x: np.ndarray,
    t: np.ndarray,
    s: float | None = None,
) -> np.ndarray:
    t = np.asarray(t, dtype=float)
    x = np.asarray(x, dtype=float)
    if s is None:
        s = len(t) * (0.10 * float(np.std(x))) ** 2
    spl = UnivariateSpline(t, x, s=s)
    return spl.derivative(n=1)(t)
