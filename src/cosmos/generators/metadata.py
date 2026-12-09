"""Metadata and provenance builders for PROJECT COSMOS."""

from datetime import datetime, timezone
import sys
from typing import Any, Dict, List
import numpy as np
import scipy
import sympy


def collect_environment_versions() -> Dict[str, str]:
    """Collect Python and core scientific package versions."""
    return {
        "cosmos_generator": "0.1.0",
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "sympy": sympy.__version__,
    }


def build_algebraic_equation_json(spec: Any) -> Dict[str, Any]:
    return {
        "dataset_id": spec.dataset_id,
        "type": "algebraic",
        "name": spec.name,
        "equation": spec.equation_str,
        "sympy_expression": spec.sympy_str,
        "variables": list(spec.variables),
        "constants": spec.constants,
        "units": spec.units,
        "ground_truth_available": True,
    }


def build_ode_equation_json(spec: Any) -> Dict[str, Any]:
    return {
        "dataset_id": spec.dataset_id,
        "type": "ode",
        "name": spec.name,
        "original_equation": spec.equation_str,
        "first_order_system": [s.strip() for s in spec.first_order_form.split(";")],
        "state_variables": list(spec.state_variables),
        "units": spec.units,
        "parameters": spec.parameters,
        "ground_truth_available": True,
    }


def build_generation_metadata(
    dataset_id: str,
    track: str,
    seeds: Dict[str, int],
    noise_cfg: Dict[str, Any],
    missing_cfg: Dict[str, Any],
    extra: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "dataset_id": dataset_id,
        "track": track,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "versions": collect_environment_versions(),
        "seeds": seeds,
        "noise": noise_cfg,
        "missingness": missing_cfg,
    }
    if extra:
        payload.update(extra)
    return payload
