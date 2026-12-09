"""Phase 18: Out-of-Distribution Generalization experiments (G01-G14)."""

from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import sympy as sp

from cosmos.discovery.algebraic.pysr_engine import COSMOSPySREngine
from cosmos.discovery.generalization import propose_next_sample_point
from cosmos.discovery.ode.weak_form import WeakFormODEDiscovery
from cosmos.evaluation.extrapolation import (
    ALGEBRAIC_OOD_BENCHMARKS,
    evaluate_ml_extrapolation,
    make_ml_baselines,
)
from cosmos.evaluation.generalization_metrics import compute_generalization_metrics
from cosmos.evaluation.ode_generalization import (
    compute_harmonic_energy,
    evaluate_ode_trajectory_error,
    generate_decay_trajectory,
    generate_harmonic_trajectory,
)
from cosmos.evaluation.ood_splits import algebraic_ood_split
from cosmos.evaluation.parameter_generalization import evaluate_parameter_generalization
from cosmos.evaluation.sampling_generalization import evaluate_sampling_generalization
from cosmos.evaluation.structure import evaluate_structural_recovery
from cosmos.visualization import (
    plot_energy_conservation,
    plot_extrapolation_error,
    plot_generalization_gap,
    plot_in_domain_vs_ood,
    plot_long_horizon_trajectories,
)

warnings.filterwarnings("ignore")

ROOT = Path("results/phase_18")
ALG_DIR = ROOT / "algebraic"
ALG_PRED_DIR = ALG_DIR / "predictions"
ODE_DIR = ROOT / "ode"
ODE_TRAJ_DIR = ODE_DIR / "trajectories"
COMB_DIR = ROOT / "combined_robustness"
PLOT_DIR = ROOT / "plots"
CKPT_DIR = ROOT / "checkpoints"

for d in (ALG_DIR, ALG_PRED_DIR, ODE_DIR, ODE_TRAJ_DIR, COMB_DIR, PLOT_DIR, CKPT_DIR):
    d.mkdir(parents=True, exist_ok=True)

SEEDS = [0, 1, 2, 3, 4]


def _eval_expr_on_x(expr_str: str, x_vals: np.ndarray) -> np.ndarray:
    x_sym = sp.Symbol("x")
    expr = sp.sympify(expr_str, locals={"x": x_sym})
    fn = sp.lambdify(x_sym, expr, modules=["numpy"])
    out = np.asarray(fn(x_vals), dtype=float)
    if out.ndim == 0:
        out = np.full_like(x_vals, float(out), dtype=float)
    return out


def _fit_pysr_1d(X_train: np.ndarray, y_train: np.ndarray, seed: int, tag: str, unary_ops: list[str]):
    engine = COSMOSPySREngine(
        niterations=20,
        populations=4,
        population_size=24,
        procs=0,
        maxsize=16,
        maxdepth=6,
        binary_operators=["+", "-", "*", "/"],
        unary_operators=unary_ops,
        random_state=seed,
        output_directory=CKPT_DIR / f"{tag}_s{seed}",
    )
    engine.fit(X_train, y_train, variable_names=["x"])
    return str(engine.model.sympy())


