"""Extrapolation error plots across input domains."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def plot_extrapolation_error(pred_df: pd.DataFrame, output_path: Path | str) -> Path:
    """Plot true vs predicted curves over training and OOD regions."""
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    df_s = pred_df.sort_values("x")
    ax.plot(df_s["x"], df_s["y_true"], color="black", linewidth=2.2, label="Ground Truth")
    for col in [c for c in df_s.columns if c.startswith("pred_")]:
        ax.plot(df_s["x"], df_s[col], linestyle="--", label=col.replace("pred_", ""))
    ax.axvspan(-np.pi, np.pi, color="lightgreen", alpha=0.18, label="Training Domain [-pi, pi]")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_ylim(-2.5, 2.5)
    ax.set_title("Trigonometric Extrapolation: sin(x) Beyond [-pi, pi]")
    ax.legend(loc="upper right", fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    out = Path(output_path)
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out
