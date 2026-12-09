import sympy as sp

from cosmos.equations.complexity import analyze_complexity
from cosmos.equations.equivalence import check_equivalence_with_domain
from cosmos.optimization import (
    pareto_frontier,
    select_pareto_knee,
    select_simplest_acceptable,
    select_mdl_candidate,
)
from cosmos.evaluation.overfitting_analysis import detect_overfitting


def test_complexity_analyzer_and_domain_equivalence():
    c1 = analyze_complexity("2*x + 3")
    c2 = analyze_complexity("sin(sin(x))")
    assert c1["operator_count"] < c2["operator_count"] or c1["function_count"] < c2["function_count"]
    assert c2["tree_depth"] >= 3

    # (x+1)^2 == x^2+2x+1 on R
    eq1 = check_equivalence_with_domain("(x + 1)**2", "x**2 + 2*x + 1")
    assert eq1["strictly_equivalent"] is True

    # (x^2 - 1)/(x - 1) vs x + 1: symbolically equal, but domain differs at x=1
    eq2 = check_equivalence_with_domain("(x**2 - 1)/(x - 1)", "x + 1")
    assert eq2["symbolically_equivalent"] is True
    assert eq2["same_real_domain"] is False
    assert eq2["strictly_equivalent"] is False


def test_pareto_mdl_and_tolerance_selection():
    candidates = [
        {"equation": "E1", "validation_error": 0.010, "complexity": 5},
        {"equation": "E2", "validation_error": 0.008, "complexity": 8},
        {"equation": "E3", "validation_error": 0.006, "complexity": 15},
        {"equation": "E4", "validation_error": 0.020, "complexity": 20},  # dominated
        {"equation": "E5", "validation_error": 0.009, "complexity": 12},  # dominated by E2
    ]
    pf = pareto_frontier(candidates)
    assert [c["equation"] for c in pf] == ["E1", "E2", "E3"]

    chosen_tol = select_simplest_acceptable(candidates, tolerance=0.05)
    assert chosen_tol["equation"] == "E3"

    chosen_mdl = select_mdl_candidate(candidates, n_samples=200, bits_per_symbol=4.0)
    assert chosen_mdl["equation"] in {"E1", "E2", "E3"}

    knee = select_pareto_knee(candidates)
    assert knee["equation"] == "E2"

    ov = detect_overfitting(0.01, 12.5)
    assert ov["overfitting_detected"] is True