def run_g01_to_g04_algebraic_extrapolation():
    """G01-G04, G14: Polynomial, Trigonometric, Exponential, Rational extrapolation across 5 seeds."""
    extrap_rows = []
    recovery_rows = []

    unary_map = {
        "polynomial": ["square"],
        "trigonometric": ["sin", "cos"],
        "exponential": ["exp"],
        "rational": ["square"],
    }

    for bname, spec in ALGEBRAIC_OOD_BENCHMARKS.items():
        func = spec["func"]
        tr_rng = spec["train_range"]
        ood_rng = spec["ood_range"]
        gt_expr = spec["expr"]

        for seed in SEEDS:
            ml_res = evaluate_ml_extrapolation(
                func, tr_rng, ood_rng, n_train=250, noise_level=0.0, seed=seed
            )
            for model_name, metrics in ml_res.items():
                extrap_rows.append({
                    "experiment": f"G_{bname}",
                    "benchmark": bname,
                    "seed": seed,
                    "model": model_name,
                    **metrics,
                })

            splits = algebraic_ood_split(
                n_train=250, n_id_test=200, n_ood_test=300,
                train_range=tr_rng, ood_range=ood_rng, seed=seed,
            )
            X_tr, X_id, X_ood = splits["X_train"], splits["X_id_test"], splits["X_ood"]
            y_tr, y_id, y_ood = func(X_tr.ravel()), func(X_id.ravel()), func(X_ood.ravel())

            eq_str = _fit_pysr_1d(X_tr, y_tr, seed, bname, unary_map[bname])
            try:
                p_tr = _eval_expr_on_x(eq_str, X_tr.ravel())
                p_id = _eval_expr_on_x(eq_str, X_id.ravel())
                p_ood = _eval_expr_on_x(eq_str, X_ood.ravel())
            except Exception:
                p_tr = np.full_like(y_tr, np.nan)
                p_id = np.full_like(y_id, np.nan)
                p_ood = np.full_like(y_ood, np.nan)

            pysr_metrics = compute_generalization_metrics(y_tr, p_tr, y_id, p_id, y_ood, p_ood)
            extrap_rows.append({
                "experiment": f"G_{bname}",
                "benchmark": bname,
                "seed": seed,
                "model": "PySR",
                **pysr_metrics,
            })

            rec = evaluate_structural_recovery(eq_str, gt_expr, domain={"x": tr_rng})
            recovery_rows.append({
                "benchmark": bname,
                "seed": seed,
                "ground_truth": gt_expr,
                "discovered": eq_str,
                "exact_symbolic": rec["exact_symbolic"],
                "numeric_equivalent": rec["numeric_equivalent"],
                "id_rmse": pysr_metrics["id_rmse"],
                "ood_rmse": pysr_metrics["ood_rmse"],
            })

            # Save seed 0 trigonometric curve for extrapolation_error.png
            if bname == "trigonometric" and seed == 0:
                x_grid = np.linspace(-4.0 * np.pi, 4.0 * np.pi, 400)
                pred_df = pd.DataFrame({"x": x_grid, "y_true": np.sin(x_grid)})
                for mname, mobj in make_ml_baselines(seed=0).items():
                    mobj.fit(X_tr, y_tr)
                    pred_df[f"pred_{mname}"] = mobj.predict(x_grid.reshape(-1, 1))
                pred_df["pred_PySR"] = _eval_expr_on_x(eq_str, x_grid)
                pred_df.to_csv(ALG_PRED_DIR / "trig_predictions.csv", index=False)

    extrap_df = pd.DataFrame(extrap_rows)
    rec_df = pd.DataFrame(recovery_rows)
    extrap_df[["experiment", "benchmark", "seed", "model", "train_rmse", "id_rmse"]].to_csv(
        ALG_DIR / "in_domain_metrics.csv", index=False
    )
    extrap_df.to_csv(ALG_DIR / "extrapolation_metrics.csv", index=False)
    rec_df.to_csv(ALG_DIR / "equation_recovery.csv", index=False)
    return extrap_df, rec_df


