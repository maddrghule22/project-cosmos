"""Signal smoothing utilities for noisy observations."""

import numpy as np
from scipy.signal import savgol_filter


def smooth_signal(
    y: np.ndarray,
    window_length: int = 11,
    polyorder: int = 3,
) -> np.ndarray:
    y = np.asarray(y, dtype=float)
    if window_length % 2 == 0:
        raise ValueError("Window length must be odd")
    if window_length <= polyorder:
        raise ValueError("Window length must exceed polynomial order")
    if window_length > len(y):
        raise ValueError("Window length exceeds signal length")
    return savgol_filter(y, window_length=window_length, polyorder=polyorder)
