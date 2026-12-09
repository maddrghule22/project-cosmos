# Track B: ODE Discovery Workflow

1. Input trajectory dataset is validated for `trajectory_id` and `time` columns and split by complete trajectory IDs (`train_ids = traj_ids[:-1]`, `val_id = traj_ids[-1]`).
2. `WeakFormODEDiscovery` avoids pointwise derivative amplification by integrating candidate polynomial library terms over sub-intervals and solving via STLSQ across thresholds `[1x, 2x, 3x] * config.ode_threshold`.
3. Each candidate system is integrated from `y0_val` on `t_val` (rejecting diverging trajectories with `val_rmse > 1e3`) and evaluated on unseen OOD trajectories (`ood_df`).
4. When physical parameters (e.g., `omega`) are provided, `PhysicsValidationEngine` checks energy conservation over the predicted trajectory.
