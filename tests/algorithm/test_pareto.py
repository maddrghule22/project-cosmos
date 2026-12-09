"""Tests for algorithm Pareto-frontier extraction and knee selection."""

from cosmos.algorithm.pareto import compute_pareto_frontier, select_pareto_knee


def test_pareto_frontier_and_knee():
    items = [
        {"equation_id": "a", "validation_rmse": 1.0, "complexity": 2},
        {"equation_id": "b", "validation_rmse": 0.1, "complexity": 5},
        {"equation_id": "c", "validation_rmse": 0.09, "complexity": 14},
        {"equation_id": "d_dom", "validation_rmse": 0.5, "complexity": 6},
    ]
    pf = compute_pareto_frontier(items)
    ids = [x["equation_id"] for x in pf]
    assert ids == ["a", "b", "c"]
    knee = select_pareto_knee(pf)
    assert knee["equation_id"] == "b"
