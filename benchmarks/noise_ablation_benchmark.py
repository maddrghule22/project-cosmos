"""Repeatable COSMOS benchmark: strict structure + <5% coeff recovery, term P/R, Wilson CI, and regression gate."""

import argparse
import json
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
import sympy as sp

from cosmos.algorithm import COSMOSConfig, cosmos_discover
from cosmos.discovery.pde import PDE_LAWS, sample_pde_law
from cosmos.generators.law_library import ALGEBRAIC_LAWS, ODE_LAWS, sample_algebraic_law, sample_ode_law


NOISE_LEVELS = [0.01, 0.03, 0.05, 0.10]

HEADLINE_ALGEBRAIC = ["L02_quadratic", "L11_kinetic_energy", "L21_hawking_temperature", "L25_quantum_dot_brus"]
HEADLINE_ODE = ["D03_harmonic"]
HEADLINE_PDE = ["P04_burgers"]

# Stratified 36-law suite across tracks, scales (1e-27 to 1e32), and held-out unseen laws
STRATIFIED_ALGEBRAIC = [
    "L01_linear", "L02_quadratic", "L03_cubic", "L04_sine", "L05_damped_wave",
    "L06_exp_decay", "L07_rational", "L08_radical", "L09_logarithm", "L10_mixed",
    "L11_kinetic_energy", "L12_gravitation", "L14_ideal_gas", "L15_ohms_law",
    "L16_pendulum_period", "L18_stefan_boltzmann", "L19_hooke_energy",
    "L21_hawking_temperature", "L22_hawking_luminosity", "L23_schwarzschild_radius",
    "L25_quantum_dot_brus", "L26_casimir_force", "L28_gibbs_thomson_nano",
    "L31_knudsen_diffusion", "L34_tully_fisher",
]
STRATIFIED_ODE = [
    "D01_exp_decay", "D02_exp_growth", "D03_harmonic", "D04_damped", "D05_logistic", "D09_pulsar_spindown",
]
STRATIFIED_PDE = list(PDE_LAWS.keys())


@dataclass(frozen=True)
class HeldOutSpec:
    law_id: str
    equation: str
    variables: List[str]
    domain: Dict[str, Tuple[float, float]]
    unary_operators: List[str]
    func: Callable[[Dict[str, np.ndarray]], np.ndarray]


HELD_OUT_LAWS: Dict[str, HeldOutSpec] = {
    "H01_heldout_poly": HeldOutSpec(
        "H01_heldout_poly", "3.5*x1**2 - 1.2*x2", ["x1", "x2"],
        {"x1": (-3.0, 3.0), "x2": (-3.0, 3.0)}, ["square"],
        lambda d: 3.5 * (d["x1"] ** 2) - 1.2 * d["x2"],
    ),
    "H02_heldout_exp": HeldOutSpec(
        "H02_heldout_exp", "4.2*exp(-0.3*x)", ["x"],
        {"x": (0.0, 5.0)}, ["exp"],
        lambda d: 4.2 * np.exp(-0.3 * d["x"]),
    ),
    "H03_heldout_inv_sq": HeldOutSpec(
        "H03_heldout_inv_sq", "2.5/x**2 + 1.0", ["x"],
        {"x": (1.0, 5.0)}, ["inv", "square"],
        lambda d: 2.5 / (d["x"] ** 2) + 1.0,
    ),
}


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> Tuple[float, float]:
    """95% Wilson score confidence interval for proportion k/n."""
    if n <= 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + (z ** 2) / n
    center = (p + (z ** 2) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z ** 2) / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def _sympify_expr(expr_str: str, variables: List[str]) -> sp.Expr:
    sym_locals: Dict[str, object] = {v: sp.Symbol(v) for v in variables}
    sym_locals["inv"] = lambda z: 1 / z
    sym_locals["square"] = lambda z: z ** 2
    return sp.expand(sp.sympify(expr_str, locals=sym_locals))


def _extract_rational_terms(expr: sp.Expr) -> Dict[sp.Expr, float]:
    """Decompose an expanded SymPy expression into {symbolic_basis: float_coeff}."""
    terms: Dict[sp.Expr, float] = {}
    for term in sp.Add.make_args(expr):
        coeff, rest = term.as_coeff_Mul()
        try:
            c_val = float(coeff.evalf())
        except Exception:
            c_val = 1.0
            rest = term
        terms[rest] = terms.get(rest, 0.0) + c_val
    return {k: v for k, v in terms.items() if abs(v) > 1e-12}


