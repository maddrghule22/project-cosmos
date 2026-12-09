"""Phase 17: Equation Complexity Optimization experiments (C01-C12)."""

from pathlib import Path
import time
import warnings
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sympy as sp
from sklearn.model_selection import train_test_split

from cosmos.discovery.algebraic.candidate_evaluator import evaluate_candidates
from cosmos.discovery.algebraic.pysr_engine import COSMOSPySREngine
from cosmos.discovery.ode.weak_form import WeakFormODEDiscovery
from cosmos.equations.complexity import analyze_complexity, compute_complexity
from cosmos.equations.domain_analysis import inspect_real_domain
from cosmos.equations.equivalence import check_equivalence_with_domain
from cosmos.evaluation.overfitting_analysis import detect_overfitting
from cosmos.evaluation.structure import evaluate_structural_recovery
from cosmos.generators import generate_algebraic_dataset, generate_ode_dataset
from cosmos.optimization import (
    compute_mdl_score,
    pareto_frontier,
    score_multiobjective,
    select_mdl_candidate,
    select_pareto_knee,
    select_simplest_acceptable,
)

warnings.filterwarnings("ignore")

ROOT = Path("results/phase_17")
ALG_DIR = ROOT / "algebraic"
ODE_DIR = ROOT / "ode"
OPT_DIR = ROOT / "optimization"
PLOT_DIR = ROOT / "plots"
CKPT_DIR = ROOT / "checkpoints"

for d in (ALG_DIR, ODE_DIR, OPT_DIR, PLOT_DIR, CKPT_DIR):
    d.mkdir(parents=True, exist_ok=True)

SEEDS = [0, 1, 2, 3, 4]


def _eval_expr_on_x(expr_str: str, x_vals: np.ndarray) -> np.ndarray:
    """Safely evaluate a 1D PySR/SymPy expression on x_vals."""
    x_sym = sp.Symbol("x")
    expr = sp.sympify(expr_str, locals={"x": x_sym})
    fn = sp.lambdify(x_sym, expr, modules=["numpy"])
    out = np.asarray(fn(x_vals), dtype=float)
    if out.ndim == 0:
        out = np.full_like(x_vals, float(out), dtype=float)
    return out


def run_c01_c02_c06_complexity_and_equivalence() -> pd.DataFrame:
    """C01, C02, C06: Complexity metrics, domain equivalence, and polynomial degree growth."""
    benchmarks = [
        ("linear", "2*x + 3"),
        ("quadratic", "2*x**2 + 3*x + 1"),
        ("harmonic", "sin(2*x) + 0.5*cos(x)"),
        ("exponential", "3*exp(-0.5*x) + 1"),
        ("rational", "(x**2 - 1)/(x - 1)"),
        ("deg1_poly", "1.5*x + 2"),
        ("deg2_poly", "0.5*x**2 + 1.5*x + 2"),
        ("deg3_poly", "0.2*x**3 + 0.5*x**2 + 1.5*x + 2"),
        ("deg4_poly", "0.1*x**4 + 0.2*x**3 + 0.5*x**2 + 1.5*x + 2"),
    ]
    rows = []
    for label, expr in benchmarks:
        metrics = analyze_complexity(expr)
        dom = inspect_real_domain(expr)
        rows.append({
            "label": label,
            "expression": expr,
            "legacy_complexity": compute_complexity(expr),
            "real_domain": dom["continuous_domain"],
            "is_full_reals": dom["continuous_domain"] == "Reals",
            **metrics,
        })

    eq_checks = [
        ("C02_rational_singularity", "(x**2 - 1)/(x - 1)", "x + 1"),
        ("C02_sqrt_square", "sqrt(x)**2", "x"),
        ("C02_commuted_poly", "1 + 3*x + 2*x**2", "2*x**2 + 3*x + 1"),
    ]
    for check_name, a, b in eq_checks:
        res = check_equivalence_with_domain(a, b, variable="x")
        rows.append({
            "label": check_name,
            "expression": f"{a} == {b}",
            "legacy_complexity": compute_complexity(a),
            "real_domain": f"{res['domain_a']} vs {res['domain_b']}",
            "is_full_reals": res["same_real_domain"],
            "node_count": analyze_complexity(a)["node_count"],
            "operator_count": analyze_complexity(a)["operator_count"],
            "tree_depth": analyze_complexity(a)["tree_depth"],
            "constant_count": analyze_complexity(a)["constant_count"],
            "variable_count": analyze_complexity(a)["variable_count"],
            "function_count": analyze_complexity(a)["function_count"],
            "weighted_complexity": analyze_complexity(a)["weighted_complexity"],
            "symbolically_equivalent": res["symbolically_equivalent"],
            "same_real_domain": res["same_real_domain"],
            "strictly_equivalent": res["strictly_equivalent"],
        })

    df = pd.DataFrame(rows)
    df.to_csv(ALG_DIR / "complexity_metrics.csv", index=False)
    return df


