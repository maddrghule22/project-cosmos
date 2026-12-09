import numpy as np
import pytest

from cosmos.generators.missingness import apply_random_missingness, apply_block_missingness


def test_random_missingness_fraction():
    y = np.ones(2000)
    obs, mask = apply_random_missingness(y, missing_fraction=0.2, seed=42)
    frac_missing = 1.0 - float(np.mean(mask))
    assert abs(frac_missing - 0.2) < 0.03
    assert np.all(np.isnan(obs[~mask]))
    assert np.all(obs[mask] == 1.0)


def test_block_missingness():
    y = np.arange(200, dtype=float)
    obs, mask = apply_block_missingness(y, missing_fraction=0.2, block_length=10, seed=42)
    assert 0.15 <= (1.0 - np.mean(mask)) <= 0.30
    assert np.all(np.isnan(obs[~mask]))


def test_invalid_missing_fraction():
    with pytest.raises(ValueError):
        apply_random_missingness(np.ones(10), missing_fraction=1.2)
