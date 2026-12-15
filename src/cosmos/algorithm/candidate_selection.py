"""Three-layer candidate selection: Hard gates -> Pareto frontier -> Evidence ranking."""

from typing import Dict, List, Optional
import numpy as np

from .pareto import compute_pareto_frontier, select_pareto_knee


def select_best_candidate(
    records: List[Dict],
    use_physics_gates: bool = True,
    use_complexity_selection: bool = True,
    use_uncertainty_ranking: bool = True,
    data_scale: float = 1.0,
) -> Optional[Dict]:
    """Select the winning candidate using COSMOS's 3-layer selection strategy."""
    if not records:
        return None

    # Layer 1: Hard validation gates
    pool = records
    if use_physics_gates:
        passed = [r for r in records if r.get("hard_gates_passed", True)]
        if passed:
            pool = passed

    # Layer 2: Pareto selection
    if use_complexity_selection:
        frontier = compute_pareto_frontier(pool)
    else:
        frontier = sorted(pool, key=lambda r: r["validation_rmse"])

    if not frontier:
        return None

    # Layer 3: Evidence-based ranking over accuracy-acceptable Pareto candidates
    if not use_complexity_selection:
        return frontier[0]

    best_err = min(float(r["validation_rmse"]) for r in frontier)
    scale = max(float(data_scale), 1e-30)
    err_cap = max(best_err * 3.0, best_err + 1e-6 * scale)
    acceptable = [r for r in frontier if float(r["validation_rmse"]) <= err_cap]
    if acceptable:
        frontier = acceptable

    if use_uncertainty_ranking:
        errs = np.array([float(r["validation_rmse"]) for r in frontier], dtype=float)
        comps = np.array([float(r["complexity"]) for r in frontier], dtype=float)
        log_errs = np.log10(np.maximum(errs, 1e-10))
        e_norm = (log_errs - log_errs.min()) / (log_errs.max() - log_errs.min() + 1e-12)
        c_norm = (comps - comps.min()) / (comps.max() - comps.min() + 1e-12)

        def evidence_key(idx: int) -> float:
            r = frontier[idx]
            stab = float(r.get("stability_score", 0.5))
            phys_bonus = 0.0 if r.get("physical_status") == "Pass" else 0.15
            # Lower is better: distance to utopia + physics penalty - stability bonus
            return float(np.sqrt(e_norm[idx] ** 2 + c_norm[idx] ** 2) + phys_bonus - 0.25 * stab)

        best_idx = min(range(len(frontier)), key=evidence_key)
        return frontier[best_idx]

    return select_pareto_knee(frontier)
