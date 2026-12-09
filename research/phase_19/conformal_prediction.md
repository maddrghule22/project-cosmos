# Conformal Prediction (`U07`, `U12`, `U13`)

From `results/phase_19/conformal_calibration/calibration_metrics.csv` (nominal `95%` coverage, 5 seeds):

| Condition | Empirical Coverage | Coverage Error | Mean Interval Width |
|---|---|---|---|
| `clean_id` | `0.953` | `+0.003` | `0.4788` |
| `high_noise_id` | `0.950` | `0.000` | `1.9154` |
| `missing_25pct_id` | `0.960` | `+0.010` | `0.4614` |
| `noise_plus_ood` | **`0.818`** | **`-0.132`** | `0.4788` |

When exchangeability holds (`id` conditions), empirical coverage matches nominal `0.95` (`0.950`–`0.960`). Under OOD distribution shift (`noise_plus_ood`), coverage degrades to `0.818`, confirming that split-conformal intervals are not OOD-calibrated without covariate-shift weighting.
