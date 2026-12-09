"""Tests for multi-seed reliability estimation."""

from cosmos.algorithm.reliability import compute_multi_seed_stability


def test_multi_seed_stability():
    exprs = ["2*x**2 + 3*x + 1", "2*x**2 + 3*x + 1", "2*x**2 + 3*x + 1", "x**2"]
    stab = compute_multi_seed_stability(exprs, total_seeds=5)
    assert stab["2*x**2 + 3*x + 1"]["seed_count"] == 3
    assert stab["2*x**2 + 3*x + 1"]["stability_score"] == 0.6
    assert stab["x**2"]["stability_score"] == 0.2
