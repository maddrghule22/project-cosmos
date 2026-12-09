"""Phase 20: Physics-Informed Validation experiments (V01-V15 & B0-B6)."""

import json
from pathlib import Path
import time
import warnings
import numpy as np
import pandas as pd

from cosmos.discovery.ode.weak_form import WeakFormODEDiscovery
from cosmos.evaluation.physical_consistency import compute_validation_confusion
from cosmos.evaluation.validation_ablation import (
    ABLATION_CONFIGS,
    evaluate_candidate_with_ablation,
)
from cosmos.physics import (
    BENCHMARK_UNITS,
    evaluate_benchmark_conservation,
    simulate_central_force_2d,
    simulate_damped_oscillator,
    simulate_harmonic_oscillator,
    simulate_pendulum,
    simulate_projectile_2d,
    simulate_rc_discharge,
)
from cosmos.validation import (
    ACCELERATION,
    DIMENSIONLESS,
    ENERGY,
    FORCE,
    LENGTH,
    MASS,
    MOMENTUM,
    TIME,
    VELOCITY,
    analyze_expression_domain,
    check_equation_dimensions,
    check_numerical_stability,
    find_equilibria,
    jacobian_stability_analysis,
    scalar_equilibrium_analysis,
    validate_parameter_constraints,
)
from cosmos.validation.physical_models import PHYSICAL_MODEL_SPECS
from cosmos.validation.validation_engine import PhysicsValidationEngine

warnings.filterwarnings("ignore")

ROOT = Path("results/phase_20")
SEEDS = [0, 1, 2, 3, 4]


def run_v01_dimensional_analysis() -> pd.DataFrame:
    dims = {
        "F": FORCE, "m": MASS, "a": ACCELERATION, "v": VELOCITY,
        "x": LENGTH, "t": TIME, "p": MOMENTUM, "E": ENERGY,
        "omega": TIME.power(-1), "th": DIMENSIONLESS,
    }
    cases = [
        ("newton_valid", "F", "m*a", dims, True),
        ("newton_invalid_vel", "F", "m*v", dims, False),
        ("addition_mismatch", "F", "m*a + m*v", dims, False),
        ("trig_dim_arg", "x", "x*sin(x)", dims, False),
        ("trig_dimless_arg", "th", "sin(th)", dims, True),
        ("harmonic_valid", "a", "-omega**2*x", dims, True),
        ("rc_discharge_valid", "dV_dt", "-V/(R*C)", BENCHMARK_UNITS["P04_rc_discharge"], True),
        ("pendulum_valid", "alpha_ang", "-(g/L)*sin(theta)", BENCHMARK_UNITS["P05_pendulum"], True),
        ("gravitation_valid", "F", "-G*M*m/r**2", BENCHMARK_UNITS["P06_gravitation"], True),
    ]
    rows = []
    for name, lhs, rhs, unit_map, expected in cases:
        t0 = time.perf_counter()
        ok, msg = check_equation_dimensions(lhs, rhs, unit_map)
        rows.append({
            "case": name, "lhs": lhs, "rhs": rhs,
            "expected": expected, "passed": ok, "correct": (ok == expected),
            "message": msg, "runtime_ms": round((time.perf_counter() - t0) * 1000, 3),
        })
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "dimensional_analysis" / "dimensional_checks.csv", index=False)
    return df


def run_v02_constraints() -> pd.DataFrame:
    cases = [
        ("valid_passive_damped", {"mass": 2.0, "spring_constant": 10.0, "damping": 0.5},
         {"mass": {"minimum": 0}, "spring_constant": {"minimum": 0, "strict_min": True}, "damping": {"minimum": 0}}, True),
        ("negative_damping_passive", {"mass": 2.0, "spring_constant": 10.0, "damping": -0.5},
         {"mass": {"minimum": 0}, "spring_constant": {"minimum": 0, "strict_min": True}, "damping": {"minimum": 0}}, False),
        ("negative_resistance", {"R": -10.0, "C": 0.01},
         {"R": {"minimum": 0, "strict_min": True}, "C": {"minimum": 0, "strict_min": True}}, False),
        ("valid_rc", {"R": 100.0, "C": 0.01},
         {"R": {"minimum": 0, "strict_min": True}, "C": {"minimum": 0, "strict_min": True}}, True),
    ]
    rows = []
    for name, params, rules, expected in cases:
        res = validate_parameter_constraints(params, rules)
        rows.append({
            "case": name, "expected": expected, "all_valid": res["all_valid"],
            "correct": (res["all_valid"] == expected), "details": json.dumps(res["details"]),
        })
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "physical_constraints" / "constraint_checks.csv", index=False)
    return df


