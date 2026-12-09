"""Variable-selection evaluation metrics (Precision, Recall, F1, FDR)."""

from typing import Dict, Iterable, Set


def compute_selection_metrics(
    selected_vars: Iterable[str],
    true_vars: Iterable[str],
    all_vars: Iterable[str] | None = None,
) -> Dict[str, float]:
    """Compute TP, FP, FN, Precision, Recall, F1, and False Discovery Rate (FDR)."""
    sel: Set[str] = set(selected_vars)
    true: Set[str] = set(true_vars)
    tp = len(sel & true)
    fp = len(sel - true)
    fn = len(true - sel)
    precision = tp / (tp + fp) if (tp + fp) > 0 else (1.0 if not true else 0.0)
    recall = tp / (tp + fn) if (tp + fn) > 0 else 1.0
    f1 = (2.0 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    fdr = fp / (tp + fp) if (tp + fp) > 0 else 0.0
    out = {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": round(float(precision), 4),
        "recall": round(float(recall), 4),
        "f1": round(float(f1), 4),
        "fdr": round(float(fdr), 4),
    }
    if all_vars is not None:
        out["tn"] = len(set(all_vars) - sel - true)
    return out
