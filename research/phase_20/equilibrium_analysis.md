# Equilibrium Analysis (V05)

## 1. Implementation (`src/cosmos/validation/equilibrium.py`)
`find_equilibria(equations, variables)` solves $f(x^*) = 0$ symbolically for both scalar and multidimensional autonomous ODEs.

## 2. Observed Results (`results/phase_20/equilibrium/equilibrium_checks.csv`)
- `decay` (`[-0.5*x]`): `[{"x": "0.0"}]`
- `damped_oscillator` (`[v, -0.4*v - 4*x]`): `[{"v": "0.0", "x": "0.0"}]`
- `double_well` (`[x - x**3]`): `[{"x": "-1"}, {"x": "0"}, {"x": "1"}]`
