import numpy as np
import pytest

from cosmos.discovery.algebraic.pysr_engine import COSMOSPySREngine


def test_pysr_engine_rejects_nan():
    engine = COSMOSPySREngine(niterations=2, populations=2, population_size=10)
    X = np.array([[1.0], [np.nan], [3.0]])
    y = np.array([1.0, 2.0, 3.0])
    with pytest.raises(ValueError, match="non-finite"):
        engine.fit(X, y)


def test_pysr_engine_smoke_fit(tmp_path):
    rng = np.random.default_rng(42)
    X = rng.uniform(-2.0, 2.0, size=(60, 1))
    y = 3.0 * X[:, 0] + 5.0
    engine = COSMOSPySREngine(
        niterations=5,
        populations=2,
        population_size=25,
        procs=0,
        binary_operators=["+", "-", "*"],
        unary_operators=[],
        random_state=42,
        output_directory=tmp_path,
    )
    engine.fit(X, y, variable_names=["x"])
    eqs = engine.get_equations()
    assert len(eqs) >= 1
    preds = engine.predict(X)
    rmse = float(np.sqrt(np.mean((y - preds) ** 2)))
    assert rmse < 0.1
