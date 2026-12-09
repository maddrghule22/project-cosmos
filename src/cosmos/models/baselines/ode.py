"""Track B: Sparse and polynomial ODE regression baselines."""

from typing import Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.signal import savgol_filter
from sklearn.linear_model import Lasso, LinearRegression, Ridge
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

from .feature_library import unscale_linear_coefficients


def estimate_ode_derivatives(
    df: pd.DataFrame,
    state_cols: List[str],
    method: str = "gradient",
    savgol_window: int = 15,
) -> Tuple[np.ndarray, np.ndarray]:
    """Stack states X and estimated derivatives dX/dt per trajectory_id."""
    states_list = []
    derivs_list = []
    for _, grp in df.groupby("trajectory_id"):
        grp = grp.sort_values("time")
        t = grp["time"].to_numpy(dtype=float)
        S = grp[state_cols].to_numpy(dtype=float)
        if method == "gradient":
            dS = np.column_stack([np.gradient(S[:, i], t) for i in range(S.shape[1])])
        elif method == "savgol":
            dt = float(np.median(np.diff(t)))
            win = min(savgol_window, len(t) if len(t) % 2 == 1 else len(t) - 1)
            dS = np.column_stack([
                savgol_filter(S[:, i], window_length=max(5, win), polyorder=3, deriv=1, delta=dt)
                for i in range(S.shape[1])
            ])
        else:
            raise ValueError(f"Unsupported differentiation method: {method}")
        states_list.append(S)
        derivs_list.append(dS)
    return np.vstack(states_list), np.vstack(derivs_list)


class SparseODEBaseline:
    """Polynomial library + sparse/regularized ODE derivative regressor."""

    def __init__(
        self,
        degree: int = 2,
        method: str = "lasso",
        alpha: float = 0.001,
        threshold: float = 1e-3,
    ):
        self.degree = degree
        self.method = method
        self.alpha = alpha
        self.threshold = threshold
        self.library = PolynomialFeatures(degree=degree, include_bias=True)
        self.scaler = StandardScaler()
        self.models: List = []
        self.feature_names: List[str] = []
        self.coef_matrix_: Optional[np.ndarray] = None  # shape (n_states, n_features)

    def fit(
        self,
        states: np.ndarray,
        derivatives: np.ndarray,
        state_names: Optional[List[str]] = None,
    ) -> "SparseODEBaseline":
        theta = self.library.fit_transform(states)
        if state_names is None:
            state_names = [f"x{i}" for i in range(states.shape[1])]
        self.feature_names = list(self.library.get_feature_names_out(state_names))
        theta_scaled = self.scaler.fit_transform(theta)

        self.models = []
        unscaled_rows = []
        for i in range(derivatives.shape[1]):
            if self.method == "lasso":
                model = Lasso(alpha=self.alpha, max_iter=20000)
            elif self.method == "ridge":
                model = Ridge(alpha=self.alpha)
            elif self.method == "ols":
                model = LinearRegression()
            else:
                raise ValueError(f"Unsupported method: {self.method}")
            model.fit(theta_scaled, derivatives[:, i])
            self.models.append(model)

            c_orig, b_orig = unscale_linear_coefficients(
                model.coef_, model.intercept_, self.scaler.mean_, self.scaler.scale_
            )
            # Fold intercept into constant term '1' (index 0)
            c_orig[0] += b_orig
            c_orig[np.abs(c_orig) < self.threshold] = 0.0
            unscaled_rows.append(c_orig)

        self.coef_matrix_ = np.vstack(unscaled_rows)
        return self

    def predict(self, states: np.ndarray) -> np.ndarray:
        theta = self.library.transform(states)
        theta_scaled = self.scaler.transform(theta)
        return np.column_stack([m.predict(theta_scaled) for m in self.models])

    def simulate_trajectory(
        self,
        y0: np.ndarray,
        t_eval: np.ndarray,
        rtol: float = 1e-7,
        atol: float = 1e-9,
    ) -> np.ndarray:
        """Forward-integrate the learned ODE vector field via solve_ivp."""
        if self.coef_matrix_ is None:
            raise RuntimeError("Model must be fitted before simulating trajectories.")

        def rhs(t: float, y: np.ndarray) -> np.ndarray:
            theta_y = self.library.transform(y.reshape(1, -1))
            dy = (self.coef_matrix_ @ theta_y.T).ravel()
            return np.clip(dy, -1e6, 1e6)

        sol = solve_ivp(
            rhs,
            (float(t_eval[0]), float(t_eval[-1])),
            y0,
            t_eval=t_eval,
            method="RK45",
            rtol=rtol,
            atol=atol,
        )
        if not sol.success:
            raise RuntimeError(f"Learned ODE simulation failed: {sol.message}")
        return sol.y.T

    def count_active_terms(self) -> int:
        if self.coef_matrix_ is None:
            return 0
        return int(np.sum(np.abs(self.coef_matrix_) > self.threshold))
