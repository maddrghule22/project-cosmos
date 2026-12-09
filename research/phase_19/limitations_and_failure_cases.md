# Phase 19 Limitations & Failure Cases

1. **Conformal OOD Undercoverage (`U13`):** Split-conformal coverage dropped from `0.953` (in-domain) to `0.818` under distribution shift (`noise_plus_ood`) because exchangeability no longer holds.
2. **String-Level Stability Sensitivity (`U02`):** Without rounding floating-point constants to canonical precision, algebraically similar PySR fits (`0.99999994` vs `1.0`) appear as distinct structures (`selection_frequency = 0.2`).
3. **Narrow-Domain Ambiguity (`U04`):** Competing functions ($x$, $x-x^3/6$, $\sin x$) are indistinguishable on `[-0.2, 0.2]`.
