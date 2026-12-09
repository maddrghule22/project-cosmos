import numpy as np

from cosmos.models.baselines.metrics import evaluate_regression, evaluate_variable_selection


def test_evaluate_regression_perfect():
    y = np.array([1.0, 2.0, 3.0, 4.0])
    m = evaluate_regression(y, y)
    assert m["mae"] == 0.0
    assert m["rmse"] == 0.0
    assert m["r2"] == 1.0


def test_evaluate_variable_selection():
    res = evaluate_variable_selection(["x1", "x2", "z1"], ["x1", "x2"])
    assert res["precision"] == round(2 / 3, 4)
    assert res["recall"] == 1.0
    assert res["f1"] == 0.8