def run_algebraic_selection_experiments():
    """C03-C05, C07-C09, C11-C12: PySR on A02 across clean, 10% noise, and narrow domain."""
    conditions = [
        {"condition": "clean", "noise_level": 0.0, "x_range": (-5.0, 5.0)},
        {"condition": "noise_10pct", "noise_level": 0.10, "x_range": (-5.0, 5.0)},
        {"condition": "narrow_domain", "noise_level": 0.05, "x_range": (-0.5, 0.5)},
    ]

    candidate_rows = []
    pareto_rows = []
    mdl_rows = []
    selection_rows = []
    timing_rows = []

    # Fixed OOD evaluation grid [5, 10]
    rng_ood = np.random.default_rng(999)
    x_ood = rng_ood.uniform(5.0, 10.0, size=200)
    y_ood_true = 2.0 * x_ood**2 + 3.0 * x_ood + 1.0

    for cond in conditions:
        cname = cond["condition"]
        noise_level = cond["noise_level"]
        x_lo, x_hi = cond["x_range"]

        for seed in SEEDS:
            t0 = time.perf_counter()
            if cname == "narrow_domain":
                rng = np.random.default_rng(seed)
                x = rng.uniform(x_lo, x_hi, size=300)
                y_clean = 2.0 * x**2 + 3.0 * x + 1.0
                sy = float(np.std(y_clean))
                y = y_clean + rng.normal(0.0, noise_level * sy, size=300)
                X = x.reshape(-1, 1)
                gt_expr = "2*x**2 + 3*x + 1"
                domain = {"x": (x_lo, x_hi)}
            else:
                bundle = generate_algebraic_dataset(
                    "A02", sample_count=300, noise_level=noise_level, seed=seed
                )
                df_data = bundle["df"]
                X = df_data[["x"]].to_numpy(dtype=float)
                y = df_data["y"].to_numpy(dtype=float)
                gt_expr = bundle["spec"].sympy_str
                domain = bundle["spec"].train_domain

            X_train, X_tmp, y_train, y_tmp = train_test_split(
                X, y, test_size=0.4, random_state=seed
            )
            X_val, X_test, y_val, y_test = train_test_split(
                X_tmp, y_tmp, test_size=0.5, random_state=seed
            )

            engine = COSMOSPySREngine(
                niterations=25,
                populations=4,
                population_size=24,
                procs=0,
                maxsize=18,
                maxdepth=6,
                binary_operators=["+", "-", "*", "/"],
                unary_operators=["square"],
                random_state=seed,
                output_directory=CKPT_DIR / f"{cname}_s{seed}",
            )
            engine.fit(X_train, y_train, variable_names=["x"])
            fit_time = time.perf_counter() - t0

            cand_df = evaluate_candidates(
                engine.model, X_train, y_train, X_val, y_val, X_test, y_test
            )

            candidates = []
            for _, row in cand_df.iterrows():
                eq_str = str(row["equation"])
                try:
                    y_ood_pred = _eval_expr_on_x(eq_str, x_ood)
                    if not np.all(np.isfinite(y_ood_pred)):
                        ood_rmse = float("inf")
                    else:
                        ood_rmse = float(np.sqrt(np.mean((y_ood_true - y_ood_pred) ** 2)))
                except Exception:
                    ood_rmse = float("inf")

                comp_info = analyze_complexity(eq_str)
                ov = detect_overfitting(float(row["test_rmse"]), ood_rmse)
                rec = evaluate_structural_recovery(eq_str, gt_expr, domain=domain)
                mdl_val = compute_mdl_score(
                    float(row["validation_rmse"]) ** 2,
                    int(row["complexity"]),
                    len(y_val),
                )

                cand_dict = {
                    "condition": cname,
                    "seed": seed,
                    "equation_index": int(row["equation_index"]),
                    "equation": eq_str,
                    "complexity": int(row["complexity"]),
                    "ast_node_count": int(comp_info["node_count"]),
                    "tree_depth": int(comp_info["tree_depth"]),
                    "operator_count": int(comp_info["operator_count"]),
                    "weighted_complexity": float(comp_info["weighted_complexity"]),
                    "train_rmse": float(row["train_rmse"]),
                    "validation_error": float(row["validation_rmse"]),
                    "test_rmse": float(row["test_rmse"]),
                    "ood_rmse": ood_rmse,
                    "ood_to_in_ratio": float(ov["ood_to_in_ratio"]),
                    "overfitting_detected": bool(ov["overfitting_detected"]),
                    "mdl_score": float(mdl_val),
                    "exact_symbolic": bool(rec["exact_symbolic"]),
                    "numeric_equivalent": bool(rec["numeric_equivalent"]),
                }
                candidates.append(cand_dict)
                candidate_rows.append(cand_dict)

            # Pareto frontier
            pf = pareto_frontier(candidates)
            for p in pf:
                pareto_rows.append({**p, "is_pareto_optimal": True})

            # MDL table
            for c in candidates:
                mdl_rows.append({
                    "condition": cname,
                    "seed": seed,
                    "equation": c["equation"],
                    "complexity": c["complexity"],
                    "validation_error": c["validation_error"],
                    "mdl_score": c["mdl_score"],
                    "ood_rmse": c["ood_rmse"],
                    "numeric_equivalent": c["numeric_equivalent"],
                })

            # Compare 5 selection strategies
            sel_acc = min(candidates, key=lambda item: item["validation_error"])
            sel_tol = select_simplest_acceptable(candidates, tolerance=0.05)
            sel_mdl = select_mdl_candidate(candidates, n_samples=len(y_val))
            sel_knee = select_pareto_knee(candidates)
            sel_multi = score_multiobjective(candidates, alpha=1.0, beta=0.05)[0]

            strategies = [
                ("accuracy_only", sel_acc),
                ("tolerance_5pct", sel_tol),
                ("mdl", sel_mdl),
                ("pareto_knee", sel_knee),
                ("multiobjective", sel_multi),
            ]
            for strat_name, chosen in strategies:
                selection_rows.append({
                    "condition": cname,
                    "seed": seed,
                    "strategy": strat_name,
                    "equation": chosen["equation"],
                    "complexity": chosen["complexity"],
                    "ast_node_count": chosen["ast_node_count"],
                    "validation_error": chosen["validation_error"],
                    "test_rmse": chosen["test_rmse"],
                    "ood_rmse": chosen["ood_rmse"],
                    "ood_to_in_ratio": chosen["ood_to_in_ratio"],
                    "overfitting_detected": chosen["overfitting_detected"],
                    "mdl_score": chosen["mdl_score"],
                    "exact_symbolic": chosen["exact_symbolic"],
                    "numeric_equivalent": chosen["numeric_equivalent"],
                })

            timing_rows.append({
                "track": "algebraic",
                "condition": cname,
                "seed": seed,
                "runtime_sec": round(fit_time, 3),
                "n_candidates": len(candidates),
                "n_pareto": len(pf),
            })

    cand_all = pd.DataFrame(candidate_rows)
    pf_all = pd.DataFrame(pareto_rows)
    mdl_all = pd.DataFrame(mdl_rows)
    sel_all = pd.DataFrame(selection_rows)
    tim_all = pd.DataFrame(timing_rows)

    cand_all.to_csv(ALG_DIR / "candidate_equations.csv", index=False)
    sel_all.to_csv(ALG_DIR / "equation_recovery.csv", index=False)
    pf_all.to_csv(OPT_DIR / "pareto_frontier.csv", index=False)
    mdl_all.to_csv(OPT_DIR / "mdl_comparison.csv", index=False)
    sel_all.to_csv(OPT_DIR / "selection_comparison.csv", index=False)

    return cand_all, pf_all, sel_all, tim_all


