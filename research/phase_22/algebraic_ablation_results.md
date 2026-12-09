# Algebraic Ablation Results (`experiments/phase_22/results/tables/variant_comparison_algebraic.csv`)

Across `A02`, `A06`, `A07` $\times$ `E0_clean`, `E2_moderate` $\times$ 5 seeds (`n=30` runs per variant):

| Variant | Complexity | Test RMSE | Median OOD RMSE | Recovery Rate | Variable F1 | Stability | Runtime (s) |
|---|---|---|---|---|---|---|---|
| `C0` (Full) | `4.9667` | `0.7410` | `0.3067` | `0.4333` | `0.9191` | `0.8167` | `3.2531` |
| `A1` (No screening) | `4.9667` | `0.7578` | `0.1839` | `0.4000` | **`0.6693`** | `0.8167` | `2.5010` |
| `A2` (No complexity) | **`8.9333`** | **`0.2211`** | **`0.0000`** | **`0.5333`** | `0.9191` | `0.6500` | `2.4174` |
| `A3` (No uncertainty) | `3.6667` | `1.2639` | **`3.0789`** | **`0.0333`** | `0.9191` | `0.5000` | `1.2038` |
| `A4` (No physics) | `4.9667` | `0.7410` | `0.3067` | `0.4333` | `0.9191` | `0.8167` | `2.3138` |
| `A5` (No OOD) | `4.9667` | `0.7410` | `0.3067` | `0.4333` | `0.9191` | `0.8167` | `2.3937` |

See `experiments/phase_22/results/plots/ablation_comparison.png` and `accuracy_vs_complexity.png`.
