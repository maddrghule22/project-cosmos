"""Sparse STLSQ PDE discovery and built-in 1D+time PDE benchmark generators."""

from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter


@dataclass(frozen=True)
class PDELawSpec:
    law_id: str
    name: str
    equation: str
    spatial_range: Tuple[float, float]
    t_end: float
    nx: int
    nt: int
    rhs_step: Callable[[np.ndarray, float, float], np.ndarray]


def _stlsq(Theta: np.ndarray, y: np.ndarray, threshold: float, max_iter: int = 10) -> np.ndarray:
    """Sequential Thresholded Least Squares (STLSQ) for sparse PDE recovery."""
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


class SparsePDEDiscovery:
    """Discover 1D+time governing PDEs du/dt = F(1, u, u^2, u_x, u_xx, u*u_x, ...) via STLSQ."""

    def __init__(
        self,
        max_spatial_order: int = 2,
        threshold: float = 0.05,
        smooth_window: int = 0,
    ):
        self.max_spatial_order = max_spatial_order
        self.threshold = threshold
        self.smooth_window = smooth_window
        self.feature_names: List[str] = []
        self.coef_: Optional[np.ndarray] = None
        self.residual_rmse_: float = float("inf")
        self.equation_: str = ""

    def _build_library(
        self,
        df: pd.DataFrame,
        time_col: str = "time",
        spatial_col: str = "x",
        state_col: str = "u",
    ) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        piv = df.pivot_table(index=time_col, columns=spatial_col, values=state_col, aggfunc="mean")
        piv = piv.sort_index(axis=0).sort_index(axis=1).interpolate(axis=1).ffill().bfill()
        t_vals = piv.index.to_numpy(dtype=float)
        x_vals = piv.columns.to_numpy(dtype=float)
        U = piv.to_numpy(dtype=float)

        if len(t_vals) < 5 or len(x_vals) < 7:
            raise ValueError("PDE discovery requires at least 5 time steps and 7 spatial grid points.")

        if self.smooth_window >= 5 and self.smooth_window % 2 == 1 and len(x_vals) > self.smooth_window:
            U = savgol_filter(U, window_length=self.smooth_window, polyorder=3, axis=1)

        u_t = np.gradient(U, t_vals, axis=0)
        u_x = np.gradient(U, x_vals, axis=1)
        u_xx = np.gradient(u_x, x_vals, axis=1)

        # Trim 2 boundary points on each axis to avoid finite-difference edge artifacts
        sl_t = slice(2, -2)
        sl_x = slice(2, -2)
        u_c = U[sl_t, sl_x].ravel()
        ut_c = u_t[sl_t, sl_x].ravel()
        ux_c = u_x[sl_t, sl_x].ravel()
        uxx_c = u_xx[sl_t, sl_x].ravel()

        cols = [
            ("1", np.ones_like(u_c)),
            ("u", u_c),
            ("u^2", u_c ** 2),
            ("du/dx", ux_c),
            ("d2u/dx2", uxx_c),
            ("u*du/dx", u_c * ux_c),
        ]
        if self.max_spatial_order >= 3:
            u_xxx = np.gradient(u_xx, x_vals, axis=1)
            cols.append(("d3u/dx3", u_xxx[sl_t, sl_x].ravel()))

        names = [c[0] for c in cols]
        Theta = np.column_stack([c[1] for c in cols])
        return Theta, ut_c, names

    def fit(
        self,
        df: pd.DataFrame,
        time_col: str = "time",
        spatial_col: str = "x",
        state_col: str = "u",
    ) -> "SparsePDEDiscovery":
        Theta, ut, names = self._build_library(df, time_col=time_col, spatial_col=spatial_col, state_col=state_col)
        Xi = _stlsq(Theta, ut, threshold=self.threshold)
        self.feature_names = names
        self.coef_ = Xi
        pred = Theta @ Xi
        self.residual_rmse_ = float(np.sqrt(np.mean((ut - pred) ** 2)))
        terms = [
            f"{coef:.4f}*{name}" if name != "1" else f"{coef:.4f}"
            for coef, name in zip(Xi, names)
            if abs(coef) > 1e-9
        ]
        self.equation_ = f"d{state_col}/dt = " + (" + ".join(terms) if terms else "0")
        return self

    def evaluate_residual(
        self,
        df: pd.DataFrame,
        time_col: str = "time",
        spatial_col: str = "x",
        state_col: str = "u",
    ) -> float:
        if self.coef_ is None:
            raise RuntimeError("Model has not been fitted.")
        Theta, ut, _ = self._build_library(df, time_col=time_col, spatial_col=spatial_col, state_col=state_col)
        pred = Theta @ self.coef_
        return float(np.sqrt(np.mean((ut - pred) ** 2)))


