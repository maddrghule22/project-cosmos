"""Tests for pipeline input validation and report formatting."""

import pandas as pd
import pytest

from cosmos.algorithm import COSMOSConfig, cosmos_discover, format_report_markdown
from cosmos.algorithm.cosmos_discovery import CandidateEvaluation, DiscoveryResult, EquationCandidate


def test_pipeline_validation_errors():
    with pytest.raises(ValueError, match="Unsupported discovery track"):
        cosmos_discover({"df": pd.DataFrame({"x": [1.0], "y": [2.0]})}, track="unknown")

    with pytest.raises(ValueError, match="target column 'y'"):
        cosmos_discover({"df": pd.DataFrame({"x": [1.0]})}, track="algebraic")

    with pytest.raises(ValueError, match="trajectory_id"):
        cosmos_discover({"df": pd.DataFrame({"time": [0.0], "x": [1.0]})}, track="ode")


def test_report_markdown_formatting():
    res = DiscoveryResult(
        track="algebraic",
        candidates=[EquationCandidate("alg_000", "2*x + 1", ["x"], {}, "algebraic", 3)],
        evaluations=[CandidateEvaluation("alg_000", 0.01, 0.02, 0.03, 1.0, "Pass", 1.0)],
        selected_candidate_id="alg_000",
        warnings=[],
        experiment_metadata={},
    )
    md = format_report_markdown(res)
    assert "alg_000" in md and "2*x + 1" in md and "Pass" in md
    assert COSMOSConfig().seeds == [0, 1, 2, 3, 4]
