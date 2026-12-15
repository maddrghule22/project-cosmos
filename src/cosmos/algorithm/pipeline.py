"""Nine-stage unified COSMOS discovery pipeline for Track A (Algebraic) and Track B (ODE)."""

from pathlib import Path
from typing import Any, Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.feature_selection import mutual_info_regression
from sklearn.model_selection import train_test_split
import sympy as sp

from cosmos.discovery.algebraic.pysr_engine import COSMOSPySREngine
from cosmos.discovery.ode.weak_form import WeakFormODEDiscovery
from cosmos.discovery.pde.sparse_pde import SparsePDEDiscovery
from cosmos.equations.complexity import analyze_complexity
from cosmos.evaluation.structure import evaluate_structural_recovery
from cosmos.validation.conservation import check_conservation, oscillator_energy
from cosmos.validation.validation_engine import PhysicsValidationEngine

from .candidate_selection import select_best_candidate
from .cosmos_discovery import COSMOSConfig, CandidateEvaluation, DiscoveryResult, EquationCandidate
from .reliability import compute_multi_seed_stability
from .report import build_discovery_report


def _validate_dataset(dataset: Dict[str, Any], track: str) -> None:
    if track not in ("algebraic", "ode", "pde"):
        raise ValueError(f"Unsupported discovery track: {track}")
    if "df" not in dataset or not isinstance(dataset["df"], pd.DataFrame):
        raise ValueError("dataset must contain a pandas DataFrame under 'df'")
    if dataset["df"].empty:
        raise ValueError("dataset['df'] must not be empty")
    if track == "algebraic" and "y" not in dataset["df"].columns:
        raise ValueError("Algebraic dataset must contain target column 'y'")
    if track == "ode":
        for col in ("trajectory_id", "time"):
            if col not in dataset["df"].columns:
                raise ValueError(f"ODE dataset must contain column '{col}'")
    if track == "pde":
        for col in ("time", "x", "u"):
            if col not in dataset["df"].columns:
                raise ValueError(f"PDE dataset must contain column '{col}'")


def _analyze_variables_algebraic(
    X_train: np.ndarray,
    y_train: np.ndarray,
    feature_names: List[str],
    threshold: float,
) -> Dict[str, Any]:
    """Screen relevant vs irrelevant variables on training split using MI + RF importance."""
    X_safe = np.nan_to_num(X_train, nan=0.0, posinf=1e30, neginf=-1e30)
    y_safe = np.nan_to_num(y_train, nan=0.0, posinf=1e30, neginf=-1e30)
    if np.max(np.abs(X_safe)) > 1e12:
        X_safe = np.sign(X_safe) * np.log1p(np.abs(X_safe))
    if np.max(np.abs(y_safe)) > 1e12:
        y_safe = np.sign(y_safe) * np.log1p(np.abs(y_safe))
    mi = mutual_info_regression(X_safe, y_safe, random_state=0)
    mi_norm = mi / max(float(np.max(mi)), 1e-12)
    rf = RandomForestRegressor(n_estimators=60, random_state=0)
    rf.fit(X_safe, y_safe)
    rf_imp = rf.feature_importances_
    rf_norm = rf_imp / max(float(np.max(rf_imp)), 1e-12)
    combined = np.maximum(mi_norm, rf_norm)
    scores = {name: round(float(val), 4) for name, val in zip(feature_names, combined)}
    selected = [name for name, sc in scores.items() if sc >= threshold]
    if not selected:
        selected = [max(scores, key=lambda k: scores[k])]
    return {"scores": scores, "selected": selected}


def _eval_algebraic_expr(expr_str: str, df_X: pd.DataFrame) -> np.ndarray:
    vars_list = list(df_X.columns)
    syms = [sp.Symbol(v) for v in vars_list]
    sym_locals: Dict[str, Any] = {v: s for v, s in zip(vars_list, syms)}
    sym_locals["inv"] = lambda z: 1 / z
    sym_locals["square"] = lambda z: z**2
    expr = sp.sympify(expr_str, locals=sym_locals)
    fn = sp.lambdify(syms, expr, modules=["numpy"])
    args = [df_X[v].to_numpy(dtype=float) for v in vars_list]
    with np.errstate(all="ignore"):
        out = np.asarray(fn(*args), dtype=float)
    if out.ndim == 0:
        out = np.full(len(df_X), float(out), dtype=float)
    return out


def _rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    if not (np.all(np.isfinite(y_true)) and np.all(np.isfinite(y_pred))):
        return float("inf")
    return float(np.sqrt(np.mean((y_true - y_pred) ** 2)))


