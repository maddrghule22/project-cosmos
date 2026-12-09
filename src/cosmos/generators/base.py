"""Base structures and configuration validation for PROJECT COSMOS generators."""

from dataclasses import dataclass, field
from typing import Any, Dict, List


def validate_algebraic_config(cfg: Dict[str, Any]) -> None:
    """Validate an algebraic dataset generation configuration dictionary."""
    if "dataset" not in cfg or cfg["dataset"].get("type") != "algebraic":
        raise ValueError("Config must contain dataset.type == 'algebraic'")
    if "id" not in cfg["dataset"]:
        raise ValueError("Config must contain dataset.id")
    sampling = cfg.get("sampling", {})
    if sampling.get("sample_count", 0) <= 0:
        raise ValueError("sampling.sample_count must be > 0")
    noise = cfg.get("noise", {})
    if not (0.0 <= noise.get("level", 0.0) <= 1.0):
        raise ValueError("noise.level must be in [0.0, 1.0]")
    missing = cfg.get("missing", {})
    if not (0.0 <= missing.get("fraction", 0.0) < 1.0):
        raise ValueError("missing.fraction must be in [0.0, 1.0)")


def validate_ode_config(cfg: Dict[str, Any]) -> None:
    """Validate an ODE dataset generation configuration dictionary."""
    if "dataset" not in cfg or cfg["dataset"].get("type") != "ode":
        raise ValueError("Config must contain dataset.type == 'ode'")
    if "id" not in cfg["dataset"]:
        raise ValueError("Config must contain dataset.id")
    integ = cfg.get("integration", {})
    if integ.get("end_time", 0.0) <= integ.get("start_time", 0.0):
        raise ValueError("integration.end_time must be > integration.start_time")
    if integ.get("sample_count", 0) < 2:
        raise ValueError("integration.sample_count must be >= 2")
    noise = cfg.get("noise", {})
    if not (0.0 <= noise.get("level", 0.0) <= 1.0):
        raise ValueError("noise.level must be in [0.0, 1.0]")
    missing = cfg.get("missing", {})
    if not (0.0 <= missing.get("fraction", 0.0) < 1.0):
        raise ValueError("missing.fraction must be in [0.0, 1.0)")


@dataclass
class GenerationSummary:
    dataset_id: str
    track: str
    sample_count: int
    seed: int
    extra: Dict[str, Any] = field(default_factory=dict)
