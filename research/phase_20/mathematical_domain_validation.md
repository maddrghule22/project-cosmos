# Mathematical Domain & Numerical Validity (V07)

## 1. Implementation (`src/cosmos/validation/domain.py`)
`analyze_expression_domain` computes symbolic singularities and the intersection of `continuous_domain` with the requested evaluation interval, while `check_numerical_stability` evaluates finite/overflow behavior (`max_abs < 1e12`, `n_nonfinite == 0`).

## 2. Observed Results (`results/phase_20/domain_validation/domain_checks.csv`)
| Case | Expr | Domain | `fully_valid_on_domain` | `numerically_stable` | `max_abs` |
|---|---|---|---|---|---|
| `pole_in_domain` | `1/(x - 2)` | `(-5, 5)` | `False` | `True` | `66.33` |
| `pole_outside_domain` | `1/(x - 2)` | `(-5, 1)` | `True` | `True` | `1.00` |
| `sqrt_negative_domain` | `sqrt(x)` | `(-2, 4)` | `False` | `False` | `2.00` |
| `sqrt_valid_domain` | `sqrt(x)` | `(0, 4)` | `True` | `True` | `2.00` |
| `exp_overflow` | `exp(1000*x)` | `(0, 2)` | `True` | `False` | `3.418e+305` |
| `rc_valid` | `-V/(100*0.01)` | `(-10, 10)` | `True` | `True` | `10.00` |

This cleanly separates symbolic domain restrictions from floating-point overflow.