def _simulate_periodic_pde(
    x: np.ndarray,
    t_end: float,
    nt: int,
    u0: np.ndarray,
    rhs_fn: Callable[[np.ndarray, float, float], np.ndarray],
) -> Tuple[np.ndarray, np.ndarray]:
    dx = float(x[1] - x[0])
    t_grid = np.linspace(0.0, t_end, nt)
    dt = float(t_grid[1] - t_grid[0])
    substeps = max(10, int(np.ceil(dt / (0.05 * dx * dx))))
    sub_dt = dt / substeps

    U = np.zeros((nt, len(x)), dtype=float)
    u = u0.copy()
    U[0] = u
    for i in range(1, nt):
        for _ in range(substeps):
            k1 = rhs_fn(u, dx, sub_dt)
            k2 = rhs_fn(u + 0.5 * sub_dt * k1, dx, sub_dt)
            k3 = rhs_fn(u + 0.5 * sub_dt * k2, dx, sub_dt)
            k4 = rhs_fn(u + sub_dt * k3, dx, sub_dt)
            u = u + (sub_dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        U[i] = u
    return t_grid, U


def _cd1(u: np.ndarray, dx: float) -> np.ndarray:
    return (np.roll(u, -1) - np.roll(u, 1)) / (2.0 * dx)


def _cd2(u: np.ndarray, dx: float) -> np.ndarray:
    return (np.roll(u, -1) - 2.0 * u + np.roll(u, 1)) / (dx ** 2)


PDE_LAWS: Dict[str, PDELawSpec] = {
    "P01_heat_equation": PDELawSpec(
        "P01_heat_equation",
        "1D Heat / Diffusion Equation",
        "du/dt = 0.1 * d2u/dx2",
        (0.0, 2.0 * np.pi),
        1.5,
        64,
        40,
        lambda u, dx, _: 0.1 * _cd2(u, dx),
    ),
    "P02_advection": PDELawSpec(
        "P02_advection",
        "1D Linear Advection Equation",
        "du/dt = -1.5 * du/dx",
        (0.0, 2.0 * np.pi),
        1.5,
        64,
        40,
        lambda u, dx, _: -1.5 * _cd1(u, dx),
    ),
    "P03_advection_diffusion": PDELawSpec(
        "P03_advection_diffusion",
        "Advection-Diffusion Equation",
        "du/dt = -1.0 * du/dx + 0.08 * d2u/dx2",
        (0.0, 2.0 * np.pi),
        1.5,
        64,
        40,
        lambda u, dx, _: -1.0 * _cd1(u, dx) + 0.08 * _cd2(u, dx),
    ),
    "P04_burgers": PDELawSpec(
        "P04_burgers",
        "Viscous Burgers' Equation",
        "du/dt = -1.0 * u * du/dx + 0.08 * d2u/dx2",
        (0.0, 2.0 * np.pi),
        1.2,
        64,
        40,
        lambda u, dx, _: -u * _cd1(u, dx) + 0.08 * _cd2(u, dx),
    ),
    "P05_reaction_diffusion": PDELawSpec(
        "P05_reaction_diffusion",
        "Fisher-KPP Reaction-Diffusion Equation",
        "du/dt = 0.08 * d2u/dx2 + 0.5 * u - 0.5 * u^2",
        (0.0, 2.0 * np.pi),
        1.5,
        64,
        40,
        lambda u, dx, _: 0.08 * _cd2(u, dx) + 0.5 * u - 0.5 * (u ** 2),
    ),
}


def sample_pde_law(
    law_id: str,
    noise_level: float = 0.005,
    seed: int = 42,
) -> Tuple[pd.DataFrame, PDELawSpec]:
    spec = PDE_LAWS[law_id]
    x = np.linspace(spec.spatial_range[0], spec.spatial_range[1], spec.nx, endpoint=False)
    u0 = 0.6 + 0.4 * np.sin(x) + 0.2 * np.cos(2.0 * x)
    t_grid, U = _simulate_periodic_pde(x, spec.t_end, spec.nt, u0, spec.rhs_step)
    rng = np.random.default_rng(seed)
    su = max(float(np.std(U)), 1e-8)
    U_obs = U + rng.normal(0.0, noise_level * su, size=U.shape)

    tt, xx = np.meshgrid(t_grid, x, indexing="ij")
    df = pd.DataFrame({
        "time": tt.ravel(),
        "x": xx.ravel(),
        "u": U_obs.ravel(),
    })
    return df, spec
