# PySR Configuration — PROJECT COSMOS (Phase 12)

Defined in [pysr_algebraic.yaml](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/configs/algorithms/pysr_algebraic.yaml):
- **Search:** `niterations: 25–40`, `populations: 6`, `population_size: 30`, `tournament_selection_n: 10` (enforcing `< population_size`), `maxsize: 20`, `maxdepth: 10`.
- **Execution:** CPU-first (`parallelism="serial"` when `procs=0` for deterministic seed reproducibility).
- **Guardrails:** Rejects `NaN`/`Inf` inputs prior to Julia dispatch; isolates checkpoints per experiment ID.
