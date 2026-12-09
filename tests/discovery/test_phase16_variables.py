import numpy as np

from cosmos.generators import generate_ode_dataset
from cosmos.preprocessing.irrelevant_features import add_irrelevant_features
from cosmos.preprocessing.correlated_features import (
    add_correlated_redundant,
    add_noisy_proxy,
    add_nonlinear_irrelevant,
)
from cosmos.feature_selection import (
    select_with_lasso,
    select_with_elasticnet,
    select_with_mutual_information,
    select_with_permutation_importance,
    select_ode_variables_sindy,
)
from cosmos.evaluation.variable_selection import compute_selection_metrics
from cosmos.evaluation.selection_stability import compute_selection_stability


def test_feature_generators_and_selectors():
    rng = np.random.default_rng(42)
    X_base = rng.uniform(-3.0, 3.0, size=(300, 2))
    y = 3.0 * X_base[:, 0] + 2.0 * (X_base[:, 1] ** 2)
    X_aug, rel_idx, irrel_idx = add_irrelevant_features(X_base, n_irrelevant=8, seed=42)
    assert X_aug.shape == (300, 10)
    assert rel_idx == [0, 1] and len(irrel_idx) == 8

    names = [f"x{i+1}" for i in range(10)]
    X_tr, X_va = X_aug[:220], X_aug[220:]
    y_tr, y_va = y[:220], y[220:]

    r_las = select_with_lasso(X_tr, y_tr, X_va, y_va, names)
    r_en = select_with_elasticnet(X_tr, y_tr, X_va, y_va, names)
    r_mi = select_with_mutual_information(X_tr, y_tr, names)
    r_pi = select_with_permutation_importance(X_tr, y_tr, X_va, y_va, names)

    for res in [r_las, r_en, r_mi, r_pi]:
        m = compute_selection_metrics(res.selected_variables, ["x1", "x2"], all_vars=names)
        assert m["f1"] >= 0.80, f"{res.method} failed F1: {m}"

    # Correlated, proxy, and nonlinear generators
    Xc = add_correlated_redundant(X_base, source_col=0, n_copies=2)
    Xp = add_noisy_proxy(X_base, source_col=0)
    Xn = add_nonlinear_irrelevant(X_base, source_col=0)
    assert Xc.shape[1] == 4 and Xp.shape[1] == 3 and Xn.shape[1] == 4


def test_ode_variable_selection_and_stability():
    b = generate_ode_dataset("O03", n_trajectories=5, n_points=200, noise_level=0.05, seed=42)
    df = b["df"].copy()
    rng = np.random.default_rng(42)
    df["z1"] = rng.normal(0, 1, size=len(df))
    df["z2"] = rng.normal(0, 1, size=len(df))
    tr_df = df[df["trajectory_id"] < 4]

    res = select_ode_variables_sindy(tr_df, ["x", "v", "z1", "z2"], true_state_count=2, threshold=0.15)
    m = compute_selection_metrics(res.selected_variables, ["x", "v"])
    assert m["f1"] == 1.0

    stab = compute_selection_stability([["x1", "x2"], ["x1", "x2"], ["x1", "x2", "x3"]])
    assert 0.7 < stab["mean_jaccard"] < 1.0
