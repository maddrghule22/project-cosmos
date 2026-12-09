# Computational Efficiency (`runtime_memory_comparison.png`)

- **Track A:** `PolyLasso` (`0.8008 s`, `0.3599 MB`), `RandomForest` (`2.1416 s`, `0.2469 MB`), `PySR` (`2.2757 s`, `0.3056 MB`), `COSMOS` (`12.0937 s`, `1.3573 MB`, running 2 PySR seeds + SymPy simplification + domain checks).
- **Track B:** `SparsePolyODE` (`0.0252 s`, `0.0926 MB`), `PySINDy` (`0.0564 s`, `0.1588 MB`), `COSMOS` (`1.8566 s`, `0.2526 MB`, running 3 weak-form thresholds + trajectory validation).