def run_g05_g06_g13_identifiability_and_efficiency():
    """G05 narrow-domain identifiability + active expansion, G06 sample sizes, G13 unseen families."""
    # G05: sin(x) on narrow [-0.25, 0.25] vs wide [-pi, pi]
    ident_rows = []
    for label, rng_tr in [("narrow_0.25", (-0.25, 0.25)), ("wide_pi", (-np.pi, np.pi))]:
        for seed in SEEDS:
            splits = algebraic_ood_split(
                n_train=200, n_id_test=100, n_ood_test=200,
                train_range=rng_tr, ood_range=(-2.0 * np.pi, 2.0 * np.pi), seed=seed,
            )
            X_tr, y_tr = splits["X_train"], np.sin(splits["X_train"].ravel())
            X_id, y_id = splits["X_id_test"], np.sin(splits["X_id_test"].ravel())
            X_ood, y_ood = splits["X_ood"], np.sin(splits["X_ood"].ravel())
            eq = _fit_pysr_1d(X_tr, y_tr, seed, f"G05_{label}", ["sin", "cos"])
            m = compute_generalization_metrics(
                y_tr, _eval_expr_on_x(eq, X_tr.ravel()),
                y_id, _eval_expr_on_x(eq, X_id.ravel()),
                y_ood, _eval_expr_on_x(eq, X_ood.ravel()),
            )
            rec = evaluate_structural_recovery(eq, "sin(x)", domain={"x": (-np.pi, np.pi)})
            ident_rows.append({
                "regime": label,
                "seed": seed,
                "discovered": eq,
                "numeric_equivalent": rec["numeric_equivalent"],
                **m,
            })
    pd.DataFrame(ident_rows).to_csv(ALG_PRED_DIR / "identifiability.csv", index=False)

    # Active domain expansion check (x vs sin(x))
    prop = propose_next_sample_point(["x", "sin(x)"], search_range=(-np.pi, np.pi), n_grid=201)
    pd.DataFrame([prop]).to_csv(ALG_PRED_DIR / "active_expansion.csv", index=False)

    # G06: training sample sizes [25, 50, 150, 300] on polynomial
    eff_rows = []
    spec = ALGEBRAIC_OOD_BENCHMARKS["polynomial"]
    for n_tr in [25, 50, 150, 300]:
        for seed in SEEDS:
            ml_res = evaluate_ml_extrapolation(
                spec["func"], spec["train_range"], spec["ood_range"],
                n_train=n_tr, noise_level=0.02, seed=seed,
            )
            for model_name, metrics in ml_res.items():
                eff_rows.append({"n_train": n_tr, "seed": seed, "model": model_name, **metrics})
    pd.DataFrame(eff_rows).to_csv(ALG_PRED_DIR / "sample_efficiency.csv", index=False)

    # G13: unseen equation family y = x * sin(x)
    g13_rows = []
    for seed in SEEDS:
        splits = algebraic_ood_split(
            n_train=250, n_id_test=150, n_ood_test=250,
            train_range=(-np.pi, np.pi), ood_range=(-2.5 * np.pi, 2.5 * np.pi), seed=seed,
        )
        fn = lambda x: x * np.sin(x)
        X_tr, y_tr = splits["X_train"], fn(splits["X_train"].ravel())
        X_id, y_id = splits["X_id_test"], fn(splits["X_id_test"].ravel())
        X_ood, y_ood = splits["X_ood"], fn(splits["X_ood"].ravel())
        eq = _fit_pysr_1d(X_tr, y_tr, seed, "G13_xsinx", ["sin", "cos"])
        m = compute_generalization_metrics(
            y_tr, _eval_expr_on_x(eq, X_tr.ravel()),
            y_id, _eval_expr_on_x(eq, X_id.ravel()),
            y_ood, _eval_expr_on_x(eq, X_ood.ravel()),
        )
        rec = evaluate_structural_recovery(eq, "x*sin(x)", domain={"x": (-np.pi, np.pi)})
        g13_rows.append({"seed": seed, "discovered": eq, "numeric_equivalent": rec["numeric_equivalent"], **m})
    pd.DataFrame(g13_rows).to_csv(ALG_PRED_DIR / "unseen_families.csv", index=False)


