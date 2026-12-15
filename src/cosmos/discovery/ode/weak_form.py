"""Weak-form (integral) ODE discovery avoiding pointwise noisy derivatives."""

from typing import List, Optional, Tuple
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp, trapezoid
from sklearn.preprocessing import PolynomialFeatures


def estimate_decay_constant_weak(t: np.ndarray, x: np.ndarray) -> float:
    """Estimate k in dx/dt = -k*x over [t_0, t_end] via trapezoidal integration."""
    t = np.asarray(t, dtype=float)
    x = np.asarray(x, dtype=float)
    if len(t) != len(x):
        raise ValueError("Time and state lengths differ")
    if len(t) < 2:
        raise ValueError("At least two observations are required")
    if not np.all(np.diff(t) > 0):
        raise ValueError("Time must be strictly increasing")
    integral = float(trapezoid(x, t))
    if np.isclose(integral, 0.0):
        raise ValueError("Integral is too close to zero")
    return float(-(x[-1] - x[0]) / integral)


def _stlsq(A: np.ndarray, b: np.ndarray, threshold: float = 0.05, alpha: float = 1e-2, max_iter: int = 10) -> np.ndarray:
    """Ridge-regularized Sequentially Thresholded Least Squares."""
    n_feat = A.shape[1]
    xi = np.linalg.solve(A.T @ A + alpha * np.eye(n_feat), A.T @ b)
    for _ in range(max_iter):
        small = np.abs(xi) < threshold
        xi[small] = 0.0
        big = ~small
        if not np.any(big):
            break
        A_sub = A[:, big]
        xi_sub = np.linalg.solve(A_sub.T @ A_sub + alpha * np.eye(A_sub.shape[1]), A_sub.T @ b)
        xi_new = np.zeros_like(xi)
        xi_new[big] = xi_sub
        if np.allclose(xi, xi_new):
            break
        xi = xi_new
    return xi


class WeakFormODEDiscovery:
    """Multi-interval integral weak-form sparse ODE discovery."""

    def __init__(
        self,
        degree: int = 2,
        threshold: float = 0.05,
        n_intervals: int = 25,
        window_points: int = 30,
    ):
        self.degree = degree
        self.threshold = threshold
        self.n_intervals = n_intervals
        self.window_points = window_points
        self.library = PolynomialFeatures(degree=degree, include_bias=True)
        self.feature_names: List[str] = []
        self.coef_matrix_: Optional[np.ndarray] = None  # shape (n_states, n_features)

    def fit(self, df: pd.DataFrame, state_cols: List[str]) -> "WeakFormODEDiscovery":
        """Build weak-form integral equations across trajectories and solve via STLSQ."""
        rows_A = []
        rows_B = []

        # Fit library feature names once
        sample_X = df[state_cols].to_numpy(dtype=float)
        self.library.fit(sample_X)
        self.feature_names = list(self.library.get_feature_names_out(state_cols))

        for _, grp in df.groupby("trajectory_id"):
            grp = grp.sort_values("time")
            t = grp["time"].to_numpy(dtype=float)
            X = grp[state_cols].to_numpy(dtype=float)
            theta = self.library.transform(X)
            n = len(t)
            w = min(self.window_points, max(4, n // 4))
            starts = np.linspace(0, max(0, n - w), self.n_intervals, dtype=int)
            for s in starts:
                e = min(n, s + w)
                if e - s < 3:
                    continue
                t_sub = t[s:e]
                # Integral of each candidate library column over [t_s, t_{e-1}]
                int_theta = trapezoid(theta[s:e, :], t_sub, axis=0)
                # State difference X(t_b) - X(t_a)
                dx_diff = X[e - 1, :] - X[s, :]
                rows_A.append(int_theta)
                rows_B.append(dx_diff)

        A = np.vstack(rows_A)
        B = np.vstack(rows_B)
        coefs = []
        for j in range(B.shape[1]):
            xi = _stlsq(A, B[:, j], threshold=self.threshold)
            coefs.append(xi)
        self.coef_matrix_ = np.vstack(coefs)
        return self

    def predict_derivative(self, states: np.ndarray) -> np.ndarray:
        theta = self.library.transform(states)
        return theta @ self.coef_matrix_.T

    def simulate_trajectory(self, y0: np.ndarray, t_eval: np.ndarray) -> np.ndarray:
        def rhs(t, y):
            if np.any(np.abs(y) > 1e3):
                return np.zeros_like(y)
            dy = (self.coef_matrix_ @ self.library.transform(y.reshape(1, -1)).T).ravel()
            return np.clip(dy, -1e4, 1e4)

        sol = solve_ivp(rhs, (float(t_eval[0]), float(t_eval[-1])), y0, t_eval=t_eval, method="RK45", rtol=1e-6, atol=1e-8, max_step=0.5)
        if not sol.success:
            raise RuntimeError(sol.message)
        return sol.y.T

    def count_active_terms(self) -> int:
        return int(np.sum(np.abs(self.coef_matrix_) > 1e-6))
