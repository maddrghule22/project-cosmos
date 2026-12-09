# Contributing to PROJECT COSMOS

1. Create a feature branch from `main`.
2. Install dependencies into `.venv` using `uv pip install -r requirements-lock.txt`.
3. Add unit and integration tests under `tests/` for any new discovery, validation, or Studio functionality.
4. Run `scripts/release_check.ps1` (Windows) or `scripts/release_check.sh` (Linux/macOS) before opening a pull request.
5. Never commit ground-truth leakage into preprocessing, variable selection, or candidate-selection paths.
