# Input Measurement Noise (Errors-in-Variables) — PROJECT COSMOS (Phase 14)

**Table:** [input_noise_experiments.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_14/algebraic/input_noise_experiments.csv) · **Plot:** [input_noise_comparison.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_14/robustness_plots/input_noise_comparison.png)

| Experiment | Input $x$ Noise | Output $y$ Noise | Clean-Target Test RMSE (5-Seed Mean) |
| --- | --- | --- | --- |
| `N-X01` | `0%` | `10%` | `0.2204` |
| `N-X02` | `1%` | `0%` | `0.0867` |
| `N-X03` | `5%` | `0%` | `0.3144` |
| `N-X04` | `5%` | `5%` | `0.3499` |
| `N-X05` | `10%` | `10%` | `0.8778` |

**Finding:** `5%` input noise alone (`N-X03`: `0.3144`) degrades clean-target recovery more than `10%` output noise alone (`N-X01`: `0.2204`), confirming attenuation bias in errors-in-variables settings.
