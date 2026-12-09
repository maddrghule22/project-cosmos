"""COSMOS PySR symbolic regression engine wrapper."""

from pathlib import Path
from typing import Dict, List, Optional
import numpy as np
from pysr import PySRRegressor


DEFAULT_CONSTRAINTS = {
    "/": (-1, 3),
    "square": 5,
    "sin": 5,
    "cos": 5,
    "exp": 4,
    "log": 4,
    "sqrt": 4,
}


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
            output_directory=str(self.output_directory),
            delete_tempfiles=True,
            progress=progress,
            verbosity=0,
        )
        if procs > 0:
            kwargs["procs"] = procs
        self.model = PySRRegressor(**kwargs)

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

        self.model.fit(X, y, variable_names=variable_names)
        return self

    def get_equations(self):
        if not hasattr(self.model, "equations_"):
            raise RuntimeError("Model has not been fitted")
        return self.model.equations_.copy()

    def predict(self, X: np.ndarray, index: Optional[int] = None) -> np.ndarray:
        return np.asarray(self.model.predict(np.asarray(X, dtype=float), index=index), dtype=float)

    def get_selected_equation(self):
        return self.model.sympy()
