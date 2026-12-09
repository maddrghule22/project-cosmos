# Security and Scientific Integrity

Implemented in `app/backend/security/validation.py` and `dataset_service.py`:
- Extension allowlist (`.csv`, `.json`, `.parquet`, `.npy`), 25 MB upload cap, and filename sanitization.
- `np.load(..., allow_pickle=False)` prevents arbitrary code execution on `.npy` uploads.
- Immutable raw dataset storage with SHA-256 checksums and explicit `ground_truth_available` vs `uploaded` provenance tracking.
