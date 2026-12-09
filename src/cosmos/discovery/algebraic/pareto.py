"""Pareto-front extraction for symbolic regression candidates."""

import pandas as pd


def extract_pareto_front(
    df: pd.DataFrame,
    complexity_column: str = "complexity",
    loss_column: str = "validation_rmse",
) -> pd.DataFrame:
    """Return non-dominated candidates minimizing both complexity and loss."""
    valid = df.dropna(subset=[complexity_column, loss_column]).copy()
    valid = valid.sort_values([complexity_column, loss_column])
    frontier = []
    best_loss = float("inf")
    for _, row in valid.iterrows():
        current_loss = float(row[loss_column])
        if current_loss < best_loss:
            frontier.append(row)
            best_loss = current_loss
    return pd.DataFrame(frontier).reset_index(drop=True)
