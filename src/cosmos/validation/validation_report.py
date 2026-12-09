"""Structured validation report dataclass and serialization."""

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List


@dataclass
class ValidationReport:
    """Two-stage physics-informed validation report for a candidate equation."""

    equation: str
    status: str  # "Pass", "Warning", "Fail"
    hard_gates_passed: bool
    score: float
    checks: Dict[str, Any] = field(default_factory=dict)
    reasons: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