def check_algebraic_recovery(
    true_expr_str: str,
    pred_expr_str: str,
    variables: List[str],
    tol: float = 0.05,
) -> Tuple[bool, float]:
    """Strict algebraic recovery: exact variable + structural term match AND coeff rel error <= 5%."""
    try:
        t_expr = _sympify_expr(true_expr_str, variables)
        p_expr = _sympify_expr(pred_expr_str, variables)
    except Exception:
        return False, float("inf")

    if {s.name for s in p_expr.free_symbols} != set(variables):
        return False, float("inf")

    t_terms = _extract_rational_terms(t_expr)
    p_terms = _extract_rational_terms(p_expr)

    # Filter tiny spurious constant offset (< 5% of typical scale) only if exact structure matches,
    # otherwise require exact term set equality.
    if set(t_terms.keys()) != set(p_terms.keys()):
        return False, float("inf")

    max_err = 0.0
    for basis, t_val in t_terms.items():
        p_val = p_terms[basis]
        rel = abs(p_val - t_val) / max(abs(t_val), 1e-30)
        max_err = max(max_err, rel)
    return (max_err <= tol), float(max_err)


def _parse_diff_terms(eq_str: str) -> Dict[Tuple[str, str], float]:
    """Parse 'dx/dt = a*v + b*x; dv/dt = ...' or 'du/dt = ...' into {(lhs, feature): coeff}."""
    parsed: Dict[Tuple[str, str], float] = {}
    for part in eq_str.split(";"):
        part = part.strip()
        if "=" not in part:
            continue
        lhs, rhs = [s.strip() for s in part.split("=", 1)]
        if rhs == "0":
            continue
        for raw_term in re.split(r"\s+\+\s+", rhs):
            raw_term = raw_term.strip()
            if not raw_term:
                continue
            if "*" in raw_term:
                c_str, feat = raw_term.split("*", 1)
                try:
                    c_val = float(c_str)
                except ValueError:
                    c_val = 1.0
                    feat = raw_term
            else:
                try:
                    c_val = float(raw_term)
                    feat = "1"
                except ValueError:
                    c_val = 1.0
                    feat = raw_term
            feat = feat.replace(" ", "")
            if abs(c_val) > 1e-9:
                parsed[(lhs, feat)] = c_val
    return parsed


def check_diff_recovery(
    true_eq: str,
    pred_eq: str,
    tol: float = 0.05,
) -> Tuple[bool, float, float, float]:
    """Compute term precision, recall, max coeff relative error, and strict recovery (P=R=1 & err<=5%)."""
    t_terms = _parse_diff_terms(true_eq)
    p_terms = _parse_diff_terms(pred_eq)
    if not t_terms or not p_terms:
        return False, 0.0, 0.0, float("inf")

    tp = len(set(t_terms.keys()) & set(p_terms.keys()))
    precision = tp / len(p_terms)
    recall = tp / len(t_terms)

    max_err = 0.0
    for k, t_val in t_terms.items():
        if k not in p_terms:
            max_err = float("inf")
            break
        rel = abs(p_terms[k] - t_val) / max(abs(t_val), 1e-12)
        max_err = max(max_err, rel)

    recovered = (precision == 1.0 and recall == 1.0 and max_err <= tol)
    return recovered, precision, recall, float(max_err)


def _sample_heldout(hid: str, n_samples: int, noise_level: float, seed: int) -> Tuple[pd.DataFrame, HeldOutSpec]:
    spec = HELD_OUT_LAWS[hid]
    rng = np.random.default_rng(seed)
    data = {v: rng.uniform(spec.domain[v][0], spec.domain[v][1], size=n_samples) for v in spec.variables}
    y_clean = np.asarray(spec.func(data), dtype=float)
    sy = max(float(np.std(y_clean)), 1e-8)
    df = pd.DataFrame(data)
    df["dummy_1"] = rng.normal(0.0, 1.0, size=n_samples)
    df["y"] = y_clean + rng.normal(0.0, noise_level * sy, size=n_samples)
    return df, spec


