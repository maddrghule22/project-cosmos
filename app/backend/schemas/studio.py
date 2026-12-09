"""Pydantic schemas for COSMOS Studio REST API v1."""

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class SampleDatasetRequest(BaseModel):
    preset: Literal["A02_polynomial", "O03_oscillator"] = "A02_polynomial"
    noise_level: float = 0.02
    seed: int = 42


class ExperimentCreateRequest(BaseModel):
    dataset_id: str
    name: str = "COSMOS Discovery Run"
    track: Literal["algebraic", "ode"]
    algorithm: str = "cosmos"
    seeds: List[int] = Field(default_factory=lambda: [0, 1])
    niterations: int = 15
    populations: int = 4
    population_size: int = 24
    ode_degree: int = 2
    ode_threshold: float = 0.1
    use_variable_screening: bool = True
    use_complexity_selection: bool = True
    use_uncertainty_estimation: bool = True
    use_physics_validation: bool = True


class CandidateValidateRequest(BaseModel):
    domain_variable: str = "x"
    domain_min: float = -3.0
    domain_max: float = 3.0


class BenchmarkRunRequest(BaseModel):
    track: Literal["algebraic", "ode"] = "algebraic"