def _run_track_a_algebraic(dataset: Dict[str, Any], config: COSMOSConfig) -> DiscoveryResult:
    df = dataset["df"].replace([np.inf, -np.inf], np.nan).dropna().copy()
    if df.empty:
        raise ValueError("Dataset contains no finite rows after removing NaN/Inf values.")
    feature_cols = dataset.get("feature_cols") or [
        c for c in df.columns if c not in ("y", "y_clean")
    ]
    X_df = df[feature_cols]
    y_arr = df["y"].to_numpy(dtype=float)

    # Stage 2: Leakage-safe train / val / test split
    X_tr, X_tmp, y_tr, y_tmp = train_test_split(X_df, y_arr, test_size=0.4, random_state=config.seeds[0])
    X_val, X_te, y_val, y_te = train_test_split(X_tmp, y_tmp, test_size=0.5, random_state=config.seeds[0])

    # Stage 3: Variable analysis on training data only
    if config.use_variable_screening:
        var_report = _analyze_variables_algebraic(
            X_tr.to_numpy(dtype=float), y_tr, feature_cols, config.variable_screening_threshold
        )
        selected_cols = var_report["selected"]
    else:
        var_report = {"scores": {c: 1.0 for c in feature_cols}, "selected": feature_cols}
        selected_cols = feature_cols

    # Stage 4: Candidate discovery across independent seeds (use SymPy-safe aliases)
    safe_cols = [f"x_var_{i}" for i in range(len(selected_cols))]
    safe_to_orig = {sp.Symbol(sc): sp.Symbol(oc) for sc, oc in zip(safe_cols, selected_cols)}
    orig_locals: Dict[str, Any] = {oc: sp.Symbol(oc) for oc in selected_cols}
    orig_locals["inv"] = lambda z: 1 / z
    orig_locals["square"] = lambda z: z**2

    raw_exprs: List[Tuple[int, str, int]] = []
    for seed in config.seeds:
        engine = COSMOSPySREngine(
            niterations=config.niterations,
            populations=config.populations,
            population_size=config.population_size,
            procs=config.procs,
            maxsize=config.maxsize,
            maxdepth=config.maxdepth,
            binary_operators=config.binary_operators,
            unary_operators=config.unary_operators,
            random_state=seed,
            output_directory=Path(config.checkpoint_dir) / f"alg_s{seed}",
        )
        engine.fit(X_tr[selected_cols].to_numpy(dtype=float), y_tr, variable_names=safe_cols)
        x_scales = getattr(engine, "_x_scales", np.ones(len(safe_cols), dtype=float))
        y_scale = float(getattr(engine, "_y_scale", 1.0))
        unscale_map = {
            sp.Symbol(sc): (sp.Symbol(oc) / float(xs) if xs != 1.0 else sp.Symbol(oc))
            for sc, oc, xs in zip(safe_cols, selected_cols, x_scales)
        }
        eq_df = engine.model.equations_
        for _, row in eq_df.iterrows():
            raw_s = str(row["equation"])
            try:
                sym_expr = sp.sympify(raw_s).subs(unscale_map)
                if y_scale != 1.0:
                    sym_expr = sp.Float(y_scale) * sym_expr
                mapped = str(sym_expr)
            except Exception:
                mapped = raw_s
            raw_exprs.append((seed, mapped, int(row["complexity"])))

    # Stage 5: Normalize & deduplicate
    norm_list: List[str] = []
    unique_map: Dict[str, Tuple[int, str, int]] = {}
    for seed, expr_str, pysr_comp in raw_exprs:
        try:
            norm_expr = str(sp.simplify(sp.sympify(expr_str, locals=orig_locals)))
        except Exception:
            norm_expr = expr_str
        norm_list.append(norm_expr)
        if norm_expr not in unique_map:
            unique_map[norm_expr] = (seed, expr_str, pysr_comp)

    # Stage 7a: Multi-seed reliability
    stab_map = compute_multi_seed_stability(norm_list, len(config.seeds))

    # Stage 6 & 8: Evaluate validation RMSE, complexity, physics validation
    val_engine = PhysicsValidationEngine()
    candidates: List[EquationCandidate] = []
    eval_records: List[Dict[str, Any]] = []
    eval_objs: List[CandidateEvaluation] = []
    warnings_list: List[str] = []

    ood_df = dataset.get("ood_df")
    for idx, (norm_expr, (seed, raw_expr, pysr_comp)) in enumerate(unique_map.items()):
        eq_id = f"alg_{idx:03d}"
        comp_info = analyze_complexity(sp.sympify(norm_expr, locals=orig_locals))
        val_pred = _eval_algebraic_expr(raw_expr, X_val[selected_cols])
        val_rmse = _rmse(y_val, val_pred)
        y_scale_val = max(float(np.std(y_val)), float(np.max(np.abs(y_val))), 1.0)
        if not np.isfinite(val_rmse) or (val_rmse / y_scale_val) > 1e3:
            continue

        phys_status = "Pass"
        hard_ok = True
        if config.use_physics_validation and (config.symbol_dims or config.domain_variable):
            rep = val_engine.validate_equation(
                rhs_expr=raw_expr,
                lhs_symbol=config.lhs_symbol,
                symbol_dims=config.symbol_dims,
                parameters=config.parameters,
                parameter_constraints=config.parameter_constraints,
                domain_variable=config.domain_variable,
                domain_range=config.domain_range,
            )
            phys_status = rep.status
            hard_ok = rep.hard_gates_passed

        # Stage 11: Untouched test & OOD evaluation (recorded only, never used for selection)
        te_rmse = _rmse(y_te, _eval_algebraic_expr(raw_expr, X_te[selected_cols]))
        ood_rmse = None
        if config.use_ood_evaluation and ood_df is not None:
            ood_rmse = _rmse(
                ood_df["y"].to_numpy(dtype=float),
                _eval_algebraic_expr(raw_expr, ood_df[selected_cols]),
            )

        struct_score = None
        if config.ground_truth is not None:
            rec = evaluate_structural_recovery(
                raw_expr,
                config.ground_truth,
                domain={c: (float(X_tr[c].min()), float(X_tr[c].max())) for c in selected_cols},
            )
            struct_score = 1.0 if rec["exact_symbolic"] else (0.8 if rec["numeric_equivalent"] else 0.0)

        stab_score = float(stab_map[norm_expr]["stability_score"]) if config.use_uncertainty_estimation else 0.5
        cand = EquationCandidate(
            equation_id=eq_id,
            expression=norm_expr,
            variables=selected_cols,
            constants={},
            track="algebraic",
            complexity=int(pysr_comp),
            metadata={"raw_expression": raw_expr, "seed": seed, "ast_nodes": comp_info["node_count"]},
        )
        ev = CandidateEvaluation(
            equation_id=eq_id,
            validation_rmse=round(val_rmse, 6),
            test_rmse=round(te_rmse, 6),
            ood_rmse=round(ood_rmse, 6) if ood_rmse is not None else None,
            structural_score=struct_score,
            physical_status=phys_status,
            stability_score=stab_score,
            uncertainty={"seed_count": stab_map[norm_expr]["seed_count"]},
        )
        candidates.append(cand)
        eval_objs.append(ev)
        eval_records.append({
            "equation_id": eq_id,
            "validation_rmse": val_rmse,
            "complexity": int(pysr_comp),
            "hard_gates_passed": hard_ok,
            "physical_status": phys_status,
            "stability_score": stab_score,
        })

    # Stage 9: 3-layer selection
    y_data_scale = max(float(np.std(y_val)), float(np.max(np.abs(y_val))), 1e-30) if len(y_val) else 1.0
    chosen = select_best_candidate(
        eval_records,
        use_physics_gates=config.use_physics_validation,
        use_complexity_selection=config.use_complexity_selection,
        use_uncertainty_ranking=config.use_uncertainty_estimation,
        data_scale=y_data_scale,
    )
    selected_id = chosen["equation_id"] if chosen else None
    if selected_id is None:
        warnings_list.append("No finite candidate equation survived evaluation")

    return build_discovery_report(
        track="algebraic",
        candidates=candidates,
        evaluations=eval_objs,
        selected_candidate_id=selected_id,
        warnings=warnings_list,
        experiment_metadata={"variable_report": var_report, "n_seeds": len(config.seeds)},
    )


