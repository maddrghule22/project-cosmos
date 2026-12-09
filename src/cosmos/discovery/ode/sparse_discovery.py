"""Sparse ODE discovery comparing FD, Savitzky-Golay, and Spline derivatives with STLSQ."""

from typing import List, Optional
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from sklearn.preprocessing import PolynomialFeatures

from cosmos.preprocessing.derivatives import (
    finite_difference_derivative,
    savgol_derivative,
    spline_derivative,
)
from .weak_form import _stlsq


def stlsq(A: np.ndarray, b: np.ndarray, threshold: float = 0.05) -> np.ndarray:
    return _stlsq(A, b, threshold=threshold)


class SparseODEDiscovery:
    """STLSQ-based sparse ODE discovery with selectable derivative estimator."""

    def __init__(
        self,
        degree: int = 2,
        threshold: float = 0.05,
        diff_method: str = "fd",
    ):
        self.degree = degree
        self.threshold = threshold
        self.diff_method = diff_method
        self.library = PolynomialFeatures(degree=degree, include_bias=True)
        self.feature_names: List[str] = []
        self.coef_matrix_: Optional[np.ndarray] = None

    def fit(self, df: pd.DataFrame, state_cols: List[str]) -> "SparseODEDiscovery":
        X_all = []
        dX_all = []
        for _, grp in df.groupby("trajectory_id"):
            grp = grp.sort_values("time")
            t = grp["time"].to_numpy(dtype=float)
            S = grp[state_cols].to_numpy(dtype=float)
            dt = float(np.median(np.diff(t)))
            derivs = []
            for j in range(S.shape[1]):
                if self.diff_method == "fd":
                    derivs.append(finite_difference_derivative(S[:, j], t))
                elif self.diff_method == "savgol":
                    win = min(21, len(t) if len(t) % 2 == 1 else len(t) - 1)
                    derivs.append(savgol_derivative(S[:, j], dt=dt, window_length=max(5, win), polyorder=3))
                elif self.diff_method == "spline":
                    derivs.append(spline_derivative(S[:, j], t))
                else:
                    raise ValueError(f"Unsupported diff_method: {self.diff_method}")
            X_all.append(S)
            dX_all.append(np.column_stack(derivs))

        X_mat = np.vstack(X_all)
        dX_mat = np.vstack(dX_all)
        theta = self.library.fit_transform(X_mat)
        self.feature_names = list(self.library.get_feature_names_out(state_cols))
        coefs = [stlsq(theta, dX_mat[:, j], threshold=self.threshold) for j in range(dX_mat.shape[1])]
        self.coef_matrix_ = np.vstack(coefs)
        return self

    def predict_derivative(self, states: np.ndarray) -> np.ndarray:
        return self.library.transform(states) @ self.coef_matrix_.T

    def simulate_trajectory(self, y0: np.ndarray, t_eval: np.ndarray) -> np.ndarray:
        def rhs(t, y):
            dy = (self.coef_matrix_ @ self.library.transform(y.reshape(1, -1)).T).ravel()
            return np.clip(dy, -1e6, 1e6)

        sol = solve_ivp(rhs, (float(t_eval[0]), float(t_eval[-1])), y0, t_eval=t_eval, method="RK45", rtol=1e-7, atol=1e-9)
        if not sol.success:
            raise RuntimeError(sol.message)
        return sol.y.T

    def count_active_terms(self) -> int:
        return int(np.sum(np.abs(self.coef_matrix_) > 1e-6))