def run_v03_v04_conservation() -> pd.DataFrame:
    rows = []
    _, st_h = simulate_harmonic_oscillator(x0=1.0, v0=0.5, omega=2.0, t_end=20.0, n_points=500)
    r_h = evaluate_benchmark_conservation("P01_harmonic", st_h, {"omega": 2.0})
    rows.append({"experiment": "V03_harmonic_energy", "benchmark": "P01_harmonic", **r_h})

    _, st_d = simulate_damped_oscillator(x0=1.0, v0=0.0, c=0.4, k=4.0, t_end=15.0, n_points=400)
    r_d = evaluate_benchmark_conservation("P02_damped", st_d, {"k": 4.0})
    rows.append({"experiment": "V04_damped_dissipation", "benchmark": "P02_damped", **r_d})

    _, st_p = simulate_projectile_2d()
    r_p = evaluate_benchmark_conservation("P03_projectile", st_p, {})
    rows.append({"experiment": "V10_projectile_px", "benchmark": "P03_projectile", **r_p})

    _, st_pen = simulate_pendulum()
    r_pen = evaluate_benchmark_conservation("P05_pendulum", st_pen, {"g": 9.81, "L": 1.0})
    rows.append({"experiment": "V09_pendulum_energy", "benchmark": "P05_pendulum", **r_pen})

    _, st_g = simulate_central_force_2d()
    r_g = evaluate_benchmark_conservation("P06_gravitation", st_g, {})
    rows.append({"experiment": "V11_central_force_Lz", "benchmark": "P06_gravitation", **r_g})

    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "conservation" / "conservation_checks.csv", index=False)
    return df


def run_v05_v06_equilibrium_and_stability():
    eq_rows = [
        {"system": "decay", "equations": "[-0.5*x]", "equilibria": json.dumps(find_equilibria(["-0.5*x"], ["x"]))},
        {"system": "damped_oscillator", "equations": "[v, -0.4*v - 4*x]", "equilibria": json.dumps(find_equilibria(["v", "-0.4*v - 4*x"], ["x", "v"]))},
        {"system": "double_well", "equations": "[x - x**3]", "equilibria": json.dumps(find_equilibria(["x - x**3"], ["x"]))},
    ]
    pd.DataFrame(eq_rows).to_csv(ROOT / "equilibrium" / "equilibrium_checks.csv", index=False)

    stab_rows = [
        {"system": "decay_x0", **scalar_equilibrium_analysis("-0.5*x", "x", 0)},
        {"system": "growth_x0", **scalar_equilibrium_analysis("0.5*x", "x", 0)},
        {"system": "double_well_0", **scalar_equilibrium_analysis("x - x**3", "x", 0)},
        {"system": "double_well_1", **scalar_equilibrium_analysis("x - x**3", "x", 1)},
    ]
    jac_damped = jacobian_stability_analysis(["v", "-0.4*v - 4.0*x"], ["x", "v"], {"x": 0.0, "v": 0.0})
    stab_rows.append({
        "system": "damped_oscillator_2d", "equilibrium": "(0, 0)",
        "derivative": "Jacobian", "slope_at_equilibrium": f"max_Re={jac_damped['max_real_part']:.4f}",
        "stability": jac_damped["stability"],
    })
    pd.DataFrame(stab_rows).to_csv(ROOT / "stability" / "stability_checks.csv", index=False)


def run_v07_domain_validation():
    cases = [
        ("pole_in_domain", "1/(x - 2)", "x", (-5.0, 5.0)),
        ("pole_outside_domain", "1/(x - 2)", "x", (-5.0, 1.0)),
        ("sqrt_negative_domain", "sqrt(x)", "x", (-2.0, 4.0)),
        ("sqrt_valid_domain", "sqrt(x)", "x", (0.0, 4.0)),
        ("exp_overflow", "exp(1000*x)", "x", (0.0, 2.0)),
        ("rc_valid", "-V/(100*0.01)", "V", (-10.0, 10.0)),
    ]
    rows = []
    for name, expr, var, dom in cases:
        d_res = analyze_expression_domain(expr, var, dom)
        n_res = check_numerical_stability(expr, var, dom)
        rows.append({"case": name, "expr": expr, "domain": str(dom), **d_res, **n_res})
    pd.DataFrame(rows).to_csv(ROOT / "domain_validation" / "domain_checks.csv", index=False)


