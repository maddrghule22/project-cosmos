import pandas as pd

from cosmos.discovery.algebraic.candidate_evaluator import select_validation_candidate


def test_select_validation_candidate_tolerance():
    df = pd.DataFrame([
        {"equation": "x", "complexity": 1, "validation_rmse": 2.0},
        {"equation": "2*x**2 + 3*x + 1", "complexity": 7, "validation_rmse": 0.100},
        {"equation": "2*x**2 + 3*x + 1 + 0.001*sin(x)", "complexity": 12, "validation_rmse": 0.098},
    ])
    # 0.100 <= 1.05 * 0.098 = 0.1029 -> picks simpler complexity 7
    chosen = select_validation_candidate(df, tolerance=1.05)
    assert chosen["complexity"] == 7
    assert chosen["equation"] == "2*x**2 + 3*x + 1"
