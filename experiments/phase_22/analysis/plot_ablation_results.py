"""Generate Phase 22 ablation comparison plots."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

TBL_DIR = Path("experiments/phase_22/results/tables")
PLOT_DIR = Path("experiments/phase_22/results/plots")
PLOT_DIR.mkdir(parents=True, exist_ok=True)


def generate_plots():
    df_a = pd.read_csv(TBL_DIR / "variant_comparison_algebraic.csv")

    # 1. ablation_comparison.png (Recovery Rate & Variable F1)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    x = np.arange(len(df_a))
    w = 0.36
    ax.bar(x - w / 2, df_a["recovery_rate"], width=w, label="Numeric Recovery Rate")
    ax.bar(x + w / 2, df_a["var_f1_mean"], width=w, label="Variable Selection F1")
    ax.set_xticks(x)
    ax.set_xticklabels(df_a["variant"], rotation=25)
    ax.set_ylim(0, 1.1)
    ax.set_ylabel("Score")
    ax.set_title("Phase 22 Algebraic Ablation: Recovery Rate & Variable F1")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "ablation_comparison.png", dpi=150)
    plt.close(fig)

    # 2. accuracy_vs_complexity.png
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.scatter(df_a["complexity_mean"], df_a["test_rmse_mean"], s=90, color="crimson")
    for _, row in df_a.iterrows():
        ax.annotate(row["variant"], (row["complexity_mean"] + 0.08, row["test_rmse_mean"]), fontsize=8)
    ax.set_xlabel("Mean Complexity")
    ax.set_ylabel("Mean Test RMSE")
    ax.set_title("Accuracy vs. Complexity Across Ablation Variants")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "accuracy_vs_complexity.png", dpi=150)
    plt.close(fig)

    # 3. runtime_comparison.png
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.bar(df_a["variant"], df_a["runtime_mean"], color="steelblue")
    plt.xticks(rotation=25)
    ax.set_ylabel("Mean Runtime (sec)")
    ax.set_title("Computational Cost by Ablation Variant")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "runtime_comparison.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    generate_plots()