def _run_track_b_ode(dataset: Dict[str, Any], config: COSMOSConfig) -> DiscoveryResult:
    df = dataset["df"].copy()
    state_cols = dataset.get("state_cols") or [
        c for c in df.columns if c not in ("trajectory_id", "time") and not c.endswith("_clean")
    ]
    traj_ids = sorted(df["trajectory_id"].unique())
    if len(traj_ids) < 2:
        raise ValueError("ODE discovery requires at least 2 trajectories for train/val split")

    train_ids = traj_ids[:-1]
    val_id = traj_ids[-1]
    train_df = df[df["trajectory_id"].isin(train_ids)].copy()
    val_df = df[df["trajectory_id"] == val_id].sort_values("time").copy()
    ood_df = dataset.get("ood_df")

    thresholds = [config.ode_threshold * f for f in (1.0, 2.0, 3.0)]
    candidates: List[EquationCandidate] = []
    eval_objs: List[CandidateEvaluation] = []
    eval_records: List[Dict[str, Any]] = []
    warnings_list: List[str] = []

    val_engine = PhysicsValidationEngine()
    t_val = val_df["time"].to_numpy(dtype=float)
    y0_val = val_df[state_cols].iloc[0].to_numpy(dtype=float)
    true_val = val_df[state_cols].to_numpy(dtype=float)

    seen_eqs: set[str] = set()
    degrees = sorted({1, config.ode_degree})
    idx = 0
    for deg in degrees:
        for thr in thresholds:
            model = WeakFormODEDiscovery(
                degree=deg,
                threshold=thr,
                n_intervals=25,
                window_points=30,
            ).fit(train_df, state_cols)

            coef = model.coef_matrix_
            eq_parts = []
            for s_idx, s_name in enumerate(state_cols):
                terms = [
                    f"{coef[s_idx, f_idx]:.4f}*{f_name}"
                    for f_idx, f_name in enumerate(model.feature_names)
                    if abs(coef[s_idx, f_idx]) > 1e-12
                ]
                eq_parts.append(f"d{s_name}/dt = " + (" + ".join(terms) if terms else "0"))
            eq_str = "; ".join(eq_parts)
            if eq_str in seen_eqs:
                continue
            seen_eqs.add(eq_str)

            try:
                pred_val = model.simulate_trajectory(y0_val, t_val)
                val_rmse = _rmse(true_val, pred_val)
            except Exception:
                val_rmse = float("inf")
            y_scale_val = max(float(np.std(true_val)), float(np.max(np.abs(true_val))), 1.0)
            if not np.isfinite(val_rmse) or (val_rmse / y_scale_val) > 1e3:
                continue

            ood_rmse = None
            if config.use_ood_evaluation and ood_df is not None:
                ood_s = ood_df.sort_values("time")
                t_ood = ood_s["time"].to_numpy(dtype=float)
                y0_ood = ood_s[state_cols].iloc[0].to_numpy(dtype=float)
                try:
                    pred_ood = model.simulate_trajectory(y0_ood, t_ood)
                    ood_rmse = _rmse(ood_s[state_cols].to_numpy(dtype=float), pred_ood)
                except Exception:
                    ood_rmse = float("inf")

            phys_status = "Pass"
            hard_ok = True
            if config.use_physics_validation and len(state_cols) == 2 and "omega" in (config.parameters or {}):
                e = oscillator_energy(pred_val[:, 0], pred_val[:, 1], omega=config.parameters["omega"])
                cons = check_conservation(e, tol=0.05)
                rep = val_engine.validate_equation(
                    rhs_expr=f"{coef[1, 1]:.4f}*x",
                    conservation_result=cons,
                )
                phys_status = rep.status
                hard_ok = rep.hard_gates_passed

            eq_id = f"ode_{idx:03d}"
            active_terms = int(np.sum(np.abs(coef) > 1e-12))
            cand = EquationCandidate(
                equation_id=eq_id,
                expression=eq_str,
                variables=state_cols,
                constants={},
                track="ode",
                complexity=active_terms,
                metadata={"threshold": thr},
            )
            ev = CandidateEvaluation(
                equation_id=eq_id,
                validation_rmse=round(val_rmse, 6),
                test_rmse=round(val_rmse, 6),
                ood_rmse=round(ood_rmse, 6) if ood_rmse is not None else None,
                structural_score=None,
                physical_status=phys_status,
                stability_score=1.0,
                uncertainty={"threshold": thr},
            )
            candidates.append(cand)
            eval_objs.append(ev)
            eval_records.append({
                "equation_id": eq_id,
                "validation_rmse": val_rmse,
                "complexity": active_terms,
                "hard_gates_passed": hard_ok,
                "physical_status": phys_status,
                "stability_score": 1.0,
            })
            idx += 1

    ode_data_scale = max(float(np.std(true_val)), float(np.max(np.abs(true_val))), 1e-30) if true_val.size else 1.0
    chosen = select_best_candidate(
        eval_records,
        use_physics_gates=config.use_physics_validation,
        use_complexity_selection=config.use_complexity_selection,
        use_uncertainty_ranking=config.use_uncertainty_estimation,
        data_scale=ode_data_scale,
    )
    selected_id = chosen["equation_id"] if chosen else None
    if selected_id is None:
        warnings_list.append("No stable ODE candidate survived")

    return build_discovery_report(
        track="ode",
        candidates=candidates,
        evaluations=eval_objs,
        selected_candidate_id=selected_id,
        warnings=warnings_list,
        experiment_metadata={"state_cols": state_cols, "n_train_trajectories": len(train_ids)},
    )