def run_benchmark(
    seeds: List[int],
    noise_levels: List[float],
    alg_laws: List[str],
    heldout_laws: List[str],
    ode_laws: List[str],
    pde_laws: List[str],
    niterations: int = 12,
) -> List[Dict]:
    rows: List[Dict] = []

    for lid in [*alg_laws, *heldout_laws]:
        is_heldout = lid in HELD_OUT_LAWS
        for noise in noise_levels:
            recovered = 0
            errs: List[float] = []
            for seed in seeds:
                if is_heldout:
                    df, spec = _sample_heldout(lid, n_samples=220, noise_level=noise, seed=seed)
                else:
                    df, spec = sample_algebraic_law(lid, n_samples=220, noise_level=noise, n_dummy=1, seed=seed)
                cfg = COSMOSConfig(
                    seeds=[seed],
                    niterations=niterations,
                    populations=3,
                    population_size=20,
                    unary_operators=spec.unary_operators,
                    domain_variable=spec.variables[0],
                    domain_range=spec.domain[spec.variables[0]],
                )
                res = cosmos_discover({"df": df}, track="algebraic", config=cfg)
                if res.selected_candidate_id is None:
                    errs.append(float("inf"))
                    continue
                sel = next(c for c in res.candidates if c.equation_id == res.selected_candidate_id)
                ok, max_err = check_algebraic_recovery(spec.equation, sel.expression, spec.variables)
                errs.append(max_err)
                if ok:
                    recovered += 1
            ci_lo, ci_hi = wilson_ci(recovered, len(seeds))
            finite_errs = [e for e in errs if np.isfinite(e)]
            rows.append({
                "law": lid,
                "track": "heldout" if is_heldout else "algebraic",
                "noise_pct": int(round(noise * 100)),
                "seeds": len(seeds),
                "recovery_rate": recovered / len(seeds),
                "wilson_low": ci_lo,
                "wilson_high": ci_hi,
                "term_precision": None,
                "term_recall": None,
                "median_coeff_err": float(np.median(finite_errs)) if finite_errs else float("inf"),
            })

    for oid in ode_laws:
        for noise in noise_levels:
            recovered = 0
            precs: List[float] = []
            recs: List[float] = []
            errs: List[float] = []
            deg = 3 if oid == "D09_pulsar_spindown" else 2
            for seed in seeds:
                df_o, ospec = sample_ode_law(oid, n_points=250, noise_level=noise, seed=seed)
                res_o = cosmos_discover({"df": df_o}, track="ode", config=COSMOSConfig(ode_degree=deg, ode_threshold=0.1))
                if res_o.selected_candidate_id is None:
                    precs.append(0.0); recs.append(0.0); errs.append(float("inf"))
                    continue
                sel_o = next(c for c in res_o.candidates if c.equation_id == res_o.selected_candidate_id)
                ok, p_val, r_val, max_err = check_diff_recovery(ospec.equation, sel_o.expression)
                precs.append(p_val); recs.append(r_val); errs.append(max_err)
                if ok:
                    recovered += 1
            ci_lo, ci_hi = wilson_ci(recovered, len(seeds))
            finite_errs = [e for e in errs if np.isfinite(e)]
            rows.append({
                "law": oid,
                "track": "ode",
                "noise_pct": int(round(noise * 100)),
                "seeds": len(seeds),
                "recovery_rate": recovered / len(seeds),
                "wilson_low": ci_lo,
                "wilson_high": ci_hi,
                "term_precision": float(np.mean(precs)),
                "term_recall": float(np.mean(recs)),
                "median_coeff_err": float(np.median(finite_errs)) if finite_errs else float("inf"),
            })

    for pid in pde_laws:
        for noise in noise_levels:
            recovered = 0
            precs: List[float] = []
            recs: List[float] = []
            errs: List[float] = []
            for seed in seeds:
                df_p, pspec = sample_pde_law(pid, noise_level=noise, seed=seed)
                res_p = cosmos_discover({"df": df_p}, track="pde", config=COSMOSConfig(ode_threshold=0.05))
                if res_p.selected_candidate_id is None:
                    precs.append(0.0); recs.append(0.0); errs.append(float("inf"))
                    continue
                sel_p = next(c for c in res_p.candidates if c.equation_id == res_p.selected_candidate_id)
                ok, p_val, r_val, max_err = check_diff_recovery(pspec.equation, sel_p.expression)
                precs.append(p_val); recs.append(r_val); errs.append(max_err)
                if ok:
                    recovered += 1
            ci_lo, ci_hi = wilson_ci(recovered, len(seeds))
            finite_errs = [e for e in errs if np.isfinite(e)]
            rows.append({
                "law": pid,
                "track": "pde",
                "noise_pct": int(round(noise * 100)),
                "seeds": len(seeds),
                "recovery_rate": recovered / len(seeds),
                "wilson_low": ci_lo,
                "wilson_high": ci_hi,
                "term_precision": float(np.mean(precs)),
                "term_recall": float(np.mean(recs)),
                "median_coeff_err": float(np.median(finite_errs)) if finite_errs else float("inf"),
            })

    return rows


