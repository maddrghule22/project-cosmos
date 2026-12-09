# Architecture Decisions (ADRs) — PROJECT COSMOS (Phase 07)

| Decision | Selected Approach | Rationale | Alternatives Rejected |
| --- | --- | --- | --- |
| **System Architecture** | Modular Monolith (`src/cosmos/`) | Simple local debugging, zero network overhead, fast iteration on a single laptop | Microservices (unnecessary deployment & IPC complexity) |
| **Primary Language** | Python 3.11 | Native ecosystem for PySR, PySINDy, SymPy, SciPy, scikit-learn, pytest | Pure Julia / C++ (steeper integration with ML/reporting stack) |
| **Algebraic Search** | PySR (`SymbolicRegression.jl`) | High-speed SIMD Julia backend + BFGS constant optimization + custom operator/complexity control | Pure Python GP (`gplearn`, too slow/bloated); Transformer-only SR (weak OOD) |
| **ODE Discovery** | PySINDy (`STLSQ`, `WSINDy`, `E-SINDy`) | Modular Python implementation supporting weak forms, ensembling, and custom libraries | Custom from-scratch solvers only (reinventing well-tested sparse solvers) |
| **Symbolic Processing** | SymPy | Exact AST manipulation, simplification, differentiation, and numerical equivalence | String/regex manipulation (mathematically fragile) |
| **Numerical Computing** | NumPy + SciPy (`solve_ivp`) | Industry-standard linear algebra, SVD, signal filtering, and adaptive ODE integration | Custom numerical integrators |
| **Configuration** | YAML (`configs/`) | Human-readable, diff-friendly, declarative experiment configs | Hardcoded Python scripts |
| **Testing & Linting** | `pytest` + `ruff` | Fast automated unit/integration testing and static code quality | Manual ad-hoc verification |
| **Visualization** | Matplotlib (+ Seaborn) | Publication-grade static figures (fits, phase portraits, heatmaps) | Heavy web dashboards prematurely |
| **Initial Storage** | Local Filesystem (`results/`, `reports/`) | Zero-setup reproducibility on laptop; easy Git/artifact inspection | SQL/cloud databases (deferred) |
| **GUI (`COSMOS STUDIO`)** | Deferred (`app/` placeholder) | Avoid premature UI engineering until core discovery & evaluation pipelines are validated | Building web/desktop UI before core science works |