def run_c10_ode_complexity():
    """C10: ODE term-complexity optimization on O03 (10% noise) across STLSQ thresholds."""
    thresholds = [0.01, 0.05, 0.1, 0.25, 0.5]
    eq_rows = []
    term_rows = []
    traj_rows = []
    timing_rows = []

    for seed in SEEDS:
        bundle = generate_ode_dataset(
            "O03", n_trajectories=3, n_points=200, noise_level=0.10, seed=seed
        )
        df = bundle["df"]
        train_df = df[df["trajectory_id"] < 2].copy()
        test_df = df[df["trajectory_id"] == 2].sort_values("time").copy()
        t_eval = test_df["time"].to_numpy(dtype=float)
        y0 = test_df[["x_clean", "v_clean"]].iloc[0].to_numpy(dtype=float)
        true_traj = test_df[["x_clean", "v_clean"]].to_numpy(dtype=float)

        for thr in thresholds:
            t0 = time.perf_counter()
            model = WeakFormODEDiscovery(
                degree=3, threshold=thr, n_intervals=25, window_points=30
            )
            model.fit(train_df, ["x", "v"])
            fit_time = time.perf_counter() - t0

            coef = model.coef_matrix_
            equations = []
            for s_idx in range(coef.shape[0]):
                terms = [
                    f"{coef[s_idx, f_idx]:.4f}*{f_name}"
                    for f_idx, f_name in enumerate(model.feature_names)
                    if abs(coef[s_idx, f_idx]) > 1e-12
                ]
                equations.append(" + ".join(terms) if terms else "0")
            active_terms = int(np.sum(np.abs(coef) > 1e-12))
            total_terms = int(coef.size)

            try:
                pred_traj = model.simulate_trajectory(y0, t_eval)
                traj_rmse = float(np.sqrt(np.mean((true_traj - pred_traj) ** 2)))
            except Exception:
                traj_rmse = float("inf")

            eq_rows.append({
                "seed": seed,
                "threshold": thr,
                "dx_dt": equations[0],
                "dv_dt": equations[1],
                "active_terms": active_terms,
                "total_library_terms": total_terms,
                "trajectory_rmse": traj_rmse,
            })

            for s_idx, s_name in enumerate(["dx/dt", "dv/dt"]):
                for f_idx, f_name in enumerate(model.feature_names):
                    val = float(coef[s_idx, f_idx])
                    if abs(val) > 1e-12:
                        term_rows.append({
                            "seed": seed,
                            "threshold": thr,
                            "equation": s_name,
                            "term": f_name,
                            "coefficient": round(val, 6),
                        })

            traj_rows.append({
                "seed": seed,
                "threshold": thr,
                "active_terms": active_terms,
                "trajectory_rmse": traj_rmse,
            })
            timing_rows.append({
                "track": "ode",
                "condition": f"thr_{thr}",
                "seed": seed,
                "runtime_sec": round(fit_time, 4),
                "n_candidates": total_terms,
                "n_pareto": active_terms,
            })

    eq_df = pd.DataFrame(eq_rows)
    term_df = pd.DataFrame(term_rows)
    traj_df = pd.DataFrame(traj_rows)
    tim_df = pd.DataFrame(timing_rows)

    eq_df.to_csv(ODE_DIR / "discovered_equations.csv", index=False)
    term_df.to_csv(ODE_DIR / "selected_terms.csv", index=False)
    traj_df.to_csv(ODE_DIR / "trajectory_comparison.csv", index=False)
    return eq_df, traj_df, tim_df


