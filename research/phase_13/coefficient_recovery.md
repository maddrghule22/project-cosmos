# Coefficient Recovery — PROJECT COSMOS (Phase 13)

Implemented in [coefficients.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/equations/coefficients.py):
- `extract_polynomial_coefficients` extracts ordered polynomial coefficients via `sp.Poly`.
- `coefficient_recovery_error` computes $E_c = \|\mathbf{c}_d - \mathbf{c}_g\|_2 / (\|\mathbf{c}_g\|_2 + \epsilon)$.
- Verified on Phase 12's discovered `A02` equation (`results/phase_13/coefficient_analysis/A02_coeff_recovery.json`).
