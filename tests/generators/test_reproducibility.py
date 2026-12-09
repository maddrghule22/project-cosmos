import numpy as np

from cosmos.generators.algebraic import generate_polynomial
from cosmos.generators.ode import load_and_generate_ode


def test_polynomial_reproducibility():
    a = generate_polynomial(seed=42)
    b = generate_polynomial(seed=42)
    assert (a["x"] == b["x"]).all()
    assert (a["y_observed"] == b["y_observed"]).all()

    c = generate_polynomial(seed=99)
    assert not np.allclose(a["x"], c["x"])


def test_ode_config_reproducibility():
    b1 = load_and_generate_ode("configs/datasets/ode_O03.yaml")
    b2 = load_and_generate_ode("configs/datasets/ode_O03.yaml")
    assert b1["trajectories_df"].equals(b2["trajectories_df"])
