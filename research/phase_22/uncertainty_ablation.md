# Uncertainty Estimation Ablation (`A3` vs `C0`)

- **RQ22.3:** *Does uncertainty estimation improve candidate reliability?*
- **Observed impact:** Removing multi-seed uncertainty estimation (`A3`, single seed) caused:
  - Numeric recovery rate to collapse from **`0.4333`** (`C0`) to **`0.0333`** ($\Delta = -0.4000$, $p = 0.00013$).
  - Median OOD RMSE to worsen 10x from **`0.3067`** (`C0`) to **`3.0789`** (`A3`).
  - Stability score to drop from `0.8167` to `0.5000`.
- **Cost:** Multi-seed uncertainty adds `+2.0493 s` per run ($p = 0.00243$), making it the highest-value, highest-leverage component in Track A.
