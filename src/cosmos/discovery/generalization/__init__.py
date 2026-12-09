"""Generalization-aware discovery and active domain expansion."""

from .candidate_disagreement import compute_candidate_disagreement
from .active_domain_expansion import propose_next_sample_point

__all__ = ["compute_candidate_disagreement", "propose_next_sample_point"]
