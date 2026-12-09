# Reproducibility Guide

- Exact Python dependencies are pinned in `requirements-lock.txt`.
- All benchmark seeds, dataset SHA-256 checksums, and environment metadata are stored in `results/final_release/manifests/`.
- To reproduce the Phase 18–23 experiments:
  - Phase 18 OOD: `.venv\Scripts\python.exe experiments/phase_18/run_phase18.py`
  - Phase 20 Physics: `.venv\Scripts\python.exe experiments/phase_20/run_phase20.py`
  - Phase 21 Algorithm: `.venv\Scripts\python.exe experiments/phase_21/run_phase21.py`
  - Phase 22 Ablations: `.venv\Scripts\python.exe -m experiments.phase_22.runners.run_all`
  - Phase 23 Benchmarks: `.venv\Scripts\python.exe -m experiments.phase_23.runners.run_all`
