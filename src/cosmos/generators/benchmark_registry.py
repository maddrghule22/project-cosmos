"""Registry of controlled algebraic (A01-A08) and ODE (O01-O06) benchmarks."""

from dataclasses import dataclass
from typing import Callable, Dict, List, Tuple
import numpy as np


@dataclass(frozen=True)
class AlgebraicBenchmarkSpec:
    dataset_id: str
    name: str
    equation_str: str
    sympy_str: str
    variables: Tuple[str, ...]
    constants: Dict[str, float]
    difficulty: str
    train_domain: Dict[str, Tuple[float, float]]
    ood_domain: Dict[str, Tuple[float, float]]
    units: Dict[str, str]
    func: Callable[[Dict[str, np.ndarray]], np.ndarray]


@dataclass(frozen=True)
class ODEBenchmarkSpec:
    dataset_id: str
    name: str
    equation_str: str
    first_order_form: str
    state_variables: Tuple[str, ...]
    parameters: Dict[str, float]
    default_initial_conditions: List[List[float]]
    time_interval: Tuple[float, float]
    units: Dict[str, str]
    rhs: Callable[[float, np.ndarray, Dict[str, float]], np.ndarray]


ALGEBRAIC_BENCHMARKS: Dict[str, AlgebraicBenchmarkSpec] = {
    "A01": AlgebraicBenchmarkSpec(
        dataset_id="A01",
        name="Linear",
        equation_str="y = 3*x + 5",
        sympy_str="3*x + 5",
        variables=("x",),
        constants={"a": 3.0, "b": 5.0},
        difficulty="easy",
        train_domain={"x": (-5.0, 5.0)},
        ood_domain={"x": (5.0, 12.0)},
        units={"x": "dimensionless", "y": "dimensionless"},
        func=lambda v: 3.0 * v["x"] + 5.0,
    ),
    "A02": AlgebraicBenchmarkSpec(
        dataset_id="A02",
        name="Quadratic Polynomial",
        equation_str="y = 2*x**2 + 3*x + 1",
        sympy_str="2*x**2 + 3*x + 1",
        variables=("x",),
        constants={"a": 2.0, "b": 3.0, "c": 1.0},
        difficulty="easy",
        train_domain={"x": (-5.0, 5.0)},
        ood_domain={"x": (5.0, 10.0)},
        units={"x": "dimensionless", "y": "dimensionless"},
        func=lambda v: 2.0 * (v["x"] ** 2) + 3.0 * v["x"] + 1.0,
    ),
    "A03": AlgebraicBenchmarkSpec(
        dataset_id="A03",
        name="Trigonometric Sine",
        equation_str="y = sin(x)",
        sympy_str="sin(x)",
        variables=("x",),
        constants={},
        difficulty="medium",
        train_domain={"x": (-6.28, 6.28)},
        ood_domain={"x": (6.28, 12.56)},
        units={"x": "rad", "y": "dimensionless"},
        func=lambda v: np.sin(v["x"]),
    ),
    "A04": AlgebraicBenchmarkSpec(
        dataset_id="A04",
        name="Exponential Decay",
        equation_str="y = exp(-0.5*x)",
        sympy_str="exp(-0.5*x)",
        variables=("x",),
        constants={"k": 0.5},
        difficulty="medium",
        train_domain={"x": (0.0, 6.0)},
        ood_domain={"x": (6.0, 12.0)},
        units={"x": "dimensionless", "y": "dimensionless"},
        func=lambda v: np.exp(-0.5 * v["x"]),
    ),
    "A05": AlgebraicBenchmarkSpec(
        dataset_id="A05",
        name="Rational Function",
        equation_str="y = 1 / (x + 2)",
        sympy_str="1/(x + 2)",
        variables=("x",),
        constants={"c": 2.0},
        difficulty="medium",
        train_domain={"x": (-1.5, 5.0)},  # Strictly avoids pole at x = -2
        ood_domain={"x": (5.0, 12.0)},
        units={"x": "dimensionless", "y": "dimensionless"},
        func=lambda v: 1.0 / (v["x"] + 2.0),
    ),
    "A06": AlgebraicBenchmarkSpec(
        dataset_id="A06",
        name="Multivariable Polynomial",
        equation_str="y = x1**2 + 2*x2",
        sympy_str="x1**2 + 2*x2",
        variables=("x1", "x2"),
        constants={"c": 2.0},
        difficulty="medium",
        train_domain={"x1": (-3.0, 3.0), "x2": (-3.0, 3.0)},
        ood_domain={"x1": (3.0, 6.0), "x2": (3.0, 6.0)},
        units={"x1": "dimensionless", "x2": "dimensionless", "y": "dimensionless"},
        func=lambda v: (v["x1"] ** 2) + 2.0 * v["x2"],
    ),
    "A07": AlgebraicBenchmarkSpec(
        dataset_id="A07",
        name="Mixed Polynomial-Trigonometric",
        equation_str="y = x**2 + 0.5*sin(x)",
        sympy_str="x**2 + 0.5*sin(x)",
        variables=("x",),
        constants={"a": 0.5},
        difficulty="hard",
        train_domain={"x": (-4.0, 4.0)},
        ood_domain={"x": (4.0, 8.0)},
        units={"x": "rad", "y": "dimensionless"},
        func=lambda v: (v["x"] ** 2) + 0.5 * np.sin(v["x"]),
    ),
    "A08": AlgebraicBenchmarkSpec(
        dataset_id="A08",
        name="Square Root Domain-Restricted",
        equation_str="y = sqrt(x + 3)",
        sympy_str="sqrt(x + 3)",
        variables=("x",),
        constants={"c": 3.0},
        difficulty="hard",
        train_domain={"x": (-2.5, 6.0)},  # Strictly x > -3
        ood_domain={"x": (6.0, 15.0)},
        units={"x": "dimensionless", "y": "dimensionless"},
        func=lambda v: np.sqrt(v["x"] + 3.0),
    ),
}


