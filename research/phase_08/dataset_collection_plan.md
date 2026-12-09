# Dataset Collection Plan — PROJECT COSMOS (Phase 08)

## 1. Three-Tier Collection Strategy

1. **Category A — Controlled Synthetic Datasets (Highest Priority, Implemented):**
   - 8 algebraic equations (`A01`–`A08`) and 6 classical ODE systems (`O01`–`O06`) generated via `src/cosmos/generators/`.
   - Exact ground truth, parameters, domains, units, initial conditions, and random seeds are known.
2. **Category B — Published Scientific Benchmarks (High Priority, Inspected & Cataloged):**
   - **SRSD-Feynman** (240 datasets: 120 realistic + 120 dummy-variable) for Track A.
   - **AI Feynman Database** (100 + 20 physics equations) as secondary Track A reference.
   - **PySINDy ODE Examples** (Lorenz, oscillators, cubic systems) for Track B.
   - **SRBench** (252 datasets) as secondary general regression reference.
3. **Category C — Real Experimental Observations (Later Priority):**
   - Deferred until after controlled synthetic and published benchmark evaluation pipelines are validated.

## 2. Folder Organization

```text
data/
├── raw/{srsd,feynman,external_ode}/
├── synthetic/
│   ├── algebraic/{A01..A08}/
│   └── ode/{O01..O06}/
├── processed/{algebraic,ode}/
└── manifests/{algebraic_manifest.csv,ode_manifest.csv,external_sources.csv}
```
