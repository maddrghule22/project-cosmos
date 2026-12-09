"""Phase 21: COSMOS Discovery Algorithm baseline comparison (B0-B5 vs C0)."""

import json
from pathlib import Path
import time
import warnings
import numpy as np
import pandas as pd

from cosmos.algorithm import COSMOSConfig, cosmos_discover, format_report_markdown
from cosmos.physics import simulate_harmonic_oscillator
from cosmos.validation import ACCELERATION, LENGTH, TIME

warnings.filterwarnings("ignore")

ROOT = Path("results/phase_21")
ROOT.mkdir(parents=True, exist_ok=True)
SEEDS = [0, 1, 2, 3, 4]


def _make_track_a_dataset(seed: int, noise_level: float = 0.05):
    rng = np.random.default_rng(seed)
    x = rng.uniform(-3.0, 3.0, size=250)
    d1 = rng.normal(0.0, 1.0, size=250)
    d2 = rng.normal(0.0, 1.0, size=250)
    y_clean = 2.0 * x**2 + 3.0 * x + 1.0
    y = y_clean + rng.normal(0.0, noise_level * np.std(y_clean), size=250)
    df = pd.DataFrame({"x": x, "dummy_1": d1, "dummy_2": d2, "y": y})

    x_ood = rng.uniform(5.0, 8.0, size=150)
    ood_df = pd.DataFrame({
        "x": x_ood,
        "dummy_1": rng.normal(0.0, 1.0, size=150),
        "dummy_2": rng.normal(0.0, 1.0, size=150),
        "y": 2.0 * x_ood**2 + 3.0 * x_ood + 1.0,
    })
    return {"df": df, "ood_df": ood_df}


def _make_track_b_dataset(seed: int, noise_level: float = 0.05):
    rng = np.random.default_rng(seed)
    frames = []
    for tid, (x0, v0) in enumerate([(1.0, 0.0), (0.0, 2.0), (1.5, -1.0)]):
        t, st = simulate_harmonic_oscillator(x0=x0, v0=v0, omega=2.0, t_end=10.0, n_points=250)
        frames.append(pd.DataFrame({
            "trajectory_id": tid,
            "time": t,
            "x": st[:, 0] + rng.normal(0.0, noise_level * np.std(st[:, 0]), len(t)),
            "v": st[:, 1] + rng.normal(0.0, noise_level * np.std(st[:, 1]), len(t)),
        }))
    df = pd.concat(frames, ignore_index=True)

    t_ood, st_ood = simulate_harmonic_oscillator(x0=1.2, v0=0.5, omega=2.0, t_end=12.0, n_points=250)
    ood_df = pd.DataFrame({"trajectory_id": 99, "time": t_ood, "x": st_ood[:, 0], "v": st_ood[:, 1]})
    return {"df": df, "ood_df": ood_df}


def run_track_a_comparison():
    configs = {
        "B0_baseline": dict(
            use_variable_screening=False, use_complexity_selection=False,
            use_uncertainty_estimation=False, use_physics_validation=False,
        ),
        "B1_var_screen": dict(
            use_variable_screening=True, use_complexity_selection=False,
            use_uncertainty_estimation=False, use_physics_validation=False,
        ),
        "B2_complexity": dict(
            use_variable_screening=False, use_complexity_selection=True,
            use_uncertainty_estimation=False, use_physics_validation=False,
        ),
        "C0_full_cosmos": dict(
            use_variable_screening=True, use_complexity_selection=True,
            use_uncertainty_estimation=True, use_physics_validation=True,
        ),
    }

    rows = []
    sample_md = None
    for mname, flags in configs.items():
        for seed in SEEDS:
            ds = _make_track_a_dataset(seed=seed, noise_level=0.05)
            t0 = time.perf_counter()
            cfg = COSMOSConfig(
                seeds=[seed, seed + 10] if mname == "C0_full_cosmos" else [seed],
                niterations=20,
                populations=4,
                population_size=24,
                unary_operators=["square"],
                ground_truth="2*x**2 + 3*x + 1",
                domain_variable="x",
                domain_range=(-3.0, 3.0),
                **flags,
            )
            res = cosmos_discover(ds, track="algebraic", config=cfg)
            elapsed = time.perf_counter() - t0

            cand = next(c for c in res.candidates if c.equation_id == res.selected_candidate_id)
            ev = next(e for e in res.evaluations if e.equation_id == res.selected_candidate_id)
            sel_vars = set(res.experiment_metadata["variable_report"]["selected"])
            tp = 1 if "x" in sel_vars else 0
            fp = len(sel_vars - {"x"})
            var_f1 = (2 * tp) / (2 * tp + fp + (1 - tp))

            rows.append({
                "method": mname,
                "seed": seed,
                "selected_expression": cand.expression,
                "complexity": cand.complexity,
                "validation_rmse": ev.validation_rmse,
                "test_rmse": ev.test_rmse,
                "ood_rmse": ev.ood_rmse,
                "structural_score": ev.structural_score,
                "variable_f1": round(var_f1, 4),
                "stability_score": ev.stability_score,
                "physical_status": ev.physical_status,
                "runtime_sec": round(elapsed, 3),
            })
            if mname == "C0_full_cosmos" and seed == 0:
                sample_md = format_report_markdown(res)
                (ROOT / "sample_report.md").write_text(sample_md, encoding="utf-8")

    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "track_a_comparison.csv", index=False)
    return df


def run_track_b_comparison():
    rows = []
    for mname, flags in [
        ("B0_baseline", dict(use_complexity_selection=False, use_physics_validation=False)),
        ("C0_full_cosmos", dict(use_complexity_selection=True, use_physics_validation=True)),
    ]:
        for seed in SEEDS:
            ds = _make_track_b_dataset(seed=seed, noise_level=0.05)
            t0 = time.perf_counter()
            cfg = COSMOSConfig(
                ode_degree=2,
                ode_threshold=0.1,
                parameters={"omega": 2.0},
                use_variable_screening=False,
                use_uncertainty_estimation=True,
                **flags,
            )
            res = cosmos_discover(ds, track="ode", config=cfg)
            elapsed = time.perf_counter() - t0
            cand = next(c for c in res.candidates if c.equation_id == res.selected_candidate_id)
            ev = next(e for e in res.evaluations if e.equation_id == res.selected_candidate_id)
            rows.append({
                "method": mname,
                "seed": seed,
                "selected_expression": cand.expression,
                "complexity": cand.complexity,
                "validation_rmse": ev.validation_rmse,
                "ood_rmse": ev.ood_rmse,
                "physical_status": ev.physical_status,
                "runtime_sec": round(elapsed, 3),
            })
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "track_b_comparison.csv", index=False)
    return df


def main():
    print("Running Track A (Algebraic) baseline comparison...")
    df_a = run_track_a_comparison()
    print("Running Track B (ODE) baseline comparison...")
    df_b = run_track_b_comparison()

    summary = {
        "track_a_medians": df_a.groupby("method")[
            ["complexity", "test_rmse", "ood_rmse", "structural_score", "variable_f1", "runtime_sec"]
        ].median().round(4).to_dict(orient="index"),
        "track_b_medians": df_b.groupby("method")[
            ["complexity", "validation_rmse", "ood_rmse", "runtime_sec"]
        ].median().round(4).to_dict(orient="index"),
    }
    (ROOT / "comparison_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("Phase 21 baseline comparisons complete.")


if __name__ == "__main__":
    main()
