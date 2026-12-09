# Equation Discovery Results — PROJECT COSMOS (Phase 12)

**Table:** [clean_benchmarks.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_12/metrics/clean_benchmarks.csv)

| ID | Ground Truth | Normalized Discovered Equation | Complexity | Test RMSE | Recovered? | Runtime (s) |
| --- | --- | --- | --- | --- | --- | --- |
| **A01** | `3*x + 5` | `3.0*x + 5.0` | `7` | `0.00000` | **Yes** (exact) | `14.30` (incl. JIT) |
| **A02** | `2*x**2 + 3*x + 1` | `3.0*x + 2.0*square(x) + 1.000000075` | `17` | `7.50e-08` | **Yes** (equiv) | `2.42` |
| **A03** | `sin(x)` | `sin(x)` | `2` | `0.00000` | **Yes** (exact) | `3.40` |
| **A04** | `exp(-0.5*x)` | `1.0*sqrt(exp(-x))` | `5` | `2.61e-17` | **Yes** (equiv) | `2.52` |
| **A05** | `1/(x + 2)` | `0.03898*sin(x) + 0.17806 + 0.33208*exp(-x)` | `13` | `0.03359` | **No** | `2.36` |
| **A07** | `x**2 + 0.5*sin(x)` | `1.0*x**2 + 0.49999997*sin(x)` | `8` | `1.92e-08` | **Yes** (equiv) | `2.89` |

**Summary:** `5/6` (`83.3%`) clean benchmarks recovered exact or mathematically equivalent laws, exceeding the `80%` initial target.
