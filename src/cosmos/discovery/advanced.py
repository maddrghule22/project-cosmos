"""Advanced equation discovery tracks: 2D+time PDEs, Stochastic SDEs, and Implicit laws f(X)=0."""

from typing import List, Optional, Tuple
import numpy as np
import pandas as pd
from sklearn.preprocessing import PolynomialFeatures


def _stlsq(Theta: np.ndarray, y: np.ndarray, threshold: float, max_iter: int = 10) -> np.ndarray:
    Xi, *_ = np.linalg.lstsq(Theta, y, rcond=None)
    for _ in range(max_iter):
        small = np.abs(Xi) < threshold
        Xi[small] = 0.0
        big = ~small
        if not np.any(big):
            break
        Xi_sub, *_ = np.linalg.lstsq(Theta[:, big], y, rcond=None)
        Xi[big] = Xi_sub
    return Xi


class SparsePDE2DDiscovery:
    """Discover 2D+time PDEs du/dt = F(1, u, u^2, du/dx, du/dy, d2u/dx2, d2u/dy2) via STLSQ."""

    def __init__(self, threshold: float = 0.05):
        self.threshold = threshold
        self.feature_names: List[str] = []
        self.coef_: Optional[np.ndarray] = None
        self.equation_: str = ""
        self.residual_rmse_: float = float("inf")

    def _build_library(
        self,
        df: pd.DataFrame,
        time_col: str = "time",
        x_col: str = "x",
        y_col: str = "y",
        state_col: str = "u",
    ) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        t_vals = np.sort(df[time_col].unique().astype(float))
        x_vals = np.sort(df[x_col].unique().astype(float))
        y_vals = np.sort(df[y_col].unique().astype(float))
        if len(t_vals) < 5 or len(x_vals) < 6 or len(y_vals) < 6:
            raise ValueError("2D PDE discovery requires at least 5 time steps and a 6x6 spatial grid.")

        grouped = df.groupby([time_col, x_col, y_col])[state_col].mean()
        idx = pd.MultiIndex.from_product([t_vals, x_vals, y_vals], names=[time_col, x_col, y_col])
        U = grouped.reindex(idx).to_numpy(dtype=float).reshape(len(t_vals), len(x_vals), len(y_vals))
        if not np.isfinite(U).all():
            raise ValueError("2D PDE grid has missing values; please provide a complete (time, x, y, u) grid.")

        u_t = np.gradient(U, t_vals, axis=0)
        u_x = np.gradient(U, x_vals, axis=1)
        u_y = np.gradient(U, y_vals, axis=2)
        u_xx = np.gradient(u_x, x_vals, axis=1)
        u_yy = np.gradient(u_y, y_vals, axis=2)

        sl_t, sl_x, sl_y = slice(2, -2), slice(2, -2), slice(2, -2)
        u_c = U[sl_t, sl_x, sl_y].ravel()
        ut_c = u_t[sl_t, sl_x, sl_y].ravel()
        ux_c = u_x[sl_t, sl_x, sl_y].ravel()
        uy_c = u_y[sl_t, sl_x, sl_y].ravel()
        uxx_c = u_xx[sl_t, sl_x, sl_y].ravel()
        uyy_c = u_yy[sl_t, sl_x, sl_y].ravel()

        cols = [
            ("1", np.ones_like(u_c)),
            ("u", u_c),
            ("u^2", u_c ** 2),
            ("du/dx", ux_c),
            ("du/dy", uy_c),
            ("d2u/dx2", uxx_c),
            ("d2u/dy2", uyy_c),
        ]
        return np.column_stack([c[1] for c in cols]), ut_c, [c[0] for c in cols]

    def fit(self, df: pd.DataFrame, time_col: str = "time", x_col: str = "x", y_col: str = "y", state_col: str = "u") -> "SparsePDE2DDiscovery":
        Theta, ut, names = self._build_library(df, time_col, x_col, y_col, state_col)
        Xi = _stlsq(Theta, ut, threshold=self.threshold)
        self.feature_names = names
        self.coef_ = Xi
        self.residual_rmse_ = float(np.sqrt(np.mean((ut - Theta @ Xi) ** 2)))
        terms = [
            f"{coef:.4f}*{name}" if name != "1" else f"{coef:.4f}"
            for coef, name in zip(Xi, names)
            if abs(coef) > 1e-9
        ]
        self.equation_ = f"d{state_col}/dt = " + (" + ".join(terms) if terms else "0")
        return self


