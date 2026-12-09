"""Expression-tree analyzer and symbolic variable-dependency analysis."""

from typing import Any, Dict, List
import sympy as sp


def expression_depth(expr: sp.Expr) -> int:
    """Compute maximum depth of a SymPy expression tree."""
    if not expr.args:
        return 1
    return 1 + max(expression_depth(arg) for arg in expr.args)


def analyze_expression(expression: str | sp.Expr) -> Dict[str, Any]:
    """Extract variables, constants, operators, complexity, and tree depth."""
    expr = sp.sympify(expression)
    variables = sorted(expr.free_symbols, key=lambda symbol: str(symbol))
    constants = sorted(
        {node for node in sp.preorder_traversal(expr) if node.is_Number},
        key=str,
    )
    operators = sorted({
        type(node).__name__
        for node in sp.preorder_traversal(expr)
        if isinstance(node, sp.Basic) and node.args
    })
    return {
        "expression": str(expr),
        "variables": [str(v) for v in variables],
        "constants": [str(c) for c in constants],
        "operators": operators,
        "complexity": int(sp.count_ops(expr)),
        "tree_depth": expression_depth(expr),
    }


def identify_dependencies(expression: str | sp.Expr, variable_names: List[str]) -> Dict[str, List[str]]:
    """Identify mathematically active variables via symbolic partial derivatives."""
    expr = sp.sympify(expression)
    relevant = []
    for name in variable_names:
        var = sp.Symbol(name)
        deriv = sp.diff(expr, var)
        if sp.simplify(deriv) != 0:
            relevant.append(name)
    return {
        "relevant_variables": relevant,
        "irrelevant_variables": [n for n in variable_names if n not in relevant],
    }
