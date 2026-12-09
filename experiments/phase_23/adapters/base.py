"""Standardized BenchmarkResult interface and memory/runtime helpers."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class BenchmarkResult:
    algorithm: str
    benchmark_id: str
    track: str
    equations: List[str]
    prediction_rmse: Optional[float] = None
    ood_rmse: Optional[float] = None
    structural_recovery: Optional[bool] = None
    coefficient_error: Optional[float] = None
    variable_f1: Optional[float] = None
    complexity: Optional[float] = None
    runtime_seconds: Optional[float] = None
    peak_memory_mb: Optional[float] = None
    status: str = "ok"
    metadata: Dict[str, Any] = field(default_factory=dict)


def run_comparison(algorithms: List[Any], dataset: Dict[str, Any], config: Dict[str, Any]) -> List[BenchmarkResult]:
    return [alg.run(dataset=dataset, config=config) for alg in algorithms]
