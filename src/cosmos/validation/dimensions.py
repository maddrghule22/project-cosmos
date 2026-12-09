"""Physical dimension representation and symbolic dimensional analysis."""

from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, Tuple
import sympy as sp


@dataclass(frozen=True)
class Dimension:
    """Physical dimension represented as exponents of (M, L, T, I, Theta)."""

    mass: Fraction | int | float = 0
    length: Fraction | int | float = 0
    time: Fraction | int | float = 0
    current: Fraction | int | float = 0
    temperature: Fraction | int | float = 0

    def __post_init__(self):
        object.__setattr__(self, "mass", Fraction(self.mass).limit_denominator(1000))
        object.__setattr__(self, "length", Fraction(self.length).limit_denominator(1000))
        object.__setattr__(self, "time", Fraction(self.time).limit_denominator(1000))
        object.__setattr__(self, "current", Fraction(self.current).limit_denominator(1000))
        object.__setattr__(self, "temperature", Fraction(self.temperature).limit_denominator(1000))

    def __mul__(self, other: "Dimension") -> "Dimension":
        return Dimension(
            self.mass + other.mass,
            self.length + other.length,
            self.time + other.time,
            self.current + other.current,
            self.temperature + other.temperature,
        )

    def __truediv__(self, other: "Dimension") -> "Dimension":
        return Dimension(
            self.mass - other.mass,
            self.length - other.length,
            self.time - other.time,
            self.current - other.current,
            self.temperature - other.temperature,
        )

    def power(self, exponent: Fraction | int | float) -> "Dimension":
        exp_f = Fraction(exponent).limit_denominator(1000)
        return Dimension(
            self.mass * exp_f,
            self.length * exp_f,
            self.time * exp_f,
            self.current * exp_f,
            self.temperature * exp_f,
        )


DIMENSIONLESS = Dimension()
MASS = Dimension(mass=1)
LENGTH = Dimension(length=1)
TIME = Dimension(time=1)
CURRENT = Dimension(current=1)
TEMPERATURE = Dimension(temperature=1)

VELOCITY = LENGTH / TIME
ACCELERATION = LENGTH / TIME.power(2)
FORCE = MASS * ACCELERATION
ENERGY = FORCE * LENGTH
MOMENTUM = MASS * VELOCITY
VOLTAGE = ENERGY / (CURRENT * TIME)
RESISTANCE = VOLTAGE / CURRENT
CAPACITANCE = (CURRENT * TIME) / VOLTAGE

_TRANSCENDENTAL_FUNCS = (sp.sin, sp.cos, sp.tan, sp.exp, sp.log)


def infer_expression_dimension(
    expr: str | sp.Expr,
    symbol_dims: Dict[str, Dimension],
) -> Dimension:
    """Recursively infer the Dimension of a SymPy expression, raising ValueError on mismatch."""
    parsed = sp.sympify(expr)

    if isinstance(parsed, sp.Number):
        return DIMENSIONLESS
    if isinstance(parsed, sp.Symbol):
        name = parsed.name
        if name not in symbol_dims:
            raise ValueError(f"Unknown dimension for symbol '{name}'")
        return symbol_dims[name]
    if isinstance(parsed, sp.Add):
        dims = [infer_expression_dimension(arg, symbol_dims) for arg in parsed.args]
        first = dims[0]
        for d in dims[1:]:
            if d != first:
                raise ValueError(f"Dimensional addition mismatch: {first} vs {d} in {parsed}")
        return first
    if isinstance(parsed, sp.Mul):
        acc = DIMENSIONLESS
        for arg in parsed.args:
            acc = acc * infer_expression_dimension(arg, symbol_dims)
        return acc
    if isinstance(parsed, sp.Pow):
        base, exp_node = parsed.args
        base_dim = infer_expression_dimension(base, symbol_dims)
        if not exp_node.is_number:
            exp_dim = infer_expression_dimension(exp_node, symbol_dims)
            if exp_dim != DIMENSIONLESS:
                raise ValueError(f"Exponent must be dimensionless, got {exp_dim} in {parsed}")
            if base_dim != DIMENSIONLESS:
                raise ValueError(f"Non-numeric exponent on dimensional base {base_dim} in {parsed}")
            return DIMENSIONLESS
        return base_dim.power(float(exp_node))
    if isinstance(parsed, _TRANSCENDENTAL_FUNCS):
        arg_dim = infer_expression_dimension(parsed.args[0], symbol_dims)
        if arg_dim != DIMENSIONLESS:
            raise ValueError(
                f"Argument of {parsed.func.__name__} must be dimensionless, got {arg_dim}"
            )
        return DIMENSIONLESS

    raise ValueError(f"Unsupported expression node for dimensional analysis: {type(parsed).__name__}")


def check_equation_dimensions(
    lhs_expr: str | sp.Expr,
    rhs_expr: str | sp.Expr,
    symbol_dims: Dict[str, Dimension],
) -> Tuple[bool, str]:
    """Check whether lhs_expr and rhs_expr are both internally valid and dimensionally equal."""
    try:
        lhs_dim = infer_expression_dimension(lhs_expr, symbol_dims)
        rhs_dim = infer_expression_dimension(rhs_expr, symbol_dims)
    except ValueError as exc:
        return False, str(exc)
    if lhs_dim != rhs_dim:
        return False, f"LHS dimension {lhs_dim} != RHS dimension {rhs_dim}"
    return True, f"Consistent dimension: {lhs_dim}"


def check_dimensional_consistency(
    expected_dim: Dimension,
    rhs_expr: str | sp.Expr,
    symbol_dims: Dict[str, Dimension],
) -> Dict[str, object]:
    """Backward-compatible helper checking rhs_expr against expected_dim."""
    try:
        rhs_dim = infer_expression_dimension(rhs_expr, symbol_dims)
    except ValueError as exc:
        return {"dimensionally_consistent": False, "error": f"Incompatible dimensions: {exc}"}
    if rhs_dim != expected_dim:
        return {
            "dimensionally_consistent": False,
            "error": f"Incompatible dimensions: expected {expected_dim}, got {rhs_dim}",
        }
    return {"dimensionally_consistent": True, "error": ""}
