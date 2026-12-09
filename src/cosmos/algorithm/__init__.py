"""Unified COSMOS scientific equation discovery algorithm."""

from .cosmos_discovery import (
    COSMOSConfig,
    CandidateEvaluation,
    DiscoveryResult,
    EquationCandidate,
    cosmos_discover,
)
from .pareto import compute_pareto_frontier, select_pareto_knee
from .reliability import compute_multi_seed_stability
from .candidate_selection import select_best_candidate
from .report import build_discovery_report, format_report_markdown

__all__ = [
    "COSMOSConfig",
    "EquationCandidate",
    "CandidateEvaluation",
    "DiscoveryResult",
    "cosmos_discover",
    "compute_pareto_frontier",
    "select_pareto_knee",
    "compute_multi_seed_stability",
    "select_best_candidate",
    "build_discovery_report",
    "format_report_markdown",
]
