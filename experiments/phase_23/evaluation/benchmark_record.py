"""Standardized BenchmarkRecord schema for Phase 23."""

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any, Dict, Optional


@dataclass
class BenchmarkRecord:
    experiment_id: str
    method: str
    track: str
    dataset: str
    seed: int
    train_rmse: float
    validation_rmse: float
    test_rmse: Optional[float]
    structural_recovery: Optional[float]
    coefficient_error: Optional[float]
    complexity: Optional[float]
    ood_rmse: Optional[float]
    runtime_seconds: float
    peak_memory_mb: Optional[float]
    status: str
    configuration: Dict[str, Any]

    def save(self, path: str | Path) -> None:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(asdict(self), file, indent=4)
