"""Polynomial feature library and physical coefficient unscaling."""

from typing import Dict, List, Tuple
import numpy as np
from sklearn.preprocessing import PolynomialFeatures


def build_polynomial_library(
    X: np.ndarray,
    feature_names: List[str],
    degree: int = 2,
    include_bias: bool = True,
) -> Tuple[np.ndarray, List[str], PolynomialFeatures]:
    """Expand state/input matrix into polynomial candidate terms."""
    poly = PolynomialFeatures(degree=degree, include_bias=include_bias)
    theta = poly.fit_transform(X)
    names = list(poly.get_feature_names_out(feature_names))
    return theta, names, poly


def unscale_linear_coefficients(
    coef_scaled: np.ndarray,
    intercept_scaled: float,
    scaler_mean: np.ndarray,
    scaler_scale: np.ndarray,
) -> Tuple[np.ndarray, float]:
    """Transform standardized linear/Lasso/Ridge coefficients back to original feature units."""
    scale = np.where(scaler_scale == 0.0, 1.0, scaler_scale)
    coef_orig = coef_scaled / scale
    intercept_orig = float(intercept_scaled - np.sum(coef_orig * scaler_mean))
    return coef_orig, intercept_orig
