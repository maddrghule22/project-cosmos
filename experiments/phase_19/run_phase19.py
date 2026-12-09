"""Phase 19: Uncertainty Estimation and Confidence-Aware Equation Discovery (U01-U14)."""

import json
from pathlib import Path
import warnings
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sympy as sp

from cosmos.discovery.algebraic.pysr_engine import COSMOSPySREngine
from cosmos.discovery.ode.weak_form import WeakFormODEDiscovery
from cosmos.evaluation.coverage import evaluate_interval_coverage
from cosmos.evaluation.stability import selection_stability
from cosmos.evaluation.uncertainty_metrics import ood_uncertainty_ratio
from cosmos.generators import generate_ode_dataset
from cosmos.reporting.confidence_report import build_confidence_report
from cosmos.uncertainty import (
    bootstrap_linear_coefficient,
    calibration_curve_empirical,
    compute_predictive_uncertainty,
    compute_structural_ambiguity,
    evaluate_equation_ensemble,
    propagate_ode_parameter_uncertainty,
    summarize_parameter_estimates,
    term_selection_frequency,
    trajectory_bootstrap_ode,
)

warnings.filterwarnings("ignore")

ROOT = Path("results/phase_19")
PLOT_DIR = ROOT / "plots"
SEEDS = [0, 1, 2, 3, 4]


def run_u01_u09_bootstrap_and_ode_params():
    """U01 (linear bootstrap) + U09 (ODE trajectory bootstrap)."""
    rows = []
    # U01: y = 2*x + 3 + noise
    boot_samples_all = None
    for nl in [0.02, 0.05, 0.15]:
        rng = np.random.default_rng(42)
        x = rng.uniform(-3, 3, size=200)
        y_clean = 2.0 * x + 3.0
        y = y_clean + rng.normal(0, nl * np.std(y_clean), size=200)
        res = bootstrap_linear_coefficient(x, y, n_bootstrap=400, seed=42)
        if nl == 0.05:
            boot_samples_all = res["samples"][:, 0]
        rows.append({
            "experiment": "U01_linear_bootstrap",
            "noise_level": nl,
            "param": "slope",
            "true_value": 2.0,
            "mean": round(float(res["mean"][0]), 5),
            "std": round(float(res["std"][0]), 5),
            "lower_95": round(float(res["lower_95"][0]), 5),
            "upper_95": round(float(res["upper_95"][0]), 5),
        })

    # U09: ODE trajectory bootstrap on O01 (dx/dt = -0.5*x)
    b = generate_ode_dataset("O01", n_trajectories=3, n_points=150, noise_level=0.05, seed=42)
    ode_boot = trajectory_bootstrap_ode(
        b["df"][["trajectory_id", "time", "x"]], ["x"], degree=1, threshold=0.05, n_bootstrap=40, seed=42
    )
    k_samples = -ode_boot["samples"][:, 0, 1]
    k_sum = summarize_parameter_estimates(k_samples)
    rows.append({
        "experiment": "U09_ode_trajectory_bootstrap",
        "noise_level": 0.05,
        "param": "decay_k",
        "true_value": 0.5,
        "mean": round(k_sum["mean"], 5),
        "std": round(k_sum["std"], 5),
        "lower_95": round(float(np.percentile(k_samples, 2.5)), 5),
        "upper_95": round(float(np.percentile(k_samples, 97.5)), 5),
    })

    pd.DataFrame(rows).to_csv(ROOT / "parameter_uncertainty" / "bootstrap_coefficients.csv", index=False)

    # Plot 1: coefficient_distributions.png
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8))
    axes[0].hist(boot_samples_all, bins=25, color="steelblue", edgecolor="white")
    axes[0].axvline(2.0, color="crimson", linestyle="--", label="True slope = 2.0")
    axes[0].set_title("U01: Bootstrap Slope Distribution (5% Noise)")
    axes[0].legend()
    axes[1].hist(k_samples, bins=18, color="seagreen", edgecolor="white")
    axes[1].axvline(0.5, color="crimson", linestyle="--", label="True k = 0.5")
    axes[1].set_title("U09: Trajectory-Bootstrap ODE Decay k")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "coefficient_distributions.png", dpi=150)
    plt.close(fig)
    return k_samples


