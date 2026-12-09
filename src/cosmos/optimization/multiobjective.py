"""Weighted multi-objective equation selection."""

from typing import Dict, List


def score_multiobjective(
    candidates: List[Dict],
    alpha: float = 1.0,
    beta: float = 0.05,
    gamma: float = 0.0,
    delta: float = 0.0,
) -> List[Dict]:
    """Compute J(E) = alpha*L_pred + beta*C(E) + gamma*L_gen + delta*L_const."""
    ranked = []
    for c in candidates:
        j = (
            alpha * float(c["validation_error"])
            + beta * float(c["complexity"])
            + gamma * float(c.get("generalization_error", 0.0))
            + delta * float(c.get("constraint_penalty", 0.0))
        )
        ranked.append({**c, "J_score": float(j)})
    return sorted(ranked, key=lambda item: item["J_score"])
