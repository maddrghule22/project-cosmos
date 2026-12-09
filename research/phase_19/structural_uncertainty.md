# Structural Uncertainty (`U03`, `U04`)

On narrow domain $x \in [-0.2, 0.2]$ (`competing_equations.csv`):
- `E1_linear` ($x$): narrow RMSE `0.000556`, wide OOD RMSE `1.217836`
- `E2_taylor3` ($x - x^3/6$): narrow RMSE `0.000001`, wide OOD RMSE `0.523179`
- `E3_sin` ($\sin x$): narrow RMSE `0.000000`, wide OOD RMSE `0.000000`

`compute_structural_ambiguity` flagged `ambiguous_narrow = True` (`n_plausible_narrow = 2`), demonstrating why narrow-domain fits require preserving competing hypotheses.
