"""Physics-informed validation framework for PROJECT COSMOS."""

from .dimensions import (
    ACCELERATION,
    CAPACITANCE,
    DIMENSIONLESS,
    ENERGY,
    FORCE,
    LENGTH,
    MASS,
    MOMENTUM,
    RESISTANCE,
    TIME,
    VELOCITY,
    VOLTAGE,
    Dimension,
    check_equation_dimensions,
    infer_expression_dimension,
)
from .constraints import validate_parameter_constraints
from .conservation import (
    angular_momentum_2d,
    check_conservation,
    check_energy_dissipation,
    conservation_error,
    oscillator_energy,
    pendulum_energy,
)
from .equilibrium import find_equilibria
from .stability import jacobian_stability_analysis, scalar_equilibrium_analysis
from .domain import analyze_expression_domain, check_numerical_stability

__all__ = [
    "Dimension",
    "DIMENSIONLESS",
    "MASS",
    "LENGTH",
    "TIME",
    "VELOCITY",
    "ACCELERATION",
    "FORCE",
    "ENERGY",
    "MOMENTUM",
    "VOLTAGE",
    "RESISTANCE",
    "CAPACITANCE",
    "infer_expression_dimension",
    "check_equation_dimensions",
    "validate_parameter_constraints",
    "oscillator_energy",
    "pendulum_energy",
    "angular_momentum_2d",
    "conservation_error",
    "check_conservation",
    "check_energy_dissipation",
    "find_equilibria",
    "scalar_equilibrium_analysis",
    "jacobian_stability_analysis",
    "analyze_expression_domain",
    "check_numerical_stability",
]