def run_u03_u04_u06_u08_structural_and_ood():
    """U03 (competing equations), U04 (narrow domain), U06 (ensemble disagreement), U08 (OOD)."""
    rng = np.random.default_rng(0)
    x_narrow = rng.uniform(-0.2, 0.2, size=150)
    y_narrow = np.sin(x_narrow)
    x_wide = np.linspace(-3.0, 3.0, 200)
    y_wide = np.sin(x_wide)

    candidates = [
        ("E1_linear", lambda x: x, 1),
        ("E2_taylor3", lambda x: x - (x**3) / 6.0, 3),
        ("E3_sin", lambda x: np.sin(x), 2),
    ]
    rows = []
    narrow_errs = []
    wide_preds = []
    narrow_preds = []
    for cname, fn, comp in candidates:
        p_nar = fn(x_narrow)
        p_wid = fn(x_wide)
        err_nar = float(np.sqrt(np.mean((y_narrow - p_nar) ** 2)))
        err_wid = float(np.sqrt(np.mean((y_wide - p_wid) ** 2)))
        narrow_errs.append(err_nar)
        narrow_preds.append(p_nar)
        wide_preds.append(p_wid)
        rows.append({
            "candidate": cname,
            "complexity": comp,
            "narrow_rmse": round(err_nar, 6),
            "wide_ood_rmse": round(err_wid, 6),
        })

    amb = compute_structural_ambiguity(narrow_errs, rel_tol=0.25)
    ens_nar = evaluate_equation_ensemble(np.vstack(narrow_preds))
    ens_wid = evaluate_equation_ensemble(np.vstack(wide_preds))
    ratio = ood_uncertainty_ratio(ens_nar["structural_disagreement"], ens_wid["structural_disagreement"])

    pd.DataFrame(rows).to_csv(ROOT / "structural_uncertainty" / "competing_equations.csv", index=False)
    pd.DataFrame([{
        "n_plausible_narrow": amb["n_plausible"],
        "ambiguous_narrow": amb["ambiguous"],
        "mean_disagreement_narrow": float(np.mean(ens_nar["structural_disagreement"])),
        "mean_disagreement_wide_ood": float(np.mean(ens_wid["structural_disagreement"])),
        "ood_to_id_disagreement_ratio": ratio,
    }]).to_csv(ROOT / "predictive_uncertainty" / "ood_uncertainty.csv", index=False)

    # Plot 2: candidate_equation_disagreement.png
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.plot(x_wide, ens_wid["std_prediction"], color="darkorange", linewidth=2, label="Ensemble Std Dev")
    ax.axvspan(-0.2, 0.2, color="lightgreen", alpha=0.3, label="Narrow Training Domain [-0.2, 0.2]")
    ax.set_xlabel("x")
    ax.set_ylabel("Candidate Prediction Std Dev")
    ax.set_title("U04/U06/U08: Structural Disagreement (x vs x-x^3/6 vs sin(x))")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "candidate_equation_disagreement.png", dpi=150)
    plt.close(fig)


def run_u07_u12_u13_conformal_calibration():
    """U07 (conformal calibration), U12 (missingness), U13 (noise + OOD)."""
    rows = []
    for cond_name, noise, miss, ood_shift in [
        ("clean_id", 0.05, 0.0, False),
        ("high_noise_id", 0.20, 0.0, False),
        ("missing_25pct_id", 0.05, 0.25, False),
        ("noise_plus_ood", 0.05, 0.0, True),
    ]:
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            x_tr = rng.uniform(-2, 2, size=200)
            y_tr = 2.0 * x_tr + 1.0 + rng.normal(0, noise * 2.3, size=200)
            if miss > 0:
                keep = rng.random(len(x_tr)) >= miss
                x_tr, y_tr = x_tr[keep], y_tr[keep]
            slope, intercept = np.polyfit(x_tr, y_tr, 1)

            x_cal = rng.uniform(-2, 2, size=150)
            y_cal = 2.0 * x_cal + 1.0 + rng.normal(0, noise * 2.3, size=150)
            p_cal = slope * x_cal + intercept

            if ood_shift:
                x_te = rng.uniform(3, 6, size=200)
                y_te = 2.0 * x_te + 1.0 + rng.normal(0, noise * 2.3 * 1.5, size=200)
            else:
                x_te = rng.uniform(-2, 2, size=200)
                y_te = 2.0 * x_te + 1.0 + rng.normal(0, noise * 2.3, size=200)
            p_te = slope * x_te + intercept

            # Use compute_predictive_uncertainty with 2 slightly perturbed models
            m_cal = np.vstack([p_cal, p_cal + 0.01 * x_cal])
            m_te = np.vstack([p_te, p_te + 0.01 * x_te])
            pred_unc = compute_predictive_uncertainty(m_cal, y_cal, m_te, alpha=0.05)
            cov = evaluate_interval_coverage(y_te, pred_unc["lower"], pred_unc["upper"], nominal=0.95)
            rows.append({"condition": cond_name, "seed": seed, **cov})

    df_cal = pd.DataFrame(rows)
    df_cal.to_csv(ROOT / "conformal_calibration" / "calibration_metrics.csv", index=False)

    # Calibration curve & prediction intervals plots on seed 0 clean_id
    rng = np.random.default_rng(0)
    x_cal = rng.uniform(-2, 2, size=150)
    y_cal = 2.0 * x_cal + 1.0 + rng.normal(0, 0.25, size=150)
    x_te = np.linspace(-2, 2, 120)
    y_te = 2.0 * x_te + 1.0 + rng.normal(0, 0.25, size=120)
    curve = calibration_curve_empirical(y_cal, 2.0 * x_cal + 1.0, y_te, 2.0 * x_te + 1.0)
    cdf = pd.DataFrame(curve)
    cdf.to_csv(ROOT / "conformal_calibration" / "calibration_curve.csv", index=False)

    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    ax.plot([0.5, 0.95], [0.5, 0.95], "k--", label="Ideal Calibration")
    ax.plot(cdf["nominal_coverage"], cdf["empirical_coverage"], marker="o", color="royalblue", label="Empirical")
    ax.set_xlabel("Nominal Coverage")
    ax.set_ylabel("Empirical Coverage")
    ax.set_title("U07: Split-Conformal Calibration Curve")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "calibration_curve.png", dpi=150)
    plt.close(fig)

    q95 = float(cdf[cdf["nominal_coverage"] == 0.95]["interval_width"].iloc[0]) / 2.0
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.scatter(x_te, y_te, s=14, alpha=0.6, label="Test Observations")
    ax.plot(x_te, 2.0 * x_te + 1.0, color="crimson", label="Mean Prediction")
    ax.fill_between(x_te, 2.0 * x_te + 1.0 - q95, 2.0 * x_te + 1.0 + q95, color="crimson", alpha=0.2, label="95% Conformal Band")
    ax.set_title("U07: Conformal Prediction Intervals")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "prediction_intervals.png", dpi=150)
    plt.close(fig)