def run_g07_to_g10_ode_generalization():
    """G07-G10: ODE initial conditions, long-horizon + energy, sampling, parameters."""
    # G07: Exponential decay dx/dt = -0.5*x, train x0 in {1, 2, 3}, test x0 in {0.5, 4.0, 5.0}
    ic_rows = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        train_frames = []
        for tid, x0 in enumerate([1.0, 2.0, 3.0]):
            t, x = generate_decay_trajectory(x0, k=0.5, t_end=8.0, n_points=200)
            sx = np.std(x)
            train_frames.append(pd.DataFrame({
                "trajectory_id": tid,
                "time": t,
                "x": x + rng.normal(0.0, 0.02 * sx, len(t)),
            }))
        train_df = pd.concat(train_frames, ignore_index=True)
        model = WeakFormODEDiscovery(degree=2, threshold=0.05, n_intervals=25, window_points=25)
        model.fit(train_df, ["x"])

        for split_type, ic_list in [("in_domain", [1.0, 2.0, 3.0]), ("ood_ic", [0.5, 4.0, 5.0])]:
            for x0 in ic_list:
                t_ev, x_true = generate_decay_trajectory(x0, k=0.5, t_end=10.0, n_points=250)
                x_pred = model.simulate_trajectory(np.array([x0]), t_ev).ravel()
                err = evaluate_ode_trajectory_error(x_true, x_pred)
                ic_rows.append({
                    "seed": seed,
                    "split": split_type,
                    "x0": x0,
                    "trajectory_rmse": err["trajectory_rmse"],
                })
    pd.DataFrame(ic_rows).to_csv(ODE_DIR / "initial_condition_metrics.csv", index=False)

    # G08: Harmonic oscillator long horizon t in [0, 30] + energy conservation
    lh_rows = []
    omega = 2.0
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        train_frames = []
        for tid, (x0, v0) in enumerate([(1.0, 0.0), (0.0, 2.0), (1.5, -1.0)]):
            t, st = generate_harmonic_trajectory(x0, v0, omega=omega, t_end=10.0, n_points=250)
            sx, sv = np.std(st[:, 0]), np.std(st[:, 1])
            train_frames.append(pd.DataFrame({
                "trajectory_id": tid,
                "time": t,
                "x": st[:, 0] + rng.normal(0.0, 0.02 * sx, len(t)),
                "v": st[:, 1] + rng.normal(0.0, 0.02 * sv, len(t)),
            }))
        train_df = pd.concat(train_frames, ignore_index=True)
        model = WeakFormODEDiscovery(degree=2, threshold=0.1, n_intervals=25, window_points=30)
        model.fit(train_df, ["x", "v"])

        for horizon in [10.0, 20.0, 30.0]:
            t_ev, true_st = generate_harmonic_trajectory(1.2, 0.5, omega=omega, t_end=horizon, n_points=int(horizon * 25))
            pred_st = model.simulate_trajectory(np.array([1.2, 0.5]), t_ev)
            err = evaluate_ode_trajectory_error(true_st, pred_st, omega=omega)
            lh_rows.append({
                "seed": seed,
                "horizon_t": horizon,
                "regime": "in_horizon" if horizon <= 10.0 else "long_horizon",
                **err,
            })
            if seed == 0 and horizon == 30.0:
                traj_df = pd.DataFrame({
                    "time": t_ev,
                    "x_true": true_st[:, 0],
                    "v_true": true_st[:, 1],
                    "x_pred": pred_st[:, 0],
                    "v_pred": pred_st[:, 1],
                    "energy_true": compute_harmonic_energy(true_st, omega=omega),
                    "energy_pred": compute_harmonic_energy(pred_st, omega=omega),
                })
                traj_df.to_csv(ODE_TRAJ_DIR / "harmonic_long_horizon.csv", index=False)
                plot_long_horizon_trajectories(traj_df, PLOT_DIR / "long_horizon_trajectories.png")
                plot_energy_conservation(traj_df, PLOT_DIR / "energy_conservation.png")

    pd.DataFrame(lh_rows).to_csv(ODE_DIR / "long_horizon_metrics.csv", index=False)

    # G09: Sampling generalization & G10: Parameter generalization
    samp_rows = []
    param_rows = []
    for seed in SEEDS:
        for row in evaluate_sampling_generalization(seed=seed):
            samp_rows.append({"seed": seed, **row})
        for row in evaluate_parameter_generalization(seed=seed):
            param_rows.append({"seed": seed, **row})
    pd.DataFrame(samp_rows).to_csv(ODE_DIR / "sampling_generalization.csv", index=False)
    pd.DataFrame(param_rows).to_csv(ODE_DIR / "parameter_generalization.csv", index=False)


