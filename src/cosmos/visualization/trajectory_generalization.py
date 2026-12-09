"""ODE long-horizon trajectory and energy conservation plots."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def plot_long_horizon_trajectories(traj_df: pd.DataFrame, output_path: Path | str) -> Path:
    """Plot true vs discovered ODE long-horizon trajectory x(t)."""
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.plot(traj_df["time"], traj_df["x_true"], color="black", linewidth=2.0, label="True x(t)")
    ax.plot(traj_df["time"], traj_df["x_pred"], color="crimson", linestyle="--", linewidth=1.6, label="Discovered WeakForm x(t)")
    ax.axvline(10.0, color="gray", linestyle=":", label="Training Horizon (t=10)")
    ax.set_xlabel("Time t")
    ax.set_ylabel("Position x(t)")
    ax.set_title("Harmonic Oscillator Long-Horizon Generalization (t in [0, 30])")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    out = Path(output_path)
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def plot_energy_conservation(traj_df: pd.DataFrame, output_path: Path | str) -> Path:
    """Plot true vs discovered mechanical energy E(t) over long horizon."""
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.plot(traj_df["time"], traj_df["energy_true"], color="black", linewidth=2.0, label="True Conserved Energy")
    ax.plot(traj_df["time"], traj_df["energy_pred"], color="royalblue", linestyle="--", linewidth=1.6, label="Discovered Model Energy")
    ax.set_xlabel("Time t")
    ax.set_ylabel("Mechanical Energy E(t)")
    ax.set_title("Harmonic Oscillator Energy Conservation Over Long Horizon")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    out = Path(output_path)
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out
