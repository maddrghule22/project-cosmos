"""Generate Phase 23 competitive comparison plots."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

TBL_DIR = Path("experiments/phase_23/results/tables")
AGG_DIR = Path("experiments/phase_23/results/aggregated")
PLOT_DIR = Path("experiments/phase_23/results/plots")
PLOT_DIR.mkdir(parents=True, exist_ok=True)


def generate_plots():
    t_alg = pd.read_csv(TBL_DIR / "track_a_overall.csv")
    t_ode = pd.read_csv(TBL_DIR / "track_b_overall.csv")
    agg_alg = pd.read_csv(AGG_DIR / "algebraic_aggregated.csv")

    # 1. structural_recovery_by_algorithm.png
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    axes[0].bar(t_alg["algorithm"], t_alg["recovery_rate"], color="teal")
    axes[0].set_ylim(0, 1.05)
    axes[0].set_title("Track A: Structural Recovery Rate")
    axes[0].grid(axis="y", alpha=0.3)

    axes[1].bar(t_ode["algorithm"], t_ode["recovery_rate"], color="darkorange")
    axes[1].set_ylim(0, 1.05)
    axes[1].set_title("Track B: Dynamical Recovery Rate")
    axes[1].grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "structural_recovery_by_algorithm.png", dpi=150)
    plt.close(fig)

    # 2. accuracy_vs_complexity.png
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.scatter(t_alg["complexity_mean"], t_alg["rmse_mean"], s=100, color="crimson")
    for _, r in t_alg.iterrows():
        ax.annotate(r["algorithm"], (r["complexity_mean"] * 1.03, r["rmse_mean"]), fontsize=9)
    ax.set_xscale("log")
    ax.set_xlabel("Mean Complexity (log scale)")
    ax.set_ylabel("Mean In-Domain Test RMSE")
    ax.set_title("Track A: Accuracy vs. Complexity")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "accuracy_vs_complexity.png", dpi=150)
    plt.close(fig)

    # 3. ood_generalization_comparison.png
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    vals = np.clip(t_alg["ood_rmse_median"], 1e-4, 200.0)
    ax.bar(t_alg["algorithm"], vals, color="slateblue")
    ax.set_yscale("log")
    ax.set_ylabel("Median OOD RMSE (log scale)")
    ax.set_title("Track A: Out-of-Distribution Generalization")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "ood_generalization_comparison.png", dpi=150)
    plt.close(fig)

    # 4. runtime_memory_comparison.png
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    axes[0].bar(t_alg["algorithm"], t_alg["runtime_mean"], color="steelblue")
    axes[0].set_title("Track A Mean Runtime (s)")
    axes[0].grid(axis="y", alpha=0.3)
    axes[1].bar(t_ode["algorithm"], t_ode["runtime_mean"], color="seagreen")
    axes[1].set_title("Track B Mean Runtime (s)")
    axes[1].grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "runtime_memory_comparison.png", dpi=150)
    plt.close(fig)

    # 5. robustness_comparison.png
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for alg, grp in agg_alg.groupby("algorithm"):
        ax.plot(grp["condition"], grp["var_f1_mean"], marker="o", label=alg)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Mean Variable Selection F1")
    ax.set_title("Clean vs. Robust (10% Noise + 10% Missing + 5 Dummies) Variable F1")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "robustness_comparison.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    generate_plots()