def run_g11_g12_combined_robustness():
    """G11: Noise + OOD, G12: Missingness + OOD."""
    spec = ALGEBRAIC_OOD_BENCHMARKS["polynomial"]
    noise_rows = []
    for nl in [0.0, 0.05, 0.10, 0.20]:
        for seed in SEEDS:
            ml_res = evaluate_ml_extrapolation(
                spec["func"], spec["train_range"], spec["ood_range"],
                n_train=250, noise_level=nl, seed=seed,
            )
            for mname, metrics in ml_res.items():
                noise_rows.append({"noise_level": nl, "seed": seed, "model": mname, **metrics})

            splits = algebraic_ood_split(
                n_train=250, n_id_test=200, n_ood_test=300,
                train_range=spec["train_range"], ood_range=spec["ood_range"], seed=seed,
            )
            rng = np.random.default_rng(seed)
            X_tr = splits["X_train"]
            y_clean = spec["func"](X_tr.ravel())
            y_tr = y_clean + rng.normal(0.0, nl * np.std(y_clean), len(y_clean))
            eq = _fit_pysr_1d(X_tr, y_tr, seed, f"G11_n{int(nl*100)}", ["square"])
            m = compute_generalization_metrics(
                y_tr, _eval_expr_on_x(eq, X_tr.ravel()),
                spec["func"](splits["X_id_test"].ravel()), _eval_expr_on_x(eq, splits["X_id_test"].ravel()),
                spec["func"](splits["X_ood"].ravel()), _eval_expr_on_x(eq, splits["X_ood"].ravel()),
            )
            noise_rows.append({"noise_level": nl, "seed": seed, "model": "PySR", **m})
    pd.DataFrame(noise_rows).to_csv(COMB_DIR / "noise_ood.csv", index=False)

    miss_rows = []
    for mr in [0.0, 0.10, 0.25, 0.40]:
        for seed in SEEDS:
            ml_res = evaluate_ml_extrapolation(
                spec["func"], spec["train_range"], spec["ood_range"],
                n_train=250, missing_rate=mr, seed=seed,
            )
            for mname, metrics in ml_res.items():
                miss_rows.append({"missing_rate": mr, "seed": seed, "model": mname, **metrics})

            splits = algebraic_ood_split(
                n_train=250, n_id_test=200, n_ood_test=300,
                train_range=spec["train_range"], ood_range=spec["ood_range"], seed=seed,
            )
            rng = np.random.default_rng(seed)
            keep = rng.random(len(splits["X_train"])) >= mr
            X_tr = splits["X_train"][keep]
            y_tr = spec["func"](X_tr.ravel())
            eq = _fit_pysr_1d(X_tr, y_tr, seed, f"G12_m{int(mr*100)}", ["square"])
            m = compute_generalization_metrics(
                y_tr, _eval_expr_on_x(eq, X_tr.ravel()),
                spec["func"](splits["X_id_test"].ravel()), _eval_expr_on_x(eq, splits["X_id_test"].ravel()),
                spec["func"](splits["X_ood"].ravel()), _eval_expr_on_x(eq, splits["X_ood"].ravel()),
            )
            miss_rows.append({"missing_rate": mr, "seed": seed, "model": "PySR", **m})
    pd.DataFrame(miss_rows).to_csv(COMB_DIR / "missingness_ood.csv", index=False)


def main():
    print("Running G01-G04, G14 algebraic extrapolation (5 seeds)...")
    extrap_df, _ = run_g01_to_g04_algebraic_extrapolation()

    print("Running G05, G06, G13 identifiability, efficiency & unseen families...")
    run_g05_g06_g13_identifiability_and_efficiency()

    print("Running G07-G10 ODE generalization...")
    run_g07_to_g10_ode_generalization()

    print("Running G11-G12 combined robustness (noise + OOD, missingness + OOD)...")
    run_g11_g12_combined_robustness()

    print("Generating remaining Phase 18 plots...")
    plot_in_domain_vs_ood(extrap_df, PLOT_DIR / "in_domain_vs_ood.png")
    plot_generalization_gap(extrap_df, PLOT_DIR / "generalization_gap.png")
    trig_pred = pd.read_csv(ALG_PRED_DIR / "trig_predictions.csv")
    plot_extrapolation_error(trig_pred, PLOT_DIR / "extrapolation_error.png")
    print("Phase 18 experiments complete.")


if __name__ == "__main__":
    main()
