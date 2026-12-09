import numpy as np
import pytest

from cosmos.preprocessing.missing_data import (
    random_missingness,
    block_missingness,
    variable_missingness,
    trajectory_missingness,
    mar_missingness,
    mnar_missingness,
)
from cosmos.preprocessing.imputation import (
    mean_imputation,
    median_imputation,
    linear_interpolation,
    spline_interpolation,
    evaluate_imputation_quality,
)


def test_missingness_patterns_and_masks():
    rng = np.random.default_rng(42)
    X = np.arange(200, dtype=float).reshape(100, 2)

    xr, mr = random_missingness(X, 0.2, rng)
    assert np.all(np.isnan(xr[mr]))
    assert 0.1 < mr.mean() < 0.3

    xb, mb = block_missingness(X, 0.2, rng)
    assert np.all(np.isnan(xb[mb])) and mb.sum() == 40

    xv, mv = variable_missingness(X, column=1, missing_fraction=0.2, rng=rng)
    assert mv[:, 0].sum() == 0 and mv[:, 1].sum() == 20

    xt, mt = trajectory_missingness(X, 20, 40)
    assert mt[20:40].all() and not mt[:20].any()

    ymar, mmar = mar_missingness(X[:, 1], X[:, 0], 0.2, rng)
    assert np.all(np.isnan(ymar[mmar]))

    ymnar, mmnar = mnar_missingness(X[:, 0], 0.2)
    assert abs(mmnar.mean() - 0.2) <= 0.02


def test_imputation_and_quality_evaluation():
    t = np.linspace(0, 5, 100)
    y = 2.0 * np.exp(-0.5 * t)
    rng = np.random.default_rng(42)
    y_miss, mask = random_missingness(y, 0.2, rng)
    # Keep endpoints observed so interpolation is strictly interior
    y_miss[0], y_miss[-1] = y[0], y[-1]
    mask[0], mask[-1] = False, False

    y_lin = linear_interpolation(t, y_miss)
    y_spl = spline_interpolation(t, y_miss)
    q_lin = evaluate_imputation_quality(y, y_lin, mask)
    q_spl = evaluate_imputation_quality(y, y_spl, mask)
    assert q_spl["imp_rmse"] < q_lin["imp_rmse"]

    # Mean & median train-only fit
    X = y_miss.reshape(-1, 1)
    X_mean, imp = mean_imputation(X[:80])
    X_test_imp = imp.transform(X[80:])
    assert np.isfinite(X_mean).all() and np.isfinite(X_test_imp).all()
    X_med, _ = median_imputation(X[:80])
    assert np.isfinite(X_med).all()
