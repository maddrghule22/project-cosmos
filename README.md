# PROJECT COSMOS

**Noise-Robust and Generalization-Aware Scientific Equation Discovery Using Machine Learning**

COSMOS is a reliability-aware scientific equation-discovery framework and web application (**COSMOS Studio**) for recovering algebraic laws and governing ordinary differential equations (ODEs) from noisy, incomplete, and distribution-shifted observations.

## Key Capabilities
- **Track A (Algebraic Discovery):** PySR evolutionary symbolic regression with mutual-information variable screening, SymPy normalization/deduplication, Pareto-frontier selection, and multi-seed stability estimation (`src/cosmos/algorithm/`).
- **Track B (ODE Discovery):** Weak-form integral sparse regression (`WeakFormODEDiscovery`) avoiding pointwise derivative noise amplification.
- **Physics-Informed Validation:** Dimensional consistency, parameter constraints, symbolic/numerical domain checks, equilibrium & Jacobian stability, and conservation/dissipation laws (`src/cosmos/validation/`, `src/cosmos/physics/`).
- **OOD Generalization:** Disjoint extrapolation, unseen initial conditions, long-horizon trajectory evaluation, and active domain expansion (`src/cosmos/evaluation/`, `src/cosmos/discovery/generalization/`).
- **COSMOS Studio:** FastAPI + SQLite backend (`app/backend/`) and React + TypeScript + KaTeX frontend (`app/frontend/`).

## Quickstart
See [docs/installation.md](docs/installation.md) and [docs/user_guide.md](docs/user_guide.md).

```bash
# Run verification suite
bash scripts/release_check.sh
```
