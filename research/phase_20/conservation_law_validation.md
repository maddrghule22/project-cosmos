# Conservation Law & Dissipation Validation (V03, V04, V09–V11)

## 1. Implementation (`src/cosmos/validation/conservation.py` & `src/cosmos/physics/conservation_laws.py`)
Conservation checks are only applied when the physical assumptions warrant them (e.g., ideal harmonic oscillator conserves mechanical energy, whereas passive damped oscillator dissipates energy).

## 2. Observed Results (`results/phase_20/conservation/conservation_checks.csv`)
| Experiment | Benchmark | Metric | Observed Value | Outcome |
|---|---|---|---|---|
| `V03_harmonic_energy` | `P01_harmonic` | `relative_drift` | `4.23e-10` | `conserved=True` |
| `V04_damped_dissipation` | `P02_damped` | `net_energy_drop` | `1.994947` (`max_step_increase=-3.27e-07`) | `dissipative=True` |
| `V10_projectile_px` | `P03_projectile` | `relative_drift` | `0.0` | `conserved=True` |
| `V09_pendulum_energy` | `P05_pendulum` | `relative_drift` | `3.09e-10` | `conserved=True` |
| `V11_central_force_Lz` | `P06_gravitation` | `relative_drift` | `5.74e-10` | `conserved=True` |
