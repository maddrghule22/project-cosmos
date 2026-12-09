"""Symbolic variable selector using PySR + SymPy partial derivative dependencies."""

from pathlib import Path
from typing import List, Optional
import numpy as np

from cosmos.discovery.algebraic.robust_search import run_pysr_with_loss
from cosmos.equations.analyzer import identify_dependencies
from .base import SelectionResult


def select_with_pysr(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    X_test: np.ndarray,
    y_test: np.ndarray,
    feature_names: List[str],
    unary_operators: Optional[List[str]] = None,
    niterations: int = 12,
    seed: int = 42,
    output_dir: str | Path = "results/phase_16/algebraic/checkpoints",
) -> SelectionResult:
    """Discover symbolic equation with PySR and extract active variables via SymPy."""
    res = run_pysr_with_loss(
        X_train, y_train, X_val, y_val, X_test, y_test,
        variable_names=feature_names,
        binary_operators=["+", "-", "*"],
        unary_operators=unary_operators or ["square", "sin", "exp"],
        niterations=niterations,
        populations=4,
        population_size=25,
        seed=seed,
        output_dir=output_dir,
    )
    norm_eq = res.get("normalized_equation") or "0"
    try:
        deps = identify_dependencies(norm_eq.replace("square", ""), feature_names)
        # Note: use raw equation string with square(x) -> (x)**2 handled safely
        import sympy as sp
        expr = sp.sympify(norm_eq, locals={"square": lambda z: z**2})
        deps = identify_dependencies(expr, feature_names)
        selected = deps["relevant_variables"]
    except Exception:
        selected = []

    return SelectionResult(
        method="pysr_symbolic",
        selected_variables=selected,
        scores={v: (1.0 if v in selected else 0.0) for v in feature_names},
        metadata={
            "normalized_equation": norm_eq,
            "test_rmse": res.get("test_rmse"),
            "complexity": res.get("complexity"),
        },
    )
