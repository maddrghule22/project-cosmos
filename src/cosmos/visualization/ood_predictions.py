"""In-domain vs OOD prediction and generalization-gap plots."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def plot_in_domain_vs_ood(df: pd.DataFrame, output_path: Path | str) -> Path:
    """Bar chart comparing median ID RMSE vs OOD RMSE by model."""
    agg = df.groupby("model", as_index=False).agg(
        id_rmse=("id_rmse", "median"),
        ood_rmse=("ood_rmse", lambda s: np.median(np.clip(s, 0.0, 200.0))),
    )
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    x = np.arange(len(agg))
    w = 0.36
    ax.bar(x - w / 2, agg["id_rmse"], width=w, label="In-Domain RMSE")
    ax.bar(x + w / 2, agg["ood_rmse"], width=w, label="OOD RMSE (clipped <=200)")
    ax.set_xticks(x)
    ax.set_xticklabels(agg["model"], rotation=15)
    ax.set_yscale("log")
    ax.set_ylabel("Median RMSE (log scale)")
    ax.set_title("In-Domain vs. Out-of-Distribution RMSE Across Models")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    out = Path(output_path)
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def plot_generalization_gap(df: pd.DataFrame, output_path: Path | str) -> Path:
    """Plot generalization gap G = RMSE_OOD - RMSE_ID across benchmarks."""
    agg = df.groupby(["benchmark", "model"], as_index=False)["generalization_gap"].median()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for model, grp in agg.groupby("model"):
        ax.plot(grp["benchmark"], np.clip(grp["generalization_gap"], -10, 200), marker="o", label=model)
    ax.set_ylabel("Median Generalization Gap (clipped <=200)")
    ax.set_title("Generalization Gap Across Algebraic Benchmarks")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    out = Path(output_path)
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out
