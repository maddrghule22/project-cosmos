"""Visualization utilities for OOD generalization."""

from .ood_predictions import plot_in_domain_vs_ood, plot_generalization_gap
from .extrapolation_plots import plot_extrapolation_error
from .trajectory_generalization import plot_long_horizon_trajectories, plot_energy_conservation

__all__ = [
    "plot_in_domain_vs_ood",
    "plot_generalization_gap",
    "plot_extrapolation_error",
    "plot_long_horizon_trajectories",
    "plot_energy_conservation",
]
