"""Noise characteristics and SNR analysis across noise levels."""

from typing import Dict, List
import numpy as np
import pandas as pd

from cosmos.generators import ALGEBRAIC_BENCHMARKS, generate_algebraic_dataset


def analyze_noise_sweep(
    dataset_ids: List[str] | None = None,
    noise_levels: List[float] = [0.01, 0.05, 0.10, 0.20, 0.30],
    seed: int = 42,
) -> pd.DataFrame:
    """Evaluate empirical noise mean, std, and SNR (dB) on algebraic benchmarks."""
    if dataset_ids is None:
        dataset_ids = list(ALGEBRAIC_BENCHMARKS.keys())
    rows: List[Dict] = []
    for aid in dataset_ids:
        for nl in noise_levels:
            bundle = generate_algebraic_dataset(aid, sample_count=500, noise_level=nl, seed=seed)
            df = bundle["df"]
            y_clean = df["y_clean"].to_numpy()
            eps = df["y"].to_numpy() - y_clean
            sig_var = float(np.var(y_clean))
            noise_var = float(np.var(eps))
            snr_db = float(10.0 * np.log10(sig_var / noise_var)) if noise_var > 0 else np.inf
            rows.append({
                "dataset_id": aid,
                "configured_noise_pct": int(nl * 100),
                "noise_mean": round(float(np.mean(eps)), 5),
                "noise_std": round(float(np.std(eps)), 5),
                "signal_std": round(float(np.std(y_clean)), 5),
                "snr_db": round(snr_db, 2),
            })
    return pd.DataFrame(rows)
