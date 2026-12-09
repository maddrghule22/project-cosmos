"""Candidate evaluation and validation-based selection for symbolic regression."""

from typing import Optional
import numpy as np
import pandas as pd


def evaluate_candidates(
    model,
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_validation: np.ndarray,
    y_validation: np.ndarray,
    X_test: np.ndarray,
    y_test: np.ndarray,
) -> pd.DataFrame:
    """Evaluate every Pareto candidate across train, validation, and test splits."""
    equations = model.equations_.copy()
    records = []
    for index, row in equations.iterrows():
        idx = int(index)
        try:
            tr_pred = np.asarray(model.predict(X_train, index=idx), dtype=float)
            val_pred = np.asarray(model.predict(X_validation, index=idx), dtype=float)
            te_pred = np.asarray(model.predict(X_test, index=idx), dtype=float)
            if not (np.isfinite(tr_pred).all() and np.isfinite(val_pred).all() and np.isfinite(te_pred).all()):
                continue
            train_rmse = float(np.sqrt(np.mean((y_train - tr_pred) ** 2)))
            val_rmse = float(np.sqrt(np.mean((y_validation - val_pred) ** 2)))
            test_rmse = float(np.sqrt(np.mean((y_test - te_pred) ** 2)))
        except Exception:
            continue

        records.append({
            "equation_index": idx,
            "equation": str(row["equation"]),
            "complexity": int(row["complexity"]),
            "search_loss": float(row["loss"]),
            "train_rmse": train_rmse,
            "validation_rmse": val_rmse,
            "test_rmse": test_rmse,
        })
    return pd.DataFrame(records)


def select_validation_candidate(
    candidates_df: pd.DataFrame,
    tolerance: float = 1.05,
) -> Optional[pd.Series]:
    """Select the simplest candidate within tolerance * best_validation_rmse."""
    valid = candidates_df.dropna(subset=["validation_rmse", "complexity"]).copy()
    if valid.empty:
        return None
    best_val = float(valid["validation_rmse"].min())
    within_tol = valid[valid["validation_rmse"] <= tolerance * max(best_val, 1e-12)]
    within_tol = within_tol.sort_values(["complexity", "validation_rmse"])
    return within_tol.iloc[0]
