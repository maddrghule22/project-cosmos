# Component Interaction Analysis

From `experiments/phase_22/results/tables/variant_comparison_algebraic.csv`:

| Interaction Variant | Complexity | Test RMSE | Median OOD RMSE | Recovery Rate | Variable F1 | Runtime (s) |
|---|---|---|---|---|---|---|
| `C0` (All enabled) | `4.9667` | `0.7410` | `0.3067` | `0.4333` | `0.9191` | `3.2531` |
| `I_no_comp_unc` | `8.5000` | `0.2209` | `0.0000` | `0.5667` | `0.9191` | `1.3936` |
| `I_no_var_comp` | `8.7667` | `0.2203` | `0.0000` | `0.5667` | `0.6693` | `2.5623` |
| `I_no_phys_ood` | `4.9667` | `0.7410` | `0.3067` | `0.4333` | `0.9191` | `2.3562` |
| `I_no_var_unc` | `3.7333` | `1.1607` | `0.7030` | **`0.0000`** | `0.6693` | `1.2823` |

- **Critical Interaction (`I_no_var_unc`):** Removing both variable screening and uncertainty estimation drives numeric recovery to **`0.0000`** (`0/30`!).
- **Complexity + Uncertainty Interaction (`I_no_comp_unc`):** Removing both complexity selection and uncertainty yields `0.5667` recovery (`0.2209` test RMSE) at `8.50` complexity—confirming that `C0`'s aggressive complexity penalty, not uncertainty, caused the underfitting gap vs `A2`.