def generate_plots(cand_df: pd.DataFrame, pf_df: pd.DataFrame, sel_df: pd.DataFrame):
    """Generate the 4 required Phase 17 plots."""
    # 1. complexity_vs_error.png
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for cname, grp in cand_df.groupby("condition"):
        agg = grp.groupby("complexity", as_index=False)["validation_error"].median()
        ax.plot(agg["complexity"], agg["validation_error"], marker="o", label=cname)
    ax.set_yscale("log")
    ax.set_xlabel("Candidate Complexity (PySR nodes)")
    ax.set_ylabel("Median Validation RMSE (log scale)")
    ax.set_title("Complexity vs. Validation Error Across Conditions (A02)")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "complexity_vs_error.png", dpi=150)
    plt.close(fig)

    # 2. pareto_frontier.png (seed 0 noise_10pct)
    sub_all = cand_df[(cand_df["condition"] == "noise_10pct") & (cand_df["seed"] == 0)]
    sub_pf = pf_df[(pf_df["condition"] == "noise_10pct") & (pf_df["seed"] == 0)].sort_values("complexity")
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.scatter(sub_all["complexity"], sub_all["validation_error"], alpha=0.5, label="All Candidates")
    ax.plot(sub_pf["complexity"], sub_pf["validation_error"], color="crimson", marker="s", linewidth=2, label="Pareto Frontier")
    knee = sel_df[(sel_df["condition"] == "noise_10pct") & (sel_df["seed"] == 0) & (sel_df["strategy"] == "pareto_knee")]
    if not knee.empty:
        ax.scatter(knee["complexity"], knee["validation_error"], color="gold", edgecolor="black", s=130, zorder=5, label="Pareto Knee")
    ax.set_xlabel("Complexity")
    ax.set_ylabel("Validation RMSE")
    ax.set_title("Pareto Frontier (A02, 10% Noise, Seed 0)")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "pareto_frontier.png", dpi=150)
    plt.close(fig)

    # 3. equation_size_distribution.png
    fig, ax = plt.subplots(figsize=(7, 4.5))
    order = ["accuracy_only", "tolerance_5pct", "mdl", "pareto_knee", "multiobjective"]
    data = [sel_df[sel_df["strategy"] == s]["complexity"].to_numpy() for s in order]
    ax.boxplot(data, tick_labels=order)
    ax.set_ylabel("Selected Equation Complexity")
    ax.set_title("Equation Size Distribution by Selection Strategy")
    ax.grid(axis="y", alpha=0.3)
    plt.xticks(rotation=15)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "equation_size_distribution.png", dpi=150)
    plt.close(fig)

    # 4. overfitting_analysis.png
    fig, ax = plt.subplots(figsize=(7, 4.5))
    agg_ov = sel_df.groupby("strategy", as_index=False).agg(
        in_rmse=("test_rmse", "median"),
        ood_rmse=("ood_rmse", lambda s: np.median(np.clip(s, 0, 500))),
    )
    x = np.arange(len(agg_ov))
    w = 0.35
    ax.bar(x - w / 2, agg_ov["in_rmse"], width=w, label="In-Domain Test RMSE")
    ax.bar(x + w / 2, agg_ov["ood_rmse"], width=w, label="OOD [5, 10] RMSE (clipped <=500)")
    ax.set_xticks(x)
    ax.set_xticklabels(agg_ov["strategy"], rotation=15)
    ax.set_ylabel("Median RMSE")
    ax.set_title("In-Domain vs. OOD Generalization by Selection Strategy")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "overfitting_analysis.png", dpi=150)
    plt.close(fig)


