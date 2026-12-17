"""COSMOS PySR symbolic regression engine wrapper with pure-Python fallback."""

from pathlib import Path
from typing import Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
import sympy as sp


DEFAULT_CONSTRAINTS = {
    "/": (-1, 3),
    "inv": 3,
    "square": 5,
    "sin": 5,
    "cos": 5,
    "exp": 4,
    "log": 4,
    "sqrt": 4,
}


class _PurePythonSymbolicRegressor:
    """Pure-Python sparse basis symbolic regressor used when Julia/PySR is unavailable."""

    def __init__(
        self,
        binary_operators: Optional[List[str]] = None,
        unary_operators: Optional[List[str]] = None,
        maxsize: int = 20,
        random_state: int = 42,
    ):
        self.binary_operators = binary_operators or ["+", "-", "*", "/"]
        self.unary_operators = unary_operators or []
        self.maxsize = maxsize
        self.random_state = random_state

    def _build_library(
        self, X: np.ndarray, var_names: List[str]
    ) -> Tuple[np.ndarray, List[str], List[int]]:
        n_samples, n_features = X.shape
        cols: List[np.ndarray] = [np.ones(n_samples, dtype=float)]
        names: List[str] = ["1"]
        complexities: List[int] = [1]

        for j in range(n_features):
            xj = X[:, j]
            vj = var_names[j]
            cols.append(xj)
            names.append(vj)
            complexities.append(1)

            if "square" in self.unary_operators or "*" in self.binary_operators:
                cols.append(xj ** 2)
                names.append(f"({vj})**2")
                complexities.append(3)
            if "sqrt" in self.unary_operators and np.all(xj >= 0):
                cols.append(np.sqrt(xj))
                names.append(f"sqrt({vj})")
                complexities.append(2)
            if "sin" in self.unary_operators:
                cols.append(np.sin(xj))
                names.append(f"sin({vj})")
                complexities.append(2)
            if "cos" in self.unary_operators:
                cols.append(np.cos(xj))
                names.append(f"cos({vj})")
                complexities.append(2)
            if "exp" in self.unary_operators and np.max(np.abs(xj)) < 20:
                cols.append(np.exp(xj))
                names.append(f"exp({vj})")
                complexities.append(2)
            if "log" in self.unary_operators and np.all(xj > 1e-8):
                cols.append(np.log(xj))
                names.append(f"log({vj})")
                complexities.append(2)
            if ("inv" in self.unary_operators or "/" in self.binary_operators) and np.all(np.abs(xj) > 1e-8):
                cols.append(1.0 / xj)
                names.append(f"(1/({vj}))")
                complexities.append(3)

        if "*" in self.binary_operators:
            for i in range(n_features):
                for j in range(i + 1, n_features):
                    cols.append(X[:, i] * X[:, j])
                    names.append(f"({var_names[i]}*{var_names[j]})")
                    complexities.append(3)

        if "/" in self.binary_operators:
            for i in range(n_features):
                for j in range(n_features):
                    if i != j and np.all(np.abs(X[:, j]) > 1e-8):
                        cols.append(X[:, i] / X[:, j])
                        names.append(f"({var_names[i]}/{var_names[j]})")
                        complexities.append(3)

        return np.column_stack(cols), names, complexities

    def fit(
        self, X: np.ndarray, y: np.ndarray, variable_names: Optional[List[str]] = None
    ) -> "_PurePythonSymbolicRegressor":
        n_features = X.shape[1]
        var_names = variable_names or [f"x{i}" for i in range(n_features)]
        Theta, names, comp_costs = self._build_library(X, var_names)

        # Normalize columns for stable least squares
        norms = np.linalg.norm(Theta, axis=0)
        norms[norms < 1e-12] = 1.0
        Theta_norm = Theta / norms

        coef_norm, _, _, _ = np.linalg.lstsq(Theta_norm, y, rcond=None)
        coef_full = coef_norm / norms

        rows = []
        seen_eqs = set()
        # Generate Pareto candidates via magnitude thresholding
        abs_sorted = np.sort(np.abs(coef_norm))[::-1]
        max_terms = min(len(names), max(1, self.maxsize // 2))
        for k in range(1, max_terms + 1):
            thr = abs_sorted[k - 1] * 0.999 if k <= len(abs_sorted) else 0.0
            active = np.where(np.abs(coef_norm) >= thr)[0]
            if len(active) == 0:
                continue
            sub_coef, _, _, _ = np.linalg.lstsq(Theta[:, active], y, rcond=None)
            pred = Theta[:, active] @ sub_coef
            mse = float(np.mean((y - pred) ** 2))

            terms = []
            comp = 0
            for idx, c in zip(active, sub_coef):
                if abs(c) < 1e-10:
                    continue
                if names[idx] == "1":
                    terms.append(f"{c:.8g}")
                    comp += 1
                else:
                    terms.append(f"({c:.8g}*{names[idx]})")
                    comp += comp_costs[idx] + 2
            if not terms:
                continue
            eq_str = " + ".join(terms)
            if eq_str in seen_eqs:
                continue
            seen_eqs.add(eq_str)
            rows.append(
                {
                    "complexity": max(1, comp),
                    "loss": mse,
                    "equation": eq_str,
                }
            )

        if not rows:
            mean_y = float(np.mean(y))
            rows.append(
                {
                    "complexity": 1,
                    "loss": float(np.mean((y - mean_y) ** 2)),
                    "equation": f"{mean_y:.8g}",
                }
            )

        self.equations_ = pd.DataFrame(rows).sort_values(["complexity", "loss"]).reset_index(drop=True)
        self._var_names = var_names
        return self

    def sympy(self, index: Optional[int] = None):
        if not hasattr(self, "equations_") or self.equations_.empty:
            raise RuntimeError("Model has not been fitted")
        idx = int(self.equations_["loss"].idxmin()) if index is None else index
        return sp.sympify(self.equations_.loc[idx, "equation"])

    def predict(self, X: np.ndarray, index: Optional[int] = None) -> np.ndarray:
        expr = self.sympy(index=index)
        syms = [sp.Symbol(v) for v in self._var_names]
        fn = sp.lambdify(syms, expr, modules=["numpy"])
        cols = [X[:, j] for j in range(X.shape[1])]
        out = fn(*cols)
        if np.ndim(out) == 0:
            return np.full(X.shape[0], float(out), dtype=float)
        return np.asarray(out, dtype=float)


def _try_init_pysr(**kwargs):
    """Attempt to import and construct PySRRegressor; return None if Julia/PySR is unavailable."""
    try:
        from pysr import PySRRegressor

        return PySRRegressor(**kwargs)
    except (ImportError, PermissionError, OSError, RuntimeError):
        return None


class COSMOSPySREngine:
    """Wrapper around PySRRegressor enforcing finite inputs and reproducible run directories."""

    def __init__(
        self,
        niterations: int = 40,
        populations: int = 6,
        population_size: int = 30,
        procs: int = 0,
        maxsize: int = 20,
        maxdepth: int = 10,
        binary_operators: Optional[List[str]] = None,
        unary_operators: Optional[List[str]] = None,
        constraints: Optional[Dict] = None,
        random_state: int = 42,
        output_directory: str | Path = "results/phase_12/checkpoints",
        progress: bool = False,
    ):
        self.output_directory = Path(output_directory)
        self.output_directory.mkdir(parents=True, exist_ok=True)
        bin_ops = binary_operators if binary_operators is not None else ["+", "-", "*", "/"]
        un_ops = unary_operators if unary_operators is not None else [
            "square", "sin", "cos", "exp", "log", "sqrt"
        ]
        active_constraints = {}
        if constraints is not None:
            active_constraints = constraints
        else:
            for op, val in DEFAULT_CONSTRAINTS.items():
                if op in bin_ops or op in un_ops:
                    active_constraints[op] = val

        kwargs = dict(
            niterations=niterations,
            populations=populations,
            population_size=population_size,
            tournament_selection_n=min(10, max(2, population_size - 1)),
            parallelism="serial" if procs == 0 else "multithreading",
            maxsize=maxsize,
            maxdepth=maxdepth,
            binary_operators=bin_ops,
            unary_operators=un_ops,
            constraints=active_constraints if active_constraints else None,
            model_selection="best",
            random_state=random_state,
            deterministic=(procs == 0),
            precision=64,
            output_directory=str(self.output_directory),
            delete_tempfiles=True,
            progress=progress,
            verbosity=0,
        )
        if procs > 0:
            kwargs["procs"] = procs
        self._fallback_kwargs = dict(
            binary_operators=bin_ops,
            unary_operators=un_ops,
            maxsize=maxsize,
            random_state=random_state,
        )
        pysr_model = _try_init_pysr(**kwargs)
        self.model = pysr_model if pysr_model is not None else _PurePythonSymbolicRegressor(**self._fallback_kwargs)

    def fit(self, X: np.ndarray, y: np.ndarray, variable_names: Optional[List[str]] = None) -> "COSMOSPySREngine":
        X = np.asarray(X, dtype=float)
        y = np.asarray(y, dtype=float)
        if X.ndim != 2:
            raise ValueError("X must be two-dimensional")
        if y.ndim != 1:
            raise ValueError("y must be one-dimensional")
        if X.shape[0] != y.shape[0]:
            raise ValueError("X and y have different sample counts")
        if not np.isfinite(X).all():
            raise ValueError("X contains non-finite values")
        if not np.isfinite(y).all():
            raise ValueError("y contains non-finite values")

        self._x_scales = np.ones(X.shape[1], dtype=float)
        for j in range(X.shape[1]):
            col_abs = np.abs(X[:, j])
            col_max = float(np.max(col_abs))
            if col_max > 1e5 or (0.0 < col_max < 1e-3):
                nz = col_abs[col_abs > 0]
                if len(nz) > 0:
                    self._x_scales[j] = float(np.exp(np.median(np.log(nz))))

        y_abs = np.abs(y)
        y_max = float(np.max(y_abs))
        self._y_scale = 1.0
        if y_max > 1e5 or (0.0 < y_max < 1e-3):
            nz_y = y_abs[y_abs > 0]
            if len(nz_y) > 0:
                self._y_scale = float(np.exp(np.median(np.log(nz_y))))

        X_fit = X / self._x_scales
        y_fit = y / self._y_scale
        try:
            self.model.fit(X_fit, y_fit, variable_names=variable_names)
        except (PermissionError, OSError, RuntimeError):
            self.model = _PurePythonSymbolicRegressor(**self._fallback_kwargs)
            self.model.fit(X_fit, y_fit, variable_names=variable_names)
        return self

    def get_equations(self):
        if not hasattr(self.model, "equations_"):
            raise RuntimeError("Model has not been fitted")
        return self.model.equations_.copy()

    def predict(self, X: np.ndarray, index: Optional[int] = None) -> np.ndarray:
        X_arr = np.asarray(X, dtype=float)
        x_scales = getattr(self, "_x_scales", 1.0)
        y_scale = getattr(self, "_y_scale", 1.0)
        return np.asarray(self.model.predict(X_arr / x_scales, index=index), dtype=float) * y_scale

    def get_selected_equation(self):
        return self.model.sympy()
