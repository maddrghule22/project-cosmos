# Track A: Algebraic Discovery Workflow

1. Input dataset `{"df": DataFrame, "ood_df": optional DataFrame}` is validated for target column `y` and split 60/20/20 into train, validation, and untouched test sets.
2. `mutual_info_regression` is fitted on `X_train, y_train` only, retaining variables with normalized score $\ge 0.05$.
3. `COSMOSPySREngine` runs across `config.seeds` using only the selected variables.
4. Discovered expressions are simplified via `sp.simplify`, deduplicated, and scored for multi-seed stability.
5. Surviving candidates pass through `PhysicsValidationEngine`, 3-layer Pareto/evidence selection, and final evaluation on untouched test and OOD splits.
