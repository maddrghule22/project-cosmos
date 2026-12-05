import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp


def test_symbolic_differentiation():
    x = sp.symbols("x")
    expression = x**3 + 2 * x**2 + 5 * x + 1
    derivative = sp.diff(expression, x)
    assert sp.expand(derivative - (3 * x**2 + 4 * x + 5)) == 0


def test_ode_solver():
    def system(t, y):
        return [-0.4 * y[0]]

    solution = solve_ivp(
        system, (0, 5), [5.0], t_eval=np.linspace(0, 5, 100), rtol=1e-8, atol=1e-8
    )
    expected = 5 * np.exp(-0.4 * solution.t)
    assert solution.success
    assert np.allclose(solution.y[0], expected, atol=1e-5)


def test_numpy():
    x = np.array([1, 2, 3])
    assert np.mean(x) == 2


def test_symbolic_simplification():
    x = sp.symbols("x")
    expression = (x + 1) ** 2 - x**2
    assert sp.expand(expression) == 2 * x + 1