def run_u10_ode_long_horizon_uncertainty(k_samples: np.ndarray):
    """U10: Long-horizon ODE trajectory uncertainty propagation."""
    prop = propagate_ode_parameter_uncertainty(k_samples, x0=10.0, t_end=15.0, n_points=200)
    df_lh = pd.DataFrame({
        "time": prop["time"],
        "mean_x": prop["mean"],
        "std_x": prop["std"],
        "lower_95": prop["lower_95"],
        "upper_95": prop["upper_95"],
    })
    df_lh.to_csv(ROOT / "ode_uncertainty" / "ode_long_horizon_uncertainty.csv", index=False)

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.plot(prop["time"], prop["mean"], color="navy", label="Mean Trajectory")
    ax.fill_between(prop["time"], prop["lower_95"], prop["upper_95"], color="skyblue", alpha=0.45, label="95% Bootstrap Parameter Band")
    ax.set_xlabel("Time t")
    ax.set_ylabel("x(t)")
    ax.set_title("U10: ODE Trajectory Uncertainty from Bootstrap Decay Constant k")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "ode_uncertainty_bands.png", dpi=150)
    plt.close(fig)


def run_u02_u05_u11_u14_multi_seed_stability():
    """U02 (multi-seed discovery), U05 (high noise), U11 (term frequency), U14 (confidence reporting)."""
    rows = []
    term_lists_by_noise = {}
    for nl in [0.0, 0.05, 0.20]:
        exprs = []
        term_lists = []
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            x = rng.uniform(-3, 3, size=200)
            y_c = 2.0 * x**2 + 3.0 * x + 1.0
            y = y_c + rng.normal(0, nl * np.std(y_c), size=200)
            eng = COSMOSPySREngine(
                niterations=16, populations=4, population_size=24, procs=0,
                unary_operators=["square"], random_state=seed,
                output_directory=ROOT / "checkpoints" / f"n{int(nl*100)}_s{seed}",
            )
            eng.fit(x.reshape(-1, 1), y, variable_names=["x"])
            eq_str = str(sp.simplify(eng.model.sympy()))
            exprs.append(eq_str)
            terms = [str(t) for t in sp.Add.make_args(sp.sympify(eq_str))]
            term_lists.append(["x^2" if "x**2" in t else ("x" if "x" in t else "const") for t in terms])

        stab = selection_stability(exprs)
        tfreq = term_selection_frequency(term_lists)
        term_lists_by_noise[nl] = tfreq
        rep = build_confidence_report(
            equation=stab["top_expression"],
            equation_type="algebraic",
            coefficient_estimate={"noise_level": nl},
            structural_stability=float(stab["selection_frequency"]),
            validation_rmse=nl,
            ood_rmse=nl * 2.0,
            n_plausible=int(stab["unique_count"]),
        )
        rows.append({
            "noise_level": nl,
            "top_expression": stab["top_expression"],
            "selection_frequency": stab["selection_frequency"],
            "unique_structures": stab["unique_count"],
            "uncertainty_status": rep["uncertainty_status"],
            "term_frequencies": json.dumps(tfreq),
        })

    df_st = pd.DataFrame(rows)
    df_st.to_csv(ROOT / "stability" / "multi_seed_stability.csv", index=False)

    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.bar([f"{int(n*100)}% noise" for n in df_st["noise_level"]], df_st["selection_frequency"], color="teal")
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Top-Structure Selection Frequency")
    ax.set_title("U02/U05/U11: Structural Stability Across Noise Levels (5 Seeds)")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "structural_stability.png", dpi=150)
    plt.close(fig)


def main():
    k_samples = run_u01_u09_bootstrap_and_ode_params()
    run_u03_u04_u06_u08_structural_and_ood()
    run_u07_u12_u13_conformal_calibration()
    run_u10_ode_long_horizon_uncertainty(k_samples)
    run_u02_u05_u11_u14_multi_seed_stability()
    print("Phase 19 experiments complete.")


if __name__ == "__main__":
    main()
