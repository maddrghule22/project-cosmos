# Physical Parameter Constraints (V02)

## 1. Model-Assumption-Aware Constraints (`src/cosmos/validation/constraints.py`)
`validate_parameter_constraints` checks parameter bounds (`minimum`, `maximum`, `strict_min`, `strict_max`) attached to specific model assumptions (e.g., passive damping $c \ge 0$, positive spring stiffness $k > 0$, positive $R > 0, C > 0$). Parameters without specified rules return `valid: None` rather than being falsely rejected.

## 2. Observed Results (`results/phase_20/physical_constraints/constraint_checks.csv`)
`4/4` (`100%`) accuracy:
- `valid_passive_damped` (`mass=2.0, k=10.0, c=0.5`): `all_valid=True`
- `negative_damping_passive` (`c=-0.5`): `all_valid=False`
- `negative_resistance` (`R=-10.0`): `all_valid=False`
- `valid_rc` (`R=100.0, C=0.01`): `all_valid=True`
