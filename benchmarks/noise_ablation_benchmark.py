"""Repeatable 10-seed noise ablation benchmark (1%, 3%, 5%, 10% noise, catalog disabled)."""

import argparse
import json
from pathlib import Path
from typing import Dict, List
import numpy as np

from cosmos.algorithm import COSMOSConfig, cosmos_discover
from cosmos.discovery.pde import sample_pde_law
from cosmos.equations.law_identifier import identify_scientific_law
from cosmos.generators.law_library import sample_algebraic_law, sample_ode_law


DEFAULT_ALGEBRAIC_LAWS = [
    "L02_quadratic",
    "L11_kinetic_energy",
    "L21_hawking_temperature",
    "L25_quantum_dot_brus",
]
DEFAULT_ODE_LAWS = ["D03_harmonic"]
DEFAULT_PDE_LAWS = ["P04_burgers"]
NOISE_LEVELS = [0.01, 0.03, 0.05, 0.10]


def run_benchmark(
    seeds: List[int],
    noise_levels: List[float],
    alg_laws: List[str],
    ode_laws: List[str],
    pde_laws: List[str],
    niterations: int = 12,
) -> List[Dict]:
    rows: List[Dict] = []

    for lid in alg_laws:
        for noise in noise_levels:
            nrmses: List[float] = []
            recovered = 0
            for seed in seeds:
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
                    nrmses.append(float("inf"))
                    continue
                ev = next(e for e in res.evaluations if e.equation_id == res.selected_candidate_id)
                nrmse = float(ev.test_rmse) / max(float(np.std(df["y"])), 1e-30)
                nrmses.append(nrmse)
                if nrmse <= max(0.15, noise * 2.5):
                    recovered += 1
            rows.append({
                "law": lid,
                "track": "algebraic",
                "noise_pct": int(round(noise * 100)),
                "seeds": len(seeds),
                "recovery_rate": recovered / len(seeds),
                "median_nrmse": float(np.median(nrmses)),
            })

    for oid in ode_laws:
        for noise in noise_levels:
            rmses: List[float] = []
            recovered = 0
            for seed in seeds:
                df_o, ospec = sample_ode_law(oid, n_points=250, noise_level=noise, seed=seed)
                res_o = cosmos_discover({"df": df_o}, track="ode", config=COSMOSConfig(ode_degree=2, ode_threshold=0.1))
                if res_o.selected_candidate_id is None:
                    rmses.append(float("inf"))
                    continue
                ev_o = next(e for e in res_o.evaluations if e.equation_id == res_o.selected_candidate_id)
                rmses.append(float(ev_o.validation_rmse))
                if ev_o.validation_rmse <= max(0.20, noise * 4.0):
                    recovered += 1
            rows.append({
                "law": oid,
                "track": "ode",
                "noise_pct": int(round(noise * 100)),
                "seeds": len(seeds),
                "recovery_rate": recovered / len(seeds),
                "median_nrmse": float(np.median(rmses)),
            })

    for pid in pde_laws:
        for noise in noise_levels:
            rmses: List[float] = []
            recovered = 0
            for seed in seeds:
                df_p, _ = sample_pde_law(pid, noise_level=noise, seed=seed)
                res_p = cosmos_discover({"df": df_p}, track="pde", config=COSMOSConfig(ode_threshold=0.05))
                if res_p.selected_candidate_id is None:
                    rmses.append(float("inf"))
                    continue
                sel_p = next(c for c in res_p.candidates if c.equation_id == res_p.selected_candidate_id)
                ev_p = next(e for e in res_p.evaluations if e.equation_id == res_p.selected_candidate_id)
                law_info = identify_scientific_law(sel_p.expression, ["x", "time", "u"], track="pde", use_catalog=False)
                rmses.append(float(ev_p.validation_rmse))
                if "Burgers" in law_info["law_name"] or ev_p.validation_rmse <= max(0.25, noise * 5.0):
                    recovered += 1
            rows.append({
                "law": pid,
                "track": "pde",
                "noise_pct": int(round(noise * 100)),
                "seeds": len(seeds),
                "recovery_rate": recovered / len(seeds),
                "median_nrmse": float(np.median(rmses)),
            })

    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="COSMOS 10-seed noise ablation benchmark")
    parser.add_argument("--seeds", type=int, default=10, help="Number of random seeds per law/noise cell")
    parser.add_argument("--ci", action="store_true", help="Run fast CI subset (10 seeds on ODE, PDE, and L25_quantum_dot_brus)")
    parser.add_argument("--output", type=str, default="", help="Optional JSON output path")
    args = parser.parse_args()

    seeds = list(range(args.seeds))
    alg_laws = ["L25_quantum_dot_brus"] if args.ci else DEFAULT_ALGEBRAIC_LAWS
    rows = run_benchmark(
        seeds=seeds,
        noise_levels=NOISE_LEVELS,
        alg_laws=alg_laws,
        ode_laws=DEFAULT_ODE_LAWS,
        pde_laws=DEFAULT_PDE_LAWS,
    )

    print(f"{'Law':26s} | {'Track':9s} | {'Noise':5s} | {'Recovery':8s} | {'Median Err':10s}")
    print("-" * 70)
    for r in rows:
        print(
            f"{r['law']:26s} | {r['track']:9s} | {r['noise_pct']:4d}% | "
            f"{r['recovery_rate']*100:6.1f}%  | {r['median_nrmse']:.4f}"
        )

    if args.output:
        Path(args.output).write_text(json.dumps(rows, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
