"""Imputation strategies and reconstruction quality metrics for Phase 15."""

from typing import Dict, Tuple
import numpy as np
from scipy.interpolate import CubicSpline, interp1d
from sklearn.impute import SimpleImputer


def mean_imputation(X: np.ndarray) -> Tuple[np.ndarray, SimpleImputer]:
    imputer = SimpleImputer(strategy="mean")
    return imputer.fit_transform(X), imputer


def median_imputation(X: np.ndarray) -> Tuple[np.ndarray, SimpleImputer]:
    imputer = SimpleImputer(strategy="median")
    return imputer.fit_transform(X), imputer


def linear_interpolation(t: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Linearly interpolate missing values strictly within observed bounds."""
    t = np.asarray(t, dtype=float)
    y = np.asarray(y, dtype=float)
    valid = np.isfinite(y)
    if valid.sum() < 2:
        raise ValueError("At least two observed values are required")
    interp = interp1d(t[valid], y[valid], kind="linear", bounds_error=False, fill_value=np.nan)
    return interp(t)


def spline_interpolation(t: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Cubic spline interpolation strictly within observed bounds (no silent extrapolation)."""
    t = np.asarray(t, dtype=float)
    y = np.asarray(y, dtype=float)
    valid = np.isfinite(y)
    if valid.sum() < 3:
        raise ValueError("At least three observations are required")
    t_v, y_v = t[valid], y[valid]
    spline = CubicSpline(t_v, y_v, extrapolate=False)
    return spline(t)


def evaluate_imputation_quality(
    y_true: np.ndarray,
    y_imputed: np.ndarray,
    missing_mask: np.ndarray,
) -> Dict[str, float]:
    """Evaluate reconstruction RMSE, MAE, max error, and bias strictly on masked indices."""
    y_t = np.asarray(y_true, dtype=float)[missing_mask]
    y_i = np.asarray(y_imputed, dtype=float)[missing_mask]
    valid = np.isfinite(y_i)
    if not np.any(valid):
        return {"imp_rmse": float("nan"), "imp_mae": float("nan"), "imp_max_err": float("nan"), "imp_bias": float("nan")}
    err = y_i[valid] - y_t[valid]
    return {
        "imp_rmse": float(np.sqrt(np.mean(err ** 2))),
        "imp_mae": float(np.mean(np.abs(err))),
        "imp_max_err": float(np.max(np.abs(err))),
        "imp_bias": float(np.mean(err)),
    }
