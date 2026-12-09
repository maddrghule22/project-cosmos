# Validation Ablation Study (V15, B0–B6)

## 1. Ablation Results (`results/phase_20/ablation/ablation_results.csv`)
Evaluated on 4 physically valid equations and 6 injected invalid equations (`V12`):

| Configuration | FAR | FRR | Validation Accuracy | Mean Overhead (ms) |
|---|---|---|---|---|
| `B0_baseline` (no validation) | `1.0000` | `0.0000` | `0.4000` | `0.000` |
| `B1_dimensional` | `0.3333` | `0.0000` | `0.8000` | `0.979` |
| `B2_constraints` | `0.8333` | `0.0000` | `0.5000` | `0.009` |
| `B3_conservation` | `0.8333` | `0.0000` | `0.5000` | `0.006` |
| `B4_stability` | `1.0000` | `0.0000` | `0.4000` | `2.470` |
| `B5_domain` | `0.8333` | `0.0000` | `0.5000` | `6.482` |
| **`B6_combined`** | **`0.0000`** | **`0.0000`** | **`1.0000`** | **`8.152`** |

## 2. Key Insight
Dimensional analysis (`B1`) alone eliminates 66.7% of invalid candidates (`FAR: 1.0000 -> 0.3333`), while combining all checks (`B6_combined`) achieves `100%` accuracy (`FAR=0.0000, FRR=0.0000`) at only `8.152 ms` per candidate.
