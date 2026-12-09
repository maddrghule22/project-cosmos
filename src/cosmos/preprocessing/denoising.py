"""Denoising strategies (D01 Moving Average, D02 Savitzky-Golay, D03 Smoothing Spline)."""

import numpy as np
from scipy.interpolate import UnivariateSpline
from scipy.ndimage import uniform_filter1d
from scipy.signal import savgol_filter


def moving_average(y: np.ndarray, window: int = 5) -> np.ndarray:
    """D01: Moving average filter."""
    if window < 1:
        raise ValueError("Window must be positive")
    return uniform_filter1d(np.asarray(y, dtype=float), size=window, mode="nearest")


def savitzky_golay(y: np.ndarray, window: int = 9, polynomial_order: int = 2) -> np.ndarray:
    """D02: Savitzky-Golay local polynomial filter."""
    if window % 2 == 0:
        raise ValueError("Window must be odd")
    if polynomial_order >= window:
        raise ValueError("Polynomial order must be smaller than window")
    return savgol_filter(np.asarray(y, dtype=float), window_length=window, polyorder=polynomial_order)


def smoothing_spline(x: np.ndarray, y: np.ndarray, s: float | None = None) -> np.ndarray:
    """D03: Smoothing spline reconstruction on sorted x."""
    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    order = np.argsort(x_arr)
    xs, ys = x_arr[order], y_arr[order]
    if s is None:
        s = len(xs) * (0.10 * float(np.std(ys))) ** 2
    spl = UnivariateSpline(xs, ys, s=s)
    out = np.empty_like(y_arr)
    out[order] = spl(xs)
    return out