class SparseSDEDiscovery:
    """Discover 1D Stochastic Differential Equations dx = f(x)*dt + g(x)*dW_t."""

    def __init__(self, degree: int = 2, threshold: float = 0.05):
        self.degree = degree
        self.threshold = threshold
        self.drift_equation_: str = ""
        self.diffusion_sigma_: float = 0.0
        self.equation_: str = ""
        self.residual_rmse_: float = float("inf")

    def fit(self, df: pd.DataFrame, time_col: str = "time", state_col: str = "x") -> "SparseSDEDiscovery":
        s_df = df.sort_values(time_col)
        t = s_df[time_col].to_numpy(dtype=float)
        x = s_df[state_col].to_numpy(dtype=float)
        dt = np.diff(t)
        dx = np.diff(x)
        valid = dt > 1e-12
        dt = dt[valid]
        dx = dx[valid]
        x_prev = x[:-1][valid]
        if len(dt) < 10:
            raise ValueError("SDE discovery requires at least 10 valid time steps.")

        drift_obs = dx / dt
        poly = PolynomialFeatures(degree=self.degree, include_bias=True)
        Theta = poly.fit_transform(x_prev.reshape(-1, 1))
        names = [n.replace("x0", state_col).replace(" ", "*") for n in poly.get_feature_names_out(["x0"])]
        Xi = _stlsq(Theta, drift_obs, threshold=self.threshold)

        drift_pred = Theta @ Xi
        resid = dx - drift_pred * dt
        sigma = float(np.sqrt(np.mean((resid ** 2) / dt)))
        self.diffusion_sigma_ = sigma
        self.residual_rmse_ = float(np.sqrt(np.mean((drift_obs - drift_pred) ** 2)))
        terms = [
            f"{c:.4f}*{n}" if n != "1" else f"{c:.4f}"
            for c, n in zip(Xi, names)
            if abs(c) > 1e-9
        ]
        self.drift_equation_ = " + ".join(terms) if terms else "0"
        self.equation_ = f"d{state_col} = ({self.drift_equation_})*dt + {sigma:.4f}*dW_t"
        return self


class ImplicitEquationDiscovery:
    """Discover implicit algebraic / conservation laws f(X) = 0 via SVD nullspace."""

    def __init__(self, degree: int = 2, threshold: float = 0.05):
        self.degree = degree
        self.threshold = threshold
        self.equation_: str = ""
        self.residual_rmse_: float = float("inf")

    def fit(self, df: pd.DataFrame, cols: List[str]) -> "ImplicitEquationDiscovery":
        X = df[cols].to_numpy(dtype=float)
        if len(X) < 10:
            raise ValueError("Implicit equation discovery requires at least 10 rows.")
        poly = PolynomialFeatures(degree=self.degree, include_bias=True)
        Theta = poly.fit_transform(X)
        raw_names = poly.get_feature_names_out(cols)
        names = [n.replace(" ", "*") for n in raw_names]

        # SVD nullspace: smallest right singular vector gives candidate f(X) = 0
        _, _, vt = np.linalg.svd(Theta, full_matrices=False)
        w = vt[-1].copy()
        w[np.abs(w) < self.threshold] = 0.0
        max_abs = float(np.max(np.abs(w)))
        if max_abs > 1e-12:
            w = w / max_abs

        self.residual_rmse_ = float(np.sqrt(np.mean((Theta @ w) ** 2)))
        terms = [
            f"{coef:.4f}*{name}" if name != "1" else f"{coef:.4f}"
            for coef, name in zip(w, names)
            if abs(coef) > 1e-9
        ]
        self.equation_ = (" + ".join(terms) if terms else "0") + " = 0"
        return self
