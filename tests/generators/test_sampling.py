import numpy as np
import pytest

from cosmos.generators.sampling import sample_inputs


def test_uniform_and_grid_sampling():
    u = sample_inputs({"x": (-2.0, 3.0)}, sample_count=100, method="uniform", seed=42)
    g = sample_inputs({"x": (-2.0, 3.0)}, sample_count=100, method="grid", seed=42)
    assert np.all((u["x"] >= -2.0) & (u["x"] <= 3.0))
    assert np.isclose(g["x"][0], -2.0) and np.isclose(g["x"][-1], 3.0)


def test_invalid_range_rejected():
    with pytest.raises(ValueError):
        sample_inputs({"x": (5.0, 1.0)}, sample_count=10)
