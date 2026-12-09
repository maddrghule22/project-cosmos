"""Top-level COSMOS discovery dataclasses and entry point."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from cosmos.validation.dimensions import Dimension


@dataclass
class COSMOSConfig:
    """Configuration for the unified 9-stage COSMOS discovery pipeline."""

    seeds: List[int] = field(default_factory=lambda: [0, 1, 2, 3, 4])
    niterations: int = 20
    populations: int = 4
    population_size: int = 24
    procs: int = 0
    maxsize: int = 16
    maxdepth: int = 6
    binary_operators: List[str] = field(default_factory=lambda: ["+", "-", "*", "/"])
    unary_operators: List[str] = field(default_factory=lambda: ["square", "sin", "cos", "exp"])
    ode_degree: int = 2
    ode_threshold: float = 0.1
    use_variable_screening: bool = True
    use_complexity_selection: bool = True
    use_uncertainty_estimation: bool = True
    use_physics_validation: bool = True
    use_ood_evaluation: bool = True
    variable_screening_threshold: float = 0.05
    checkpoint_dir: str = "results/phase_21/checkpoints"
    lhs_symbol: Optional[str] = None
    symbol_dims: Optional[Dict[str, Dimension]] = None
    parameters: Optional[Dict[str, float]] = None
    parameter_constraints: Optional[Dict[str, Dict[str, float | bool]]] = None
    domain_variable: Optional[str] = None
    domain_range: Optional[Tuple[float, float]] = None
    ground_truth: Optional[str] = None


@dataclass
class EquationCandidate:
    """Standardized representation for algebraic and ODE candidate equations."""

    equation_id: str
    expression: str
    variables: List[str]
    constants: Dict[str, float]
    track: str
    complexity: int
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CandidateEvaluation:
    """Evaluation vector M(E) for a candidate equation."""

    equation_id: str
    validation_rmse: float
    test_rmse: Optional[float]
    ood_rmse: Optional[float]
    structural_score: Optional[float]
    physical_status: str
    stability_score: Optional[float]
    uncertainty: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DiscoveryResult:
    """Final evidence-based output of `cosmos_discover`."""

    track: str
    candidates: List[EquationCandidate]
    evaluations: List[CandidateEvaluation]
    selected_candidate_id: Optional[str]
    warnings: List[str]
    experiment_metadata: Dict[str, Any]


def cosmos_discover(
    dataset: Dict[str, Any],
    track: str,
    config: Optional[COSMOSConfig] = None,
) -> DiscoveryResult:
    """Execute the 9-stage COSMOS scientific equation discovery pipeline."""
    from .pipeline import run_cosmos_pipeline

    cfg = config if config is not None else COSMOSConfig()
    return run_cosmos_pipeline(dataset=dataset, track=track, config=cfg)
