"""Conservation law and dissipation validation helpers."""

from typing import Dict
import numpy as np


def oscillator_energy(position: np.ndarray, velocity: np.ndarray, omega: float) -> np.ndarray:
    """Specific mechanical energy E = 0.5*v^2 + 0.5*omega^2*x^2."""
    pos = np.asarray(position, dtype=float)
    vel = np.asarray(velocity, dtype=float)
    return 0.5 * (vel**2) + 0.5 * (omega**2) * (pos**2)


def pendulum_energy(theta: np.ndarray, omega_dot: np.ndarray, g: float = 9.81, L: float = 1.0) -> np.ndarray:
    """Specific mechanical energy of a simple pendulum: 0.5*(L*theta_dot)^2 + g*L*(1 - cos(theta))."""
    th = np.asarray(theta, dtype=float)
    td = np.asarray(omega_dot, dtype=float)
    return 0.5 * (L * td) ** 2 + g * L * (1.0 - np.cos(th))


def angular_momentum_2d(pos: np.ndarray, vel: np.ndarray) -> np.ndarray:
    """Specific 2D angular momentum L_z = x*v_y - y*v_x for central-force motion."""
    pos = np.asarray(pos, dtype=float)
    vel = np.asarray(vel, dtype=float)
    return pos[:, 0] * vel[:, 1] - pos[:, 1] * vel[:, 0]


def conservation_error(quantity: np.ndarray) -> float:
    """Maximum relative drift of a conserved quantity from its initial value."""
    q = np.asarray(quantity, dtype=float)
    initial = q[0]
    scale = max(abs(float(initial)), 1e-12)
    return float(np.max(np.abs(q - initial)) / scale)


def check_conservation(quantity: np.ndarray, tol: float = 1e-2) -> Dict[str, float | bool]:
    """Verify whether a quantity is conserved within relative tolerance."""
    rel_err = conservation_error(quantity)
    return {"relative_drift": rel_err, "conserved": bool(rel_err <= tol)}


def check_energy_dissipation(energy: np.ndarray, tol: float = 1e-6) -> Dict[str, float | bool]:
    """Verify non-increasing mechanical energy for passive damped systems."""
    e = np.asarray(energy, dtype=float)
    diffs = np.diff(e)
    max_increase = float(np.max(diffs)) if len(diffs) else 0.0
    net_drop = float(e[0] - e[-1])
    return {
        "max_step_increase": max_increase,
        "net_energy_drop": net_drop,
        "dissipative": bool(max_increase <= tol and net_drop >= -tol),
    }
