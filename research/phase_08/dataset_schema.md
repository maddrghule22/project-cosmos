# Dataset Schema — PROJECT COSMOS (Phase 08)

## 1. Algebraic Dataset Format (`data/synthetic/algebraic/<ID>/`)
- `observations.csv`: Columns `<var_1>, ..., <var_d>, [dummy_1, ...], y, y_clean`
- `equation.json`: `dataset_id`, `name`, `equation`, `sympy_expression`, `variables`, `constants`
- `metadata.json`: `dataset_id`, `track`, `difficulty`, `train_domain`, `ood_domain`, `units`, `dummy_variables`, `source`
- `generation_config.yaml`: `dataset_id`, `sample_count`, `noise_level`, `missing_rate`, `n_dummy_vars`, `seed`, `use_ood_domain`

## 2. ODE Dataset Format (`data/synthetic/ode/<ID>/`)
- `trajectories.csv`: Columns `trajectory_id, time, <state_1>, <state_1>_clean, ...`
- `initial_conditions.csv`: `trajectory_id` and initial state values (`x0`, `v0`, etc.)
- `equation.json`: `dataset_id`, `name`, `original_equation` (preserves 2nd-order form), `first_order_form`, `state_variables`, `units`
- `parameters.json`: Exact parameter dictionary
- `generation_config.yaml`: `dataset_id`, `n_trajectories`, `n_points`, `noise_level`, `missing_rate`, `seed`, `solver` (`method`, `rtol`, `atol`), `time_interval`
