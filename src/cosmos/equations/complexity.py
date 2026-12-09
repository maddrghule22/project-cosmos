"""Symbolic expression complexity analysis for PROJECT COSMOS."""

from typing import Dict
import sympy as sp


def tree_depth(expr: sp.Expr) -> int:
    """Compute maximum nesting depth of a SymPy expression tree."""
    if not expr.args:
        return 1
    return 1 + max(tree_depth(arg) for arg in expr.args)


def analyze_complexity(
    expression: str | sp.Expr,
    weights: tuple[float, float, float, float] = (1.0, 0.5, 0.5, 1.0),
) -> Dict[str, float | int]:
    """Compute multi-faceted expression-tree complexity metrics."""
    expr = sp.sympify(expression)
    nodes = list(sp.preorder_traversal(expr))
    node_count = len(nodes)
    operator_count = int(sp.count_ops(expr))
    constants = expr.atoms(sp.Float, sp.Integer)
    variables = expr.free_symbols
    functions = expr.atoms(sp.Function)
    depth = tree_depth(expr)
    w1, w2, w3, w4 = weights
    weighted = w1 * node_count + w2 * depth + w3 * len(constants) + w4 * len(functions)
    return {
        "node_count": node_count,
        "operator_count": operator_count,
        "tree_depth": depth,
        "constant_count": len(constants),
        "variable_count": len(variables),
        "function_count": len(functions),
        "weighted_complexity": round(float(weighted), 4),
    }


def compute_complexity(expression: str | sp.Expr) -> int:
    """Backward-compatible scalar AST complexity (Phase 12/13)."""
    expr = sp.sympify(expression)
    return int(sp.count_ops(expr, visual=False) + len(expr.free_symbols) + len(expr.atoms(sp.Number)))
