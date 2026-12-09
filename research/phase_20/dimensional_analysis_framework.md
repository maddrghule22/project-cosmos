# Dimensional Analysis Framework (V01)

## 1. Representation (`src/cosmos/validation/dimensions.py`)
`Dimension(mass, length, time, current, temperature)` uses exact `fractions.Fraction` exponents so both integer and rational powers (e.g., `LENGTH.power(0.5)`) are supported without floating-point drift.

## 2. Enforced Rules
- Addition/subtraction require identical dimensions.
- Multiplication/division add/subtract exponents; powers scale exponents.
- Arguments of transcendental functions (`sin`, `cos`, `tan`, `exp`, `log`) must be `DIMENSIONLESS`.
- Both sides of an equation (`LHS == RHS`) must match.

## 3. Observed Results (`results/phase_20/dimensional_analysis/dimensional_checks.csv`)
`9/9` (`100%`) accuracy across:
- Valid: `F = m*a`, `a = -omega**2*x`, `dV_dt = -V/(R*C)`, `alpha_ang = -(g/L)*sin(theta)`, `F = -G*M*m/r**2`, `th = sin(th)`.
- Invalid (rejected): `F = m*v`, `F = m*a + m*v`, `x = x*sin(x)`.
