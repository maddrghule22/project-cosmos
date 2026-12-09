"""Standalone Phase 12 experiment: clean equation discovery on A02."""

import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from cosmos.discovery.algebraic.pysr_engine import COSMOSPySREngine
from cosmos.discovery.algebraic.candidate_evaluator import evaluate_candidates, select_validation_candidate
from cosmos.equations.normalization import normalize_equation
from cosmos.evaluation.structure import evaluate_structural_recovery


def main():
    df = pd.read_csv("data/synthetic/algebraic/A02/observations.csv")
    X = df[["x"]].to_numpy()
    y = df["y"].to_numpy()

    X_train, X_temp, y_train, y_temp = train_test_split(X, y, test_size=0.4, random_state=42)
    X_val, X_test, y_val, y_test = train_test_split(X_temp, y_temp, test_size=0.5, random_state=42)

    engine = COSMOSPySREngine(niterations=25, populations=6, population_size=30, procs=0, random_state=42)
    engine.fit(X_train, y_train, variable_names=["x"])

    cand_df = evaluate_candidates(engine.model, X_train, y_train, X_val, y_val, X_test, y_test)
    chosen = select_validation_candidate(cand_df, tolerance=1.05)
    norm_expr = str(normalize_equation(chosen["equation"]))
    struct = evaluate_structural_recovery(norm_expr, "2*x**2 + 3*x + 1", domain={"x": (-5.0, 5.0)})

    Path("results/phase_12/equations").mkdir(parents=True, exist_ok=True)
    cand_df.to_csv("results/phase_12/equations/A02_equations.csv", index=False)
    summary = {
        "dataset_id": "A02",
        "ground_truth": "2*x**2 + 3*x + 1",
        "selected_equation": str(chosen["equation"]),
        "normalized_equation": norm_expr,
        "test_rmse": float(chosen["test_rmse"]),
        **struct,
    }
    Path("results/phase_12/A02_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
