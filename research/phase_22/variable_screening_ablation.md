# Variable Screening Ablation (`A1` vs `C0`)

- **RQ22.1:** *Does variable screening improve equation recovery?*
- **Observed impact:** Removing mutual-information variable screening (`A1`) caused `variable_f1` to drop from `0.9191` (`C0`) to `0.6693` ($\Delta = -0.2498$, $p = 0.00009$).
- **Under `E2_moderate` (5 irrelevant variables, 10% noise, 10% missingness):** `A1` `variable_f1` fell to `0.3386` (vs `0.8381` for `C0`), and numeric recovery dropped from `0.1333` (`C0`) to `0.0667` (`A1`).
- **Conclusion:** Variable screening is essential whenever irrelevant variables are present.
