# Benchmark Generation Results — PROJECT COSMOS (Phase 10)

**Summary Table:** [generation_summary.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_10/generation_statistics/generation_summary.csv)

- **Algebraic Examples (`results/phase_10/algebraic_examples/{A01,A02,A03}`):** `1,000` samples each (`600 train / 200 val / 200 test`), 5% Gaussian noise, 2 irrelevant variables (`z1, z2`), full Phase 10 schema (`observations.csv`, `ground_truth.csv`, `equation.json`, `metadata.json`, `generation_config.yaml`, `split_manifest.json`).
- **ODE Examples (`results/phase_10/ode_examples/{O01,O02,O03}`):** `5` trajectories $\times$ `500` points = `2,500` rows each (`3 train / 1 val / 1 test` trajectories, zero trajectory leakage), 1% Gaussian measurement noise, `DOP853` solver.
- **Limitations:** Constant signals produce zero std-scaled noise unless `abs_floor > 0` is set; relative noise uses a configurable `floor=1e-3` near zero; numerical ODE integration retains $\mathcal{O}(10^{-10})$–$\mathcal{O}(10^{-9})$ solver tolerance error.