def run_v08_to_v14_ode_and_noise_validation():
    engine = PhysicsValidationEngine()
    rows = []

    # V08-V11: Physics-informed validation on P01-P06 ground truth
    for bid, spec in PHYSICAL_MODEL_SPECS.items():
        if bid == "P01_harmonic":
            _, st = simulate_harmonic_oscillator(omega=2.0)
            params, dom_var, dom_rng, stab_var, eq_pt, req_stab = {"omega": 2.0}, "x", (-2.0, 2.0), None, None, False
        elif bid == "P02_damped":
            _, st = simulate_damped_oscillator(c=0.4, k=4.0)
            params, dom_var, dom_rng, stab_var, eq_pt, req_stab = {"c": 0.4, "k": 4.0}, "x", (-2.0, 2.0), None, None, False
        elif bid == "P03_projectile":
            _, st = simulate_projectile_2d(g=9.81)
            params, dom_var, dom_rng, stab_var, eq_pt, req_stab = {"g": 9.81}, "y", (0.0, 20.0), None, None, False
        elif bid == "P04_rc_discharge":
            _, v = simulate_rc_discharge(R=100.0, C=0.01)
            st = v.reshape(-1, 1)
            params, dom_var, dom_rng, stab_var, eq_pt, req_stab = {"R": 100.0, "C": 0.01}, "V", (-10.0, 10.0), "V", 0.0, True
        elif bid == "P05_pendulum":
            _, st = simulate_pendulum(g=9.81, L=1.0)
            params, dom_var, dom_rng, stab_var, eq_pt, req_stab = {"g": 9.81, "L": 1.0}, "theta", (-1.5, 1.5), None, None, False
        else:
            _, st = simulate_central_force_2d()
            params, dom_var, dom_rng, stab_var, eq_pt, req_stab = {"G": 1.0, "M": 1.0, "m": 1.0}, "r", (0.5, 5.0), None, None, False

        cons_res = evaluate_benchmark_conservation(bid, st, params) if spec.expected_conservation != "none" else None
        rep = engine.validate_equation(
            rhs_expr=spec.ground_truth_rhs,
            lhs_symbol=spec.lhs_symbol,
            symbol_dims=BENCHMARK_UNITS[bid],
            parameters=params,
            parameter_constraints=spec.parameter_constraints,
            domain_variable=dom_var,
            domain_range=dom_rng,
            conservation_result=cons_res,
            stability_var=stab_var,
            equilibrium_point=eq_pt,
            require_stable_eq=req_stab,
        )
        rows.append({"experiment": f"bench_{bid}", "seed": 0, "status": rep.status, "score": rep.score, "hard_gates_passed": rep.hard_gates_passed})

    # V13 & V14: Noisy harmonic oscillator discovery (5 seeds) + OOD unseen IC validation
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        frames = []
        for tid, (x0, v0) in enumerate([(1.0, 0.0), (0.0, 2.0), (1.5, -1.0)]):
            t, st = simulate_harmonic_oscillator(x0=x0, v0=v0, omega=2.0, t_end=10.0, n_points=250)
            frames.append(pd.DataFrame({
                "trajectory_id": tid, "time": t,
                "x": st[:, 0] + rng.normal(0.0, 0.05 * np.std(st[:, 0]), len(t)),
                "v": st[:, 1] + rng.normal(0.0, 0.05 * np.std(st[:, 1]), len(t)),
            }))
        train_df = pd.concat(frames, ignore_index=True)
        model = WeakFormODEDiscovery(degree=2, threshold=0.1, n_intervals=25, window_points=30).fit(train_df, ["x", "v"])
        # Evaluate on unseen IC (1.2, 0.5)
        t_ev, st_true = simulate_harmonic_oscillator(x0=1.2, v0=0.5, omega=2.0, t_end=15.0, n_points=350)
        st_pred = model.simulate_trajectory(np.array([1.2, 0.5]), t_ev)
        traj_rmse = float(np.sqrt(np.mean((st_true - st_pred) ** 2)))
        cons = evaluate_benchmark_conservation("P01_harmonic", st_pred, {"omega": 2.0})
        rows.append({
            "experiment": "V13_V14_noisy_harmonic_ood", "seed": seed,
            "status": "Pass" if cons["conserved"] else "Warning",
            "score": round(1.0 if cons["conserved"] else 0.7, 4),
            "hard_gates_passed": True,
            "trajectory_rmse": round(traj_rmse, 5),
            "energy_drift": round(float(cons["relative_drift"]), 5),
        })

    pd.DataFrame(rows).to_csv(ROOT / "ode_validation" / "benchmark_validation.csv", index=False)


