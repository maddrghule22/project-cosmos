import numpy as np
import pytest

from cosmos.generators.algebraic import generate_polynomial, load_and_generate_algebraic


def test_generate_polynomial_clean_and_noisy():
    res = generate_polynomial(sample_count=500, x_range=(-5.0, 5.0), noise_level=0.0, seed=42)
    expected = 2.0 * (res["x"] ** 2) + 3.0 * res["x"] + 1.0
    assert np.allclose(res["y_true"], expected, atol=1e-12)
    assert np.allclose(res["y_observed"], expected, atol=1e-12)


def test_load_and_generate_algebraic_yaml():
    bundle = load_and_generate_algebraic("configs/datasets/algebraic_A02.yaml")
    obs = bundle["observations_df"]
    gt = bundle["ground_truth_df"]
    assert len(obs) == 1000
    assert len(gt) == 1000
    assert set(["sample_id", "x", "z1", "z2", "y_observed", "observed_mask", "split"]).issubset(obs.columns)
    assert bundle["equation_json"]["ground_truth_available"] is True


def test_invalid_domain_rejected():
    from cosmos.generators.algebraic import generate_algebraic_dataset
    with pytest.raises(ValueError):
        generate_algebraic_dataset("A08", use_ood_domain=False, noise_level=1.5)
