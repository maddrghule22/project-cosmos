# Reproducibility Report

- **Dependency Lock:** `requirements-lock.txt` pins every Python package in `.venv`.
- **Environment Manifest:** `results/final_release/manifests/environment.json` records Python `3.11.14`, OS, and exact library versions (`pysr 2.7.3`, `pysindy 2.1.0`, `fastapi 0.165.2`, `sqlalchemy 2.1.10`, `sympy 1.14.0`, `scikit-learn 1.9.1`).
- **Checksum Manifest:** `results/final_release/manifests/dataset_checksums.json` stores SHA-256 hashes for all 9 CSV artifacts in `results/final_release/`.
- **Automation:** `scripts/reproduce_results.sh` and `scripts/release_check.{sh,ps1}` provide deterministic reproduction.
