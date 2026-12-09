"""Noise-robust algebraic symbolic regression strategies."""

from pathlib import Path
from typing import Dict, List, Optional
import numpy as np
from pysr import PySRRegressor

from cosmos.discovery.algebraic.candidate_evaluator import evaluate_candidates, select_validation_candidate
from cosmos.equations.normalization import normalize_equation
from cosmos.evaluation.stability import compute_expression_stability
from cosmos.preprocessing.smoothing import smooth_signal


def run_pysr_with_loss(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    X_test: np.ndarray,
    y_test: np.ndarray,
    variable_names: List[str],
    elementwise_loss: str = "L2DistLoss()",
    binary_operators: Optional[List[str]] = None,
    unary_operators: Optional[List[str]] = None,
    niterations: int = 15,
    populations: int = 4,
    population_size: int = 25,
    seed: int = 42,
    smooth_1d_window: Optional[int] = None,
    output_dir: str | Path = "results/phase_14/algebraic/checkpoints",
) -> Dict:
    """Run PySR with optional 1D Savitzky-Golay smoothing and configurable robust loss."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    X_fit = np.asarray(X_train, dtype=float)
    y_fit = np.asarray(y_train, dtype=float)
    if smooth_1d_window is not None and X_fit.shape[1] == 1:
        order = np.argsort(X_fit[:, 0])
        X_fit = X_fit[order]
        y_fit = smooth_signal(y_fit[order], window_length=smooth_1d_window, polyorder=3)

    model = PySRRegressor(
        niterations=niterations,
        populations=populations,
        population_size=population_size,
        tournament_selection_n=min(10, population_size - 1),
        parallelism="serial",
        deterministic=True,
        random_state=seed,
        binary_operators=binary_operators or ["+", "-", "*"],
        unary_operators=unary_operators or ["square"],
        elementwise_loss=elementwise_loss,
        output_directory=str(out),
        delete_tempfiles=True,
        progress=False,
        verbosity=0,
    )
    model.fit(X_fit, y_fit, variable_names=variable_names)
    cand_df = evaluate_candidates(model, X_train, y_train, X_val, y_val, X_test, y_test)
    chosen = select_validation_candidate(cand_df, tolerance=1.05)
    if chosen is None:
        return {"selected_equation": None, "normalized_equation": None, "test_rmse": np.nan, "complexity": -1}
    try:
        norm_str = str(normalize_equation(chosen["equation"]))
    except Exception:
        norm_str = str(chosen["equation"])
    return {
        "selected_equation": str(chosen["equation"]),
        "normalized_equation": norm_str,
        "val_rmse": float(chosen["validation_rmse"]),
        "test_rmse": float(chosen["test_rmse"]),
        "complexity": int(chosen["complexity"]),
    }


def run_ensemble_pysr(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    X_test: np.ndarray,
    y_test: np.ndarray,
    variable_names: List[str],
    seeds: List[int] = [0, 1, 2, 3, 4],
    **kwargs,
) -> Dict:
    """Run multi-seed PySR discovery and measure structural stability."""
    runs = []
    exprs = []
    for s in seeds:
        res = run_pysr_with_loss(
            X_train, y_train, X_val, y_val, X_test, y_test,
            variable_names=variable_names, seed=s, **kwargs
        )
        runs.append({"seed": s, **res})
        exprs.append(res["normalized_equation"] or "None")
    stab = compute_expression_stability(exprs)
    return {"runs": runs, "stability": stab}
