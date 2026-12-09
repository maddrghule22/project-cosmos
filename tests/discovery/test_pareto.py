import pandas as pd

from cosmos.discovery.algebraic.pareto import extract_pareto_front


def test_extract_pareto_front():
    df = pd.DataFrame([
        {"equation": "a", "complexity": 1, "validation_rmse": 5.0},
        {"equation": "b", "complexity": 3, "validation_rmse": 6.0},  # dominated by a
        {"equation": "c", "complexity": 3, "validation_rmse": 1.0},
        {"equation": "d", "complexity": 5, "validation_rmse": 1.2},  # dominated by c
        {"equation": "e", "complexity": 7, "validation_rmse": 0.1},
    ])
    pf = extract_pareto_front(df)
    assert list(pf["equation"]) == ["a", "c", "e"]
