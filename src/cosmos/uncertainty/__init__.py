"""Uncertainty estimation and confidence-aware discovery for PROJECT COSMOS."""

from .bootstrap import bootstrap_linear_coefficient, trajectory_bootstrap_ode
from .calibration import calibration_curve_empirical
from .conformal import conformal_radius, prediction_interval
from .equation_ensemble import evaluate_equation_ensemble
from .ode_uncertainty import evaluate_ode_ensemble_uncertainty, propagate_ode_parameter_uncertainty
from .parameter_uncertainty import summarize_parameter_estimates
from .predictive_uncertainty import compute_predictive_uncertainty
from .structural_uncertainty import compute_structural_ambiguity, term_selection_frequency

__all__ = [
    "bootstrap_linear_coefficient",
    "trajectory_bootstrap_ode",
    "evaluate_equation_ensemble",
    "summarize_parameter_estimates",
    "compute_structural_ambiguity",
    "term_selection_frequency",
    "compute_predictive_uncertainty",
    "conformal_radius",
    "prediction_interval",
    "propagate_ode_parameter_uncertainty",
    "evaluate_ode_ensemble_uncertainty",
    "calibration_curve_empirical",
]
