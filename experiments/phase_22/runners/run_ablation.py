"""Shared ablation variant definitions and config builder for Phase 22."""

from copy import deepcopy
from typing import Any, Dict
import yaml

from cosmos.algorithm import COSMOSConfig

ABLATIONS: Dict[str, Dict[str, bool]] = {
    "C0": {},
    "A1": {"variable_screening": False},
    "A2": {"complexity_optimization": False},
    "A3": {"uncertainty_estimation": False},
    "A4": {"physics_validation": False},
    "A5": {"ood_evaluation": False},
    # Selected component interactions
    "I_no_var_comp": {"variable_screening": False, "complexity_optimization": False},
    "I_no_comp_unc": {"complexity_optimization": False, "uncertainty_estimation": False},
    "I_no_phys_ood": {"physics_validation": False, "ood_evaluation": False},
    "I_no_var_unc": {"variable_screening": False, "uncertainty_estimation": False},
}


def load_base_config(path: str = "experiments/phase_22/configs/full_cosmos.yaml") -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def create_ablation_config(base_config: Dict[str, Any], variant: str) -> Dict[str, Any]:
    cfg = deepcopy(base_config)
    for comp, enabled in ABLATIONS[variant].items():
        cfg["components"][comp] = enabled
    return cfg


def to_cosmos_config(cfg_dict: Dict[str, Any], seed: int, **extra) -> COSMOSConfig:
    comp = cfg_dict["components"]
    disc = cfg_dict["discovery"]
    # Multi-seed uncertainty uses [seed, seed+100] when uncertainty is enabled, single seed when disabled
    seeds = [seed, seed + 100] if comp["uncertainty_estimation"] else [seed]
    return COSMOSConfig(
        seeds=seeds,
        niterations=disc["niterations"],
        populations=disc["populations"],
        population_size=disc["population_size"],
        use_variable_screening=comp["variable_screening"],
        use_complexity_selection=comp["complexity_optimization"],
        use_uncertainty_estimation=comp["uncertainty_estimation"],
        use_physics_validation=comp["physics_validation"],
        use_ood_evaluation=comp["ood_evaluation"],
        **extra,
    )