ODE_BENCHMARKS: Dict[str, ODEBenchmarkSpec] = {
    "O01": ODEBenchmarkSpec(
        dataset_id="O01",
        name="Exponential Decay",
        equation_str="dx/dt = -k*x",
        first_order_form="dx/dt = -0.5*x",
        state_variables=("x",),
        parameters={"k": 0.5},
        default_initial_conditions=[[10.0], [5.0], [2.5], [15.0], [8.0]],
        time_interval=(0.0, 10.0),
        units={"t": "s", "x": "dimensionless", "k": "1/s"},
        rhs=lambda t, y, p: np.array([-p["k"] * y[0]]),
    ),
    "O02": ODEBenchmarkSpec(
        dataset_id="O02",
        name="Exponential Growth",
        equation_str="dx/dt = k*x",
        first_order_form="dx/dt = 0.2*x",
        state_variables=("x",),
        parameters={"k": 0.2},
        default_initial_conditions=[[1.0], [2.0], [0.5], [3.0], [1.5]],
        time_interval=(0.0, 10.0),
        units={"t": "s", "x": "dimensionless", "k": "1/s"},
        rhs=lambda t, y, p: np.array([p["k"] * y[0]]),
    ),
    "O03": ODEBenchmarkSpec(
        dataset_id="O03",
        name="Simple Harmonic Oscillator",
        equation_str="d2x/dt2 = -w**2*x",
        first_order_form="dx/dt = v; dv/dt = -4.0*x",
        state_variables=("x", "v"),
        parameters={"w": 2.0},
        default_initial_conditions=[[1.0, 0.0], [0.0, 2.0], [2.0, -1.0], [-1.5, 0.5], [0.5, 1.5]],
        time_interval=(0.0, 10.0),
        units={"t": "s", "x": "m", "v": "m/s", "w": "rad/s"},
        rhs=lambda t, y, p: np.array([y[1], -(p["w"] ** 2) * y[0]]),
    ),
    "O04": ODEBenchmarkSpec(
        dataset_id="O04",
        name="Damped Harmonic Oscillator",
        equation_str="d2x/dt2 = -c*dx/dt - k*x",
        first_order_form="dx/dt = v; dv/dt = -0.6*v - 4.0*x",
        state_variables=("x", "v"),
        parameters={"c": 0.6, "k": 4.0},
        default_initial_conditions=[[1.5, 0.0], [2.0, 1.0], [-1.0, 2.0], [0.5, -1.5], [3.0, -0.5]],
        time_interval=(0.0, 10.0),
        units={"t": "s", "x": "m", "v": "m/s", "c": "1/s", "k": "1/s^2"},
        rhs=lambda t, y, p: np.array([y[1], -p["c"] * y[1] - p["k"] * y[0]]),
    ),
    "O05": ODEBenchmarkSpec(
        dataset_id="O05",
        name="Logistic Growth",
        equation_str="dx/dt = r*x*(1 - x/K)",
        first_order_form="dx/dt = 0.8*x*(1 - x/10.0)",
        state_variables=("x",),
        parameters={"r": 0.8, "K": 10.0},
        default_initial_conditions=[[0.5], [1.0], [2.0], [15.0], [12.0]],
        time_interval=(0.0, 10.0),
        units={"t": "s", "x": "dimensionless", "r": "1/s", "K": "dimensionless"},
        rhs=lambda t, y, p: np.array([p["r"] * y[0] * (1.0 - y[0] / p["K"])]),
    ),
    "O06": ODEBenchmarkSpec(
        dataset_id="O06",
        name="Coupled Linear System",
        equation_str="dx/dt = A*x",
        first_order_form="dx1/dt = -0.1*x1 + 2.0*x2; dx2/dt = -2.0*x1 - 0.1*x2",
        state_variables=("x1", "x2"),
        parameters={"a11": -0.1, "a12": 2.0, "a21": -2.0, "a22": -0.1},
        default_initial_conditions=[[2.0, 0.0], [0.0, 2.0], [1.5, 1.5], [-1.0, 2.0], [1.0, -1.0]],
        time_interval=(0.0, 10.0),
        units={"t": "s", "x1": "dimensionless", "x2": "dimensionless"},
        rhs=lambda t, y, p: np.array([
            p["a11"] * y[0] + p["a12"] * y[1],
            p["a21"] * y[0] + p["a22"] * y[1],
        ]),
    ),
}


def get_algebraic_spec(dataset_id: str) -> AlgebraicBenchmarkSpec:
    if dataset_id not in ALGEBRAIC_BENCHMARKS:
        raise KeyError(f"Unknown algebraic benchmark: {dataset_id}")
    return ALGEBRAIC_BENCHMARKS[dataset_id]


def get_ode_spec(dataset_id: str) -> ODEBenchmarkSpec:
    if dataset_id not in ODE_BENCHMARKS:
        raise KeyError(f"Unknown ODE benchmark: {dataset_id}")
    return ODE_BENCHMARKS[dataset_id]
