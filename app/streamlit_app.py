"""COSMOS Studio — Professional Interactive Scientific Equation Discovery UI."""

import json
from pathlib import Path
import altair as alt
import numpy as np
import pandas as pd
import streamlit as st
import sympy as sp

from cosmos.algorithm import COSMOSConfig, cosmos_discover, format_report_markdown
from cosmos.discovery.ode.weak_form import WeakFormODEDiscovery
from cosmos.equations.law_identifier import identify_scientific_law
from cosmos.generators.law_library import (
    ALGEBRAIC_LAWS,
    ODE_LAWS,
    sample_algebraic_law,
    sample_ode_law,
)
from cosmos.validation import ACCELERATION, FORCE, LENGTH, MASS, TIME, VELOCITY
from cosmos.validation.validation_engine import PhysicsValidationEngine

st.set_page_config(
    page_title="COSMOS Studio — Scientific Equation Discovery",
    page_icon="🔭",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.4rem; padding-bottom: 2rem; }
    div[data-testid="stMetric"] {
        background-color: rgba(128, 128, 128, 0.10);
        border: 1px solid rgba(128, 128, 128, 0.28);
        border-radius: 0.5rem;
        padding: 0.75rem 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

PROFILES = {
    "Balanced (Recommended)": {"seeds": [0, 1], "niterations": 20, "populations": 4, "population_size": 24},
    "High-Precision Best": {"seeds": [0, 1, 2], "niterations": 40, "populations": 6, "population_size": 30},
    "Fast Preview": {"seeds": [0], "niterations": 10, "populations": 3, "population_size": 18},
}

with st.sidebar:
    st.title("🔭 COSMOS Studio")
    st.caption("PROJECT COSMOS v1.0.0")
    profile_name = st.selectbox("Discovery Performance Profile", list(PROFILES.keys()), index=0)
    profile_cfg = PROFILES[profile_name]
    st.divider()
    st.markdown("**Built-in Law Coverage**")
    st.write(f"- Algebraic & Physics Laws: **{len(ALGEBRAIC_LAWS)}**")
    st.write(f"- ODE Dynamical Systems: **{len(ODE_LAWS)}**")
    st.divider()
    use_var_screen = st.toggle("Variable Screening (MI)", value=True)
    use_complexity = st.toggle("Pareto Complexity Selection", value=True)
    use_physics = st.toggle("Physics Validation Gates", value=True)


def _eval_expr(expr_str: str, df_in: pd.DataFrame, cols: list[str]) -> np.ndarray:
    syms = [sp.Symbol(c) for c in cols]
    expr = sp.sympify(expr_str, locals={c: s for c, s in zip(cols, syms)})
    fn = sp.lambdify(syms, expr, modules=["numpy"])
    with np.errstate(all="ignore"):
        out = np.asarray(fn(*[df_in[c].to_numpy(dtype=float) for c in cols]), dtype=float)
    if out.ndim == 0:
        out = np.full(len(df_in), float(out), dtype=float)
    return out


def _render_algebraic_results(res, work_df: pd.DataFrame, input_cols: list[str], target_label: str, true_expr: str | None = None):
    sel_c = next(c for c in res.candidates if c.equation_id == res.selected_candidate_id)
    sel_e = next(e for e in res.evaluations if e.equation_id == res.selected_candidate_id)

    law_info = identify_scientific_law(
        sel_c.metadata.get("raw_expression", sel_c.expression),
        sel_c.variables,
        target_name=target_label,
        track="algebraic",
    )
    st.info(
        f"**Identified Scientific Law:** {law_info['law_name']}  \n"
        f"**Category:** {law_info['law_family']} | **Canonical Form:** `{law_info['canonical_form']}`  \n"
        f"{law_info['description']}"
    )
    st.success(f"Relevant Variables Selected: `{res.experiment_metadata['variable_report']['selected']}`")
    sym_locals = {c: sp.Symbol(c) for c in sel_c.variables}
    if true_expr:
        c_true, c_disc = st.columns(2)
        c_true.markdown("**Ground-Truth Law:**")
        c_true.latex(f"{sp.latex(sp.Symbol(target_label))} = {sp.latex(sp.sympify(true_expr, locals=sym_locals))}")
        c_disc.markdown("**COSMOS Discovered Law:**")
        c_disc.latex(f"{sp.latex(sp.Symbol(target_label))} = {sp.latex(sp.sympify(sel_c.expression, locals=sym_locals))}")
    else:
        st.markdown(f"**COSMOS Discovered Law:** `{target_label} = {sel_c.expression}`")
        st.latex(f"{sp.latex(sp.Symbol(target_label))} = {sp.latex(sp.sympify(sel_c.expression, locals=sym_locals))}")

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Complexity", sel_c.complexity)
    m2.metric("Validation RMSE", f"{sel_e.validation_rmse:.4g}")
    m3.metric("Test RMSE", f"{sel_e.test_rmse:.4g}")
    m4.metric("Stability", f"{sel_e.stability_score:.2f}")
    m5.metric("Physics", sel_e.physical_status)

    # Interactive Altair Fit & Pareto Charts
    eval_map = {e.equation_id: e for e in res.evaluations}
    cand_df = pd.DataFrame([
        {
            "ID": c.equation_id,
            "Law": f"{target_label} = {c.expression}",
            "Complexity": c.complexity,
            "Val RMSE": eval_map[c.equation_id].validation_rmse,
            "Test RMSE": eval_map[c.equation_id].test_rmse,
            "Stability": eval_map[c.equation_id].stability_score,
            "Physics": eval_map[c.equation_id].physical_status,
            "Selected": c.equation_id == res.selected_candidate_id,
        }
        for c in res.candidates
    ])

    ch1, ch2 = st.columns(2)
    try:
        y_pred = _eval_expr(sel_c.metadata.get("raw_expression", sel_c.expression), work_df, sel_c.variables)
        fit_df = pd.DataFrame({
            "Observed": work_df["y"].to_numpy(dtype=float),
            "Predicted": y_pred,
            "Residual": work_df["y"].to_numpy(dtype=float) - y_pred,
        })
        fit_chart = (
            alt.Chart(fit_df)
            .mark_circle(size=55, opacity=0.7)
            .encode(x="Observed:Q", y="Predicted:Q", tooltip=["Observed", "Predicted", "Residual"])
            .properties(title="Observed vs. Predicted (Interactive)", height=290)
            .interactive()
        )
        ch1.altair_chart(fit_chart, use_container_width=True)
    except Exception:
        pass

    pareto_chart = (
        alt.Chart(cand_df)
        .mark_circle(size=90)
        .encode(
            x="Complexity:Q",
            y=alt.Y("Val RMSE:Q", scale=alt.Scale(type="symlog")),
            color=alt.condition(alt.datum.Selected, alt.value("#e11d48"), alt.value("#2563eb")),
            tooltip=["ID", "Law", "Complexity", "Val RMSE", "Test RMSE", "Physics"],
        )
        .properties(title="Pareto Frontier: Complexity vs. Val RMSE", height=290)
        .interactive()
    )
    ch2.altair_chart(pareto_chart, use_container_width=True)

    st.dataframe(cand_df, use_container_width=True)

    d1, d2 = st.columns(2)
    d1.download_button(
        "Download Markdown Report",
        data=format_report_markdown(res),
        file_name="cosmos_discovery_report.md",
        mime="text/markdown",
    )
    d2.download_button(
        "Download JSON Result",
        data=json.dumps({
            "selected_law": f"{target_label} = {sel_c.expression}",
            "variables": sel_c.variables,
            "validation_rmse": sel_e.validation_rmse,
            "test_rmse": sel_e.test_rmse,
            "physics_status": sel_e.physical_status,
            "candidates": cand_df.to_dict(orient="records"),
        }, indent=2),
        file_name="cosmos_discovery_report.json",
        mime="application/json",
    )


st.title("COSMOS Studio — Scientific Equation Discovery")
st.caption("Discover equations. Understand systems. Validate scientific evidence.")

tab0, tab1, tab2, tab3, tab4 = st.tabs([
    "📁 Upload CSV & Discover Law",
    f"📐 {len(ALGEBRAIC_LAWS)}-Law Algebraic & Physics Lab",
    f"🌀 {len(ODE_LAWS)}-System ODE Dynamical Lab",
    "🛡️ Physics Validation Lab",
    "📊 Benchmarks & Figures",
])

with tab0:
    st.subheader("Upload Observational CSV to Discover Its Underlying Law")
    uploaded = st.file_uploader("Upload a `.csv` file", type=["csv"])

    if uploaded is not None:
        raw_df = pd.read_csv(uploaded)
        st.write(f"**Dataset:** `{uploaded.name}` — `{len(raw_df)}` rows × `{raw_df.shape[1]}` columns")
        st.dataframe(raw_df.head(10), use_container_width=True)

        mode = st.radio("Discovery Track", ["Algebraic Law: y = f(X)", "Differential Equation (ODE): dx/dt = F(x)"], horizontal=True)
        numeric_cols = list(raw_df.select_dtypes(include=[np.number]).columns)

        if mode.startswith("Algebraic"):
            if len(numeric_cols) < 2:
                st.error("Need at least 2 numeric columns.")
            else:
                c1, c2 = st.columns(2)
                cont_indices = [i for i, col in enumerate(numeric_cols) if raw_df[col].nunique(dropna=True) > 2]
                default_target_idx = cont_indices[-1] if cont_indices else (len(numeric_cols) - 1)
                target_col = c1.selectbox("Target Column (y)", numeric_cols, index=default_target_idx)
                avail = [c for c in numeric_cols if c != target_col]
                input_cols = c2.multiselect("Input Columns (X)", avail, default=avail)
                op_preset = st.radio(
                    "Operator Preset",
                    ["Power & Physics (Recommended)", "Waves & Exponential", "Full Symbolic"],
                    horizontal=True,
                )
                preset_ops = {
                    "Power & Physics (Recommended)": ["square", "sqrt"],
                    "Waves & Exponential": ["square", "sin", "cos", "exp"],
                    "Full Symbolic": ["square", "sin", "cos", "exp", "log", "sqrt"],
                }[op_preset]
                ops_csv = st.multiselect(
                    "Allowed Operators",
                    ["square", "sin", "cos", "exp", "log", "sqrt"],
                    default=preset_ops,
                )
                if st.button("Discover Algebraic Law from CSV", type="primary"):
                    if not input_cols:
                        st.error("Please select at least one input column.")
                    else:
                        work_df = (
                            raw_df[input_cols + [target_col]]
                            .replace([np.inf, -np.inf], np.nan)
                            .dropna()
                            .rename(columns={target_col: "y"})
                        )
                        if work_df.empty:
                            st.error("No finite rows remain after removing NaN/Inf values.")
                        else:
                            with st.spinner("Running COSMOS 9-stage discovery pipeline..."):
                                cfg = COSMOSConfig(
                                    **profile_cfg,
                                    unary_operators=ops_csv or ["square"],
                                    use_variable_screening=use_var_screen,
                                    use_complexity_selection=use_complexity,
                                    use_physics_validation=use_physics,
                                    domain_variable=input_cols[0],
                                    domain_range=(float(work_df[input_cols[0]].min()), float(work_df[input_cols[0]].max())),
                                )
                                res = cosmos_discover({"df": work_df}, track="algebraic", config=cfg)
                            _render_algebraic_results(res, work_df, input_cols, target_col)
        else:
            oc1, oc2, oc3 = st.columns(3)
            time_col = oc1.selectbox("Time Column", numeric_cols, index=0)
            traj_opts = ["(Single Trajectory)"] + [c for c in raw_df.columns if c != time_col]
            traj_col = oc2.selectbox("Trajectory ID Column", traj_opts)
            state_cands = [c for c in numeric_cols if c not in (time_col, traj_col)]
            state_cols = oc3.multiselect("State Variables", state_cands, default=state_cands[:2])
            thr_csv = st.slider("STLSQ Sparsity Threshold", 0.01, 0.50, 0.10, 0.01, key="csv_ode_thr")

            if st.button("Discover Governing ODE from CSV", type="primary"):
                with st.spinner("Running Weak-Form ODE Discovery..."):
                    ode_df = raw_df.copy()
                    ode_df["time"] = ode_df[time_col]
                    ode_df["trajectory_id"] = 0 if traj_col == "(Single Trajectory)" else ode_df[traj_col]
                    ode_df = ode_df[["trajectory_id", "time"] + state_cols].replace([np.inf, -np.inf], np.nan).dropna()
                    if ode_df["trajectory_id"].nunique() >= 2:
                        res_ode = cosmos_discover({"df": ode_df}, track="ode", config=COSMOSConfig(ode_degree=2, ode_threshold=thr_csv))
                        sel_c = next(c for c in res_ode.candidates if c.equation_id == res_ode.selected_candidate_id)
                        sel_e = next(e for e in res_ode.evaluations if e.equation_id == res_ode.selected_candidate_id)
                        ode_law = identify_scientific_law(sel_c.expression, state_cols, track="ode")
                        st.info(f"**Identified Dynamical Law:** {ode_law['law_name']} ({ode_law['law_family']}) — {ode_law['description']}")
                        st.code(sel_c.expression, language="text")
                        st.metric("Validation Trajectory RMSE", f"{sel_e.validation_rmse:.5f}")
                    else:
                        wf = WeakFormODEDiscovery(degree=2, threshold=thr_csv, n_intervals=20, window_points=25).fit(ode_df, state_cols)
                        coef = wf.coef_matrix_
                        eqs = [
                            f"d{s}/dt = " + (" + ".join(f"{coef[i, j]:.4f}*{f}" for j, f in enumerate(wf.feature_names) if abs(coef[i, j]) > 1e-12) or "0")
                            for i, s in enumerate(state_cols)
                        ]
                        eq_joined = "; ".join(eqs)
                        ode_law = identify_scientific_law(eq_joined, state_cols, track="ode")
                        st.info(f"**Identified Dynamical Law:** {ode_law['law_name']} ({ode_law['law_family']}) — {ode_law['description']}")
                        st.code("\n".join(eqs), language="text")
    else:
        st.info("Upload a `.csv` file above to discover its governing algebraic law or differential equation.")

with tab1:
    st.subheader(f"Test Across {len(ALGEBRAIC_LAWS)} Algebraic & Physics Laws")
    categories = ["All"] + sorted({v.category for v in ALGEBRAIC_LAWS.values()})
    sel_cat = st.selectbox("Filter by Domain / Category", categories, index=0)
    filtered_keys = [
        k for k, v in ALGEBRAIC_LAWS.items() if sel_cat == "All" or v.category == sel_cat
    ]
    law_labels = {k: f"{v.law_id} — {v.name} ({v.category}): {v.equation}" for k, v in ALGEBRAIC_LAWS.items()}
    sel_law_id = st.selectbox("Select Benchmark Law", filtered_keys, format_func=lambda k: law_labels[k])
    lc1, lc2, lc3 = st.columns(3)
    noise_l = lc1.slider("Measurement Noise", 0.0, 0.15, 0.01, 0.01, key="lib_noise")
    n_pts_l = lc2.slider("Sample Count", 150, 500, 300, 50, key="lib_n")
    n_dum_l = lc3.slider("Irrelevant Dummy Variables", 0, 5, 1, 1, key="lib_dum")

    if st.button("Run Discovery on Selected Law", type="primary"):
        with st.spinner(f"Discovering {ALGEBRAIC_LAWS[sel_law_id].name}..."):
            df_law, spec = sample_algebraic_law(sel_law_id, n_samples=n_pts_l, noise_level=noise_l, n_dummy=n_dum_l, seed=42)
            cfg = COSMOSConfig(
                **profile_cfg,
                unary_operators=spec.unary_operators,
                use_variable_screening=use_var_screen,
                use_complexity_selection=use_complexity,
                use_physics_validation=use_physics,
                ground_truth=spec.equation,
                domain_variable=spec.variables[0],
                domain_range=spec.domain[spec.variables[0]],
            )
            res = cosmos_discover({"df": df_law}, track="algebraic", config=cfg)
        _render_algebraic_results(res, df_law, spec.variables, "y", true_expr=spec.equation)

with tab2:
    st.subheader(f"Test Across {len(ODE_LAWS)} ODE Dynamical Systems")
    ode_labels = {k: f"{v.law_id} — {v.name}: {v.equation}" for k, v in ODE_LAWS.items()}
    sel_ode_id = st.selectbox("Select Dynamical System", list(ODE_LAWS.keys()), format_func=lambda k: ode_labels[k])
    oc1, oc2 = st.columns(2)
    noise_ode = oc1.slider("Trajectory Noise", 0.0, 0.10, 0.02, 0.01, key="lib_ode_noise")
    thr_ode = oc2.slider("STLSQ Threshold", 0.05, 0.30, 0.10, 0.05, key="lib_ode_thr")

    if st.button("Run Weak-Form ODE Discovery", type="primary"):
        with st.spinner(f"Discovering {ODE_LAWS[sel_ode_id].name}..."):
            df_ode, o_spec = sample_ode_law(sel_ode_id, n_points=250, noise_level=noise_ode, seed=42)
            params = {"omega": 2.0} if sel_ode_id == "D03_harmonic" else {}
            res_o = cosmos_discover(
                {"df": df_ode},
                track="ode",
                config=COSMOSConfig(ode_degree=2, ode_threshold=thr_ode, parameters=params),
            )
        sel_c = next(c for c in res_o.candidates if c.equation_id == res_o.selected_candidate_id)
        sel_e = next(e for e in res_o.evaluations if e.equation_id == res_o.selected_candidate_id)
        c1, c2 = st.columns(2)
        c1.markdown("**Ground-Truth System:**")
        c1.code(o_spec.equation)
        c2.markdown("**COSMOS Discovered System:**")
        c2.code(sel_c.expression)

        m1, m2, m3 = st.columns(3)
        m1.metric("Active Terms", sel_c.complexity)
        m2.metric("Validation RMSE", f"{sel_e.validation_rmse:.5f}")
        m3.metric("Physics Status", sel_e.physical_status)

        t0_df = df_ode[df_ode["trajectory_id"] == 0]
        traj_chart = (
            alt.Chart(t0_df)
            .mark_line(strokeWidth=2)
            .encode(x="time:Q", y=alt.Y(f"{o_spec.state_cols[0]}:Q"), tooltip=["time", o_spec.state_cols[0]])
            .properties(title=f"Observed Trajectory 0 ({o_spec.state_cols[0]}(t))", height=280)
            .interactive()
        )
        if len(o_spec.state_cols) == 2:
            p1, p2 = st.columns(2)
            p1.altair_chart(traj_chart, use_container_width=True)
            phase_chart = (
                alt.Chart(t0_df)
                .mark_line(color="#e11d48", strokeWidth=2)
                .encode(x=f"{o_spec.state_cols[0]}:Q", y=f"{o_spec.state_cols[1]}:Q")
                .properties(title="Phase Portrait", height=280)
                .interactive()
            )
            p2.altair_chart(phase_chart, use_container_width=True)
        else:
            st.altair_chart(traj_chart, use_container_width=True)

with tab3:
    st.subheader("Physics-Informed Validation Engine")
    lhs = st.selectbox("LHS Quantity", ["F (Force)", "a (Acceleration)", "x (Length)"])
    rhs = st.text_input("Candidate RHS Expression", value="m * a")
    dom_min, dom_max = st.slider("Evaluation Domain for x", -10.0, 10.0, (-3.0, 3.0))

    if st.button("Validate Candidate Equation"):
        eng = PhysicsValidationEngine()
        lhs_sym = lhs.split()[0]
        dims = {"F": FORCE, "m": MASS, "a": ACCELERATION, "v": VELOCITY, "x": LENGTH, "t": TIME}
        rep = eng.validate_equation(
            rhs_expr=rhs, lhs_symbol=lhs_sym, symbol_dims=dims,
            domain_variable="x", domain_range=(dom_min, dom_max),
        )
        if rep.status == "Pass":
            st.success(f"Status: {rep.status} | Score: {rep.score}")
        else:
            st.error(f"Status: {rep.status} | Score: {rep.score}")
        st.json(rep.to_dict())

with tab4:
    st.subheader("Verified Phase 18–23 Experimental Results")
    for title, path in [
        ("Phase 23 Track B — ODE Benchmark Comparison", "results/final_release/benchmarks/track_b_comparison.csv"),
        ("Phase 23 Track A — Algebraic Benchmark Comparison", "results/final_release/benchmarks/track_a_comparison.csv"),
        ("Phase 22 — Component Ablation Results", "results/final_release/ablations/results.csv"),
        ("Phase 20 — Physics Validation Ablation (B0–B6)", "results/final_release/ablations/physics_validation_ablation.csv"),
    ]:
        p = Path(path)
        if p.exists():
            st.markdown(f"**{title}**")
            st.dataframe(pd.read_csv(p), use_container_width=True)

    st.markdown("**Key Research Figures**")
    fig_cols = st.columns(2)
    figs = [
        ("Structural Recovery by Algorithm", "research/final_paper/figures/structural_recovery_by_algorithm.png"),
        ("OOD Generalization Comparison", "research/final_paper/figures/ood_generalization_comparison.png"),
        ("Phase 22 Ablation Comparison", "research/final_paper/figures/ablation_comparison.png"),
        ("Harmonic Oscillator Energy Conservation", "research/final_paper/figures/energy_conservation.png"),
    ]
    for idx, (cap, fpath) in enumerate(figs):
        if Path(fpath).exists():
            fig_cols[idx % 2].image(fpath, caption=cap, use_container_width=True)