def _run_track_c_pde(dataset: Dict[str, Any], config: COSMOSConfig) -> DiscoveryResult:
    df = dataset["df"].replace([np.inf, -np.inf], np.nan).dropna().copy()
    t_vals = sorted(df["time"].unique())
    if len(t_vals) < 10:
        raise ValueError("PDE discovery requires at least 10 distinct time steps for train/val/test split")
    t_tr_end = t_vals[int(len(t_vals) * 0.65)]
    t_val_end = t_vals[int(len(t_vals) * 0.85)]
    train_df = df[df["time"] <= t_tr_end].copy()
    val_df = df[(df["time"] > t_tr_end * 0.8) & (df["time"] <= t_val_end)].copy()
    test_df = df[df["time"] > t_val_end * 0.85].copy()
    ood_df = dataset.get("ood_df")

    thresholds = sorted({0.005, 0.01, 0.02, 0.05, 0.1, 0.2, float(config.ode_threshold)})
    candidates: List[EquationCandidate] = []
    eval_objs: List[CandidateEvaluation] = []
    eval_records: List[Dict[str, Any]] = []
    warnings_list: List[str] = []
    seen_eqs: set[str] = set()
    pde_scales: List[float] = []

    for idx, thr in enumerate(thresholds):
        model = SparsePDEDiscovery(max_spatial_order=2, threshold=thr, smooth_window=5).fit(train_df)
        eq_str = model.equation_
        if eq_str in seen_eqs:
            continue
        seen_eqs.add(eq_str)

        val_rmse = model.evaluate_residual(val_df)
        pde_scales.append(max(model.residual_rmse_, val_rmse, 1e-12))
        te_rmse = model.evaluate_residual(test_df)
        ood_rmse = model.evaluate_residual(ood_df) if (config.use_ood_evaluation and ood_df is not None) else None
        comp = int(np.sum(np.abs(model.coef_) > 1e-9)) if model.coef_ is not None else 0
        eq_id = f"pde_{idx:03d}"
        consts = {
            name: float(coef)
            for name, coef in zip(model.feature_names, model.coef_ if model.coef_ is not None else [])
            if abs(coef) > 1e-9
        }
        candidates.append(
            EquationCandidate(
                equation_id=eq_id,
                expression=eq_str,
                variables=["x", "time", "u"],
                constants=consts,
                track="pde",
                complexity=max(1, comp),
                metadata={"threshold": thr},
            )
        )
        eval_objs.append(
            CandidateEvaluation(
                equation_id=eq_id,
                validation_rmse=val_rmse,
                test_rmse=te_rmse,
                ood_rmse=ood_rmse,
                structural_score=None,
                physical_status="Pass",
                stability_score=1.0,
                uncertainty={"residual_rmse": val_rmse},
            )
        )
        eval_records.append(
            {
                "equation_id": eq_id,
                "validation_rmse": val_rmse,
                "complexity": max(1, comp),
                "hard_gates_passed": True,
                "physical_status": "Pass",
                "stability_score": 1.0,
            }
        )

    pde_data_scale = max(float(np.median(pde_scales)), 1e-12) if pde_scales else 1.0
    chosen = select_best_candidate(
        eval_records,
        use_physics_gates=config.use_physics_validation,
        use_complexity_selection=config.use_complexity_selection,
        use_uncertainty_ranking=config.use_uncertainty_estimation,
        data_scale=pde_data_scale,
    )
    selected_id = chosen["equation_id"] if chosen else None
    if selected_id is None:
        warnings_list.append("No stable PDE candidate survived")

    return build_discovery_report(
        track="pde",
        candidates=candidates,
        evaluations=eval_objs,
        selected_candidate_id=selected_id,
        warnings=warnings_list,
        experiment_metadata={"spatial_col": "x", "time_col": "time", "state_col": "u"},
    )


def run_cosmos_pipeline(
    dataset: Dict[str, Any],
    track: str,
    config: COSMOSConfig,
) -> DiscoveryResult:
    """Dispatch validated dataset to Track A (algebraic), Track B (ODE), or Track C (PDE)."""
    _validate_dataset(dataset, track)
    if track == "algebraic":
        return _run_track_a_algebraic(dataset, config)
    if track == "pde":
        return _run_track_c_pde(dataset, config)
    return _run_track_b_ode(dataset, config)
