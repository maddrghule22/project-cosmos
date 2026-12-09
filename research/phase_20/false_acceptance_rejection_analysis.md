# False Acceptance & False Rejection Analysis (V12)

## 1. Injected Invalid Candidates Rejected by `B6_combined`
1. `bad_dim_mv` (`F = m*v`): caught by dimensional analysis (`B1`).
2. `bad_dim_harmonic` (`a = -omega*x`): caught by dimensional analysis (`B1`).
3. `bad_trig_dim` (`x = sin(x)` where `x` has length units): caught by transcendental dimensionless-argument rule (`B1`).
4. `bad_constraint_neg_R` (`R = -50.0`): caught by parameter constraints (`B2`).
5. `bad_domain_pole` (`1/(x - 1)` on `[-2, 2]`): caught by singularity/domain check (`B5`).
6. `bad_conservation_drift` (`relative_drift = 0.45`): caught by conservation check (`B3`).

## 2. False Rejection Rate (`FRR = 0.0000`)
All 4 valid equations (`valid_harmonic`, `valid_harmonic_alt`, `valid_rc`, `valid_pendulum`) passed every stage without false rejection.