def check_regression(rows: List[Dict], baseline_path: Path, max_drop: float) -> List[str]:
    baseline_rows = json.loads(baseline_path.read_text(encoding="utf-8"))
    base_map = {(r["law"], r["noise_pct"]): r["recovery_rate"] for r in baseline_rows}
    failures: List[str] = []
    for r in rows:
        key = (r["law"], r["noise_pct"])
        if key in base_map:
            drop = base_map[key] - r["recovery_rate"]
            if drop > max_drop + 1e-9:
                failures.append(
                    f"REGRESSION {key}: recovery {r['recovery_rate']*100:.1f}% dropped "
                    f"{drop*100:.1f}pp below baseline {base_map[key]*100:.1f}% (limit {max_drop*100:.1f}pp)"
                )
    return failures


def main() -> None:
    parser = argparse.ArgumentParser(description="COSMOS strict recovery benchmark")
    parser.add_argument("--seeds", type=int, default=30, help="Seeds per law/noise cell (default 30)")
    parser.add_argument("--suite", choices=["headline", "stratified", "ci"], default="headline")
    parser.add_argument("--noise", type=float, nargs="+", default=NOISE_LEVELS)
    parser.add_argument("--output", type=str, default="")
    parser.add_argument("--check-baseline", type=str, default="")
    parser.add_argument("--max-drop", type=float, default=0.10, help="Max allowed recovery drop (default 0.10 = 10pp)")
    args = parser.parse_args()

    if args.suite == "ci":
        alg, held, ode, pde = ["L21_hawking_temperature", "L25_quantum_dot_brus"], ["H01_heldout_poly"], HEADLINE_ODE, HEADLINE_PDE
    elif args.suite == "stratified":
        alg, held, ode, pde = STRATIFIED_ALGEBRAIC, list(HELD_OUT_LAWS.keys()), STRATIFIED_ODE, STRATIFIED_PDE
    else:
        alg, held, ode, pde = HEADLINE_ALGEBRAIC, [], HEADLINE_ODE, HEADLINE_PDE

    rows = run_benchmark(
        seeds=list(range(args.seeds)),
        noise_levels=args.noise,
        alg_laws=alg,
        heldout_laws=held,
        ode_laws=ode,
        pde_laws=pde,
    )

    print(f"{'Law':26s} | {'Track':9s} | {'Noise':5s} | {'Recovery (95% Wilson CI)':26s} | {'Term P/R':11s} | {'Med Coeff Err':13s}")
    print("-" * 105)
    for r in rows:
        pr = f"{r['term_precision']:.2f}/{r['term_recall']:.2f}" if r["term_precision"] is not None else "   N/A     "
        ce = f"{r['median_coeff_err']*100:5.2f}%" if np.isfinite(r["median_coeff_err"]) else "  inf "
        print(
            f"{r['law']:26s} | {r['track']:9s} | {r['noise_pct']:4d}% | "
            f"{r['recovery_rate']*100:5.1f}% [{r['wilson_low']*100:5.1f}%, {r['wilson_high']*100:5.1f}%] | "
            f"{pr:11s} | {ce:>13s}"
        )

    if args.output:
        Path(args.output).write_text(json.dumps(rows, indent=2), encoding="utf-8")

    if args.check_baseline:
        failures = check_regression(rows, Path(args.check_baseline), args.max_drop)
        if failures:
            print("\n".join(failures), file=sys.stderr)
            sys.exit(1)
        print(f"\nRegression gate PASSED (all cells within -{args.max_drop*100:.1f}pp of {args.check_baseline}).")


if __name__ == "__main__":
    main()
