# ODE Ablation Results (`experiments/phase_22/results/tables/variant_comparison_ode.csv`)

Across `O01`, `O03`, `O04` $\times$ `E0_clean`, `E1_mild` $\times$ 5 seeds (`n=30` runs per variant):

| Variant | Complexity Mean | Physical Violation / Failure Rate | Runtime Mean (s) |
|---|---|---|---|
| `C0` | `1.9333` | `0.0333` | `0.8530` |
| `A2` | `1.9333` | `0.0333` | `0.4949` |
| `A3` | `1.9333` | `0.0333` | `0.5239` |
| `A4` | `1.9333` | `0.0333` | `0.5128` |
| `A5` | `1.9333` | `0.0333` | `0.2545` |

One noisy run (`1/30`, `3.33%`) failed to produce a stable ODE candidate (`FAILED_NO_STABLE_CANDIDATE`, logged in `ode_ablation_raw.csv`), while all 29/30 successful runs converged to identical sparse weak-form equations across variants.
