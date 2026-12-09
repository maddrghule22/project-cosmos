# Combined Noise and Missingness — PROJECT COSMOS (Phase 15)

**Table:** [combined_noise_missingness.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_15/metrics/combined_noise_missingness.csv) · **Plot:** [combined_noise_missingness.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_15/plots/combined_noise_missingness.png)

| ID | Noise | Missingness | Clean-Target Test RMSE (5-Seed Mean) |
| --- | --- | --- | --- |
| `C01` | `5%` | `5%` | `0.0934` |
| `C02` | `5%` | `20%` | `0.1052` |
| `C03` | `10%` | `10%` | `0.2051` |
| `C04` | `10%` | `30%` | `0.2217` |
| `C05` | `20%` | `10%` | `0.4700` |
| `C06` | `20%` | `30%` | `0.5543` |
| `C07` | `30%` | `40%` | `1.3384` |

Noise dominates degradation at low-to-moderate missingness when using observed-only subsets, while severe combined imperfections (`C07`: `30%` noise + `40%` missing) compound error to `1.3384`.
