"""Base interface for COSMOS variable selectors."""

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class SelectionResult:
    method: str
    selected_variables: List[str]
    scores: Dict[str, float] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
