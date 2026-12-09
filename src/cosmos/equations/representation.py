"""Standardized equation representation and AST helpers for PROJECT COSMOS."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
import sympy as sp


@dataclass
class EquationRepresentation:
    """Common COSMOS representation for algebraic and ODE equations."""

    equation_id: str
    expression: str
    variables: List[str] = field(default_factory=list)
    constants: Dict[str, float] = field(default_factory=dict)
    operators: List[str] = field(default_factory=list)
    equation_type: str = "algebraic"  # "algebraic" or "ode"
    # ODE-specific fields
    state_variables: List[str] = field(default_factory=list)
    independent_variable: str = "t"
    derivative_order: Optional[int] = None
    initial_conditions: Dict[str, float] = field(default_factory=dict)
    parameters: Dict[str, float] = field(default_factory=dict)
    is_system: bool = False
    domain_restrictions: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


def extract_variables(expression: str | sp.Expr) -> List[str]:
    """Return sorted free variable names in a symbolic expression."""
    expr = sp.sympify(expression)
    return sorted(str(s) for s in expr.free_symbols)


def extract_operators(expression: str | sp.Expr) -> List[str]:
    """Return sorted operator names present in a SymPy expression."""
    expr = sp.sympify(expression)
    ops = set()
    for node in sp.preorder_traversal(expr):
        if isinstance(node, sp.Basic) and node.args:
            ops.add(type(node).__name__)
    return sorted(ops)