def main():
    import sys
    skip_pysr = "--skip-pysr" in sys.argv
    print("Running C01/C02/C06 complexity & domain equivalence checks...")
    run_c01_c02_c06_complexity_and_equivalence()

    if skip_pysr:
        print("Loading existing algebraic PySR CSVs (--skip-pysr)...")
        cand_df = pd.read_csv(ALG_DIR / "candidate_equations.csv")
        pf_df = pd.read_csv(OPT_DIR / "pareto_frontier.csv")
        sel_df = pd.read_csv(OPT_DIR / "selection_comparison.csv")
        tim_alg = pd.DataFrame()
    else:
        print("Running C03-C05, C07-C09, C11-C12 algebraic PySR + selection experiments (5 seeds)...")
        cand_df, pf_df, sel_df, tim_alg = run_algebraic_selection_experiments()

    print("Running C10 ODE weak-form complexity optimization (5 seeds)...")
    _, _, tim_ode = run_c10_ode_complexity()

    tim_all = pd.concat([tim_alg, tim_ode], ignore_index=True)
    tim_all.to_csv(OPT_DIR / "computational_cost.csv", index=False)

    print("Generating Phase 17 plots...")
    generate_plots(cand_df, pf_df, sel_df)
    print("Phase 17 experiments complete.")


if __name__ == "__main__":
    main()