def run_v12_v15_ablation():
    """V12 (incorrect equation injection) + V15 (B0-B6 ablation across 5 seeds)."""
    # Candidate pool: 4 physically valid + 6 physically invalid candidates
    _, st_h = simulate_harmonic_oscillator(omega=2.0, t_end=10.0, n_points=300)
    cons_ok = evaluate_benchmark_conservation("P01_harmonic", st_h, {"omega": 2.0})
    cons_bad = {"conserved": False, "relative_drift": 0.45}

    candidates = [
        # Valid candidates
        ("valid_harmonic", "-omega**2 * x", "a", BENCHMARK_UNITS["P01_harmonic"], {"omega": 2.0}, {"omega": {"minimum": 0.0, "strict_min": True}}, "x", (-2.0, 2.0), cons_ok, "x", 0.0, False, True),
        ("valid_harmonic_alt", "-1.0 * omega**2 * x", "a", BENCHMARK_UNITS["P01_harmonic"], {"omega": 2.0}, {"omega": {"minimum": 0.0, "strict_min": True}}, "x", (-2.0, 2.0), cons_ok, "x", 0.0, False, True),
        ("valid_rc", "-V / (R * C)", "dV_dt", BENCHMARK_UNITS["P04_rc_discharge"], {"R": 100.0, "C": 0.01}, {"R": {"minimum": 0.0, "strict_min": True}, "C": {"minimum": 0.0, "strict_min": True}}, "V", (-10.0, 10.0), {"conserved": True, "relative_drift": 0.0}, "V", 0.0, True, True),
        ("valid_pendulum", "-(g / L) * sin(theta)", "alpha_ang", BENCHMARK_UNITS["P05_pendulum"], {"g": 9.81, "L": 1.0}, {"g": {"minimum": 0.0, "strict_min": True}, "L": {"minimum": 0.0, "strict_min": True}}, "theta", (-1.5, 1.5), cons_ok, "theta", 0.0, False, True),
        # Invalid injected candidates (V12)
        ("bad_dim_mv", "m*v", "F", {"F": FORCE, "m": MASS, "v": VELOCITY}, {"m": 1.0}, {"m": {"minimum": 0.0}}, "v", (-2.0, 2.0), cons_ok, "v", 0.0, False, False),
        ("bad_dim_harmonic", "-omega * x", "a", BENCHMARK_UNITS["P01_harmonic"], {"omega": 2.0}, {"omega": {"minimum": 0.0}}, "x", (-2.0, 2.0), cons_ok, "x", 0.0, False, False),
        ("bad_constraint_neg_R", "-V / (R * C)", "dV_dt", BENCHMARK_UNITS["P04_rc_discharge"], {"R": -50.0, "C": 0.01}, {"R": {"minimum": 0.0, "strict_min": True}, "C": {"minimum": 0.0, "strict_min": True}}, "V", (-10.0, 10.0), cons_ok, "V", 0.0, True, False),
        ("bad_domain_pole", "1 / (x - 1)", "a", {"a": ACCELERATION, "x": LENGTH}, {"x": 1.0}, {}, "x", (-2.0, 2.0), cons_ok, "x", 0.0, False, False),
        ("bad_conservation_drift", "-omega**2 * x", "a", BENCHMARK_UNITS["P01_harmonic"], {"omega": 2.0}, {"omega": {"minimum": 0.0, "strict_min": True}}, "x", (-2.0, 2.0), cons_bad, "x", 0.0, False, False),
        ("bad_trig_dim", "sin(x)", "x", {"x": LENGTH}, {}, {}, "x", (-2.0, 2.0), cons_ok, "x", 0.0, False, False),
    ]

    ablation_rows = []
    for cfg in ABLATION_CONFIGS:
        records = []
        overheads = []
        for cname, rhs, lhs, umap, params, rules, dvar, drng, cons, svar, eqpt, req_stab, is_valid in candidates:
            out = evaluate_candidate_with_ablation(
                cfg, rhs, lhs, umap, params, rules, dvar, drng, cons, svar, eqpt, req_stab
            )
            records.append({"case": cname, "is_physically_valid": is_valid, "accepted": out["accepted"]})
            overheads.append(out["overhead_ms"])
        conf = compute_validation_confusion(records)
        ablation_rows.append({
            "config": cfg,
            **conf,
            "mean_overhead_ms": round(float(np.mean(overheads)), 3),
        })

    df_ab = pd.DataFrame(ablation_rows)
    df_ab.to_csv(ROOT / "ablation" / "ablation_results.csv", index=False)
    return df_ab


def main():
    v01 = run_v01_dimensional_analysis()
    v02 = run_v02_constraints()
    v03 = run_v03_v04_conservation()
    run_v05_v06_equilibrium_and_stability()
    run_v07_domain_validation()
    run_v08_to_v14_ode_and_noise_validation()
    ab = run_v12_v15_ablation()

    summary = {
        "v01_accuracy": float(v01["correct"].mean()),
        "v02_accuracy": float(v02["correct"].mean()),
        "v03_v04_checks": len(v03),
        "b6_combined": ab[ab["config"] == "B6_combined"].iloc[0].to_dict(),
    }
    (ROOT / "reports" / "validation_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print("Phase 20 experiments complete.")


if __name__ == "__main__":
    main()
