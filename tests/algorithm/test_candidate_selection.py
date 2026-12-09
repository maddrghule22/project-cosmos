"""Tests for 3-layer candidate selection."""

from cosmos.algorithm.candidate_selection import select_best_candidate


def test_hard_gates_and_evidence_ranking():
    records = [
        {
            "equation_id": "bad_phys",
            "validation_rmse": 0.001,
            "complexity": 3,
            "hard_gates_passed": False,
            "physical_status": "Fail",
            "stability_score": 1.0,
        },
        {
            "equation_id": "good_stable",
            "validation_rmse": 0.05,
            "complexity": 4,
            "hard_gates_passed": True,
            "physical_status": "Pass",
            "stability_score": 1.0,
        },
        {
            "equation_id": "overfit",
            "validation_rmse": 0.04,
            "complexity": 12,
            "hard_gates_passed": True,
            "physical_status": "Warning",
            "stability_score": 0.2,
        },
    ]
    chosen = select_best_candidate(records)
    assert chosen["equation_id"] == "good_stable"
