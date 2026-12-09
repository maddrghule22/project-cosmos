# UI/UX Specification

The interface (`app/frontend/src/App.tsx`) is organized into five primary tabs:
1. **Dashboard:** Experiment counts (`total`, `completed`, `algebraic/ode`, `datasets`) and recent runs with one-click inspection.
2. **Datasets:** One-click synthetic presets (`A02_polynomial`, `O03_oscillator`) and untrusted file upload (`CSV`, `JSON`, `Parquet`, `NPY`) with row/column preview and SHA-256 checksums.
3. **Discovery:** Track selector (`algebraic` / `ode`), search/threshold parameters, component ablation toggles, Run/Cancel controls, and live-refreshing execution logs.
4. **Explorer & Validation:** Interactive Pareto scatter plot (`ParetoChart.tsx`), KaTeX-rendered expressions (`KatexMath.tsx`), physics validation badges, manual domain re-validation, and one-click `MD`/`JSON`/`CSV`/`PDF` report downloads.
5. **Benchmarks:** Track A and Track B Phase 23 competitive comparison tables.
