# Final Experimental Results Summary

- **Phase 18 (OOD):** `PySR` achieved `0.00000` median OOD RMSE on polynomial, trigonometric, and exponential benchmarks; `WeakFormODEDiscovery` bounded harmonic energy drift at `0.01225` over $t \in [0, 30]$.
- **Phase 20 (Physics Validation):** `B6_combined` reduced false acceptance of invalid equations from `1.0000` (`B0`) to `0.0000` with `0.0000` false rejection (`8.152 ms`/candidate).
- **Phase 22 (Ablations):** Removing variable screening dropped Variable F1 (`0.9191 -> 0.6693`, $p=0.00009$); removing multi-seed uncertainty collapsed recovery (`0.4333 -> 0.0333`, $p=0.00013$); removing complexity selection inflated size (`4.97 -> 8.93`, $p<10^{-5}$).
- **Phase 23 (Benchmarks):** On Track B ODEs (`n=60`), `COSMOS` achieved `1.0000` recovery vs `0.7333` (`PySINDy`) and `0.9667` (`SparsePolyODE`). On Track A (`n=70`), `COSMOS` outperformed `PolyLasso` and `RandomForest`, while standalone `PySR` led clean recovery (`0.9429` vs `0.7429`).
