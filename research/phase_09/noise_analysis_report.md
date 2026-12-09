# Noise Analysis Report — PROJECT COSMOS (Phase 09)

**Source:** `04_noise_analysis.ipynb` · [noise_snr_sweep.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_09/tables/noise_snr_sweep.csv) · [noise_snr_curves.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_09/figures/noise_snr_curves.png)

## Findings

- **SNR Scaling:** Because additive Gaussian noise is scaled to $\sigma s_y$, SNR follows $\approx -20 \log_{10}(\sigma)\,\text{dB}$ consistently across all 8 algebraic benchmarks:
  - `1%` noise $\rightarrow \sim 40\,\text{dB}$
  - `5%` noise $\rightarrow \sim 26\,\text{dB}$
  - `10%` noise $\rightarrow \sim 20\,\text{dB}$
  - `20%` noise $\rightarrow \sim 14\,\text{dB}$
  - `30%` noise $\rightarrow \sim 10.5\,\text{dB}$
- **ODE Derivative Noise Amplification:** See [trajectory_analysis_report.md](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_09/trajectory_analysis_report.md) — under `20%` noise at `dt = 0.02 s`, central finite-difference RMSE on `O01` reaches `16.73057` vs `4.08985` with Savitzky-Golay.
