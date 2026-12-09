"""Addendum Phase 14 experiments: Outlier noise, D00-D03 denoising, and 6-benchmark 10% noise."""

import os
import time
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from cosmos.generators import get_algebraic_spec
from cosmos.preprocessing.noise import add_gaussian_noise, outlier_noise
from cosmos.preprocessing.denoising import moving_average, savitzky_golay, smoothing_spline
from cosmos.discovery.algebraic.robust_search import run_pysr_with_loss

ROOT = Path(r"c:\Users\darsh\OneDrive\Desktop\project cosmos")
os.chdir(ROOT)
SEEDS = [0, 1, 2, 3, 4]


def main():
    # 1. Outlier contamination (p=0.05, mag=5.0) on A02: Direct L2 vs HuberLoss
    out_rows = []
    for loss_name, loss_str in [("L2", "L2DistLoss()"), ("Huber", "HuberLoss(1.0)")]:
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            x = rng.uniform(-5.0, 5.0, 300)
            y_clean = 2.0 * x**2 + 3.0 * x + 1.0
            y_obs = outlier_noise(add_gaussian_noise(y_clean, 0.05, np.random.default_rng(seed + 10)),
                                  probability=0.05, magnitude=5.0, rng=np.random.default_rng(seed + 20))
            X = x.reshape(-1, 1)
            X_tr, X_tmp, y_tr, y_tmp, _, yc_tmp = train_test_split(X, y_obs, y_clean, test_size=0.4, random_state=seed)
            X_va, X_te, y_va, _, _, yc_te = train_test_split(X_tmp, y_tmp, yc_tmp, test_size=0.5, random_state=seed)
            t0 = time.perf_counter()
            res = run_pysr_with_loss(
                X_tr, y_tr, X_va, y_va, X_te, yc_te, ["x"],
                elementwise_loss=loss_str, niterations=12, populations=4, population_size=25, seed=seed,
                output_dir=f"results/phase_14/algebraic/ckpt_outlier_{loss_name}_s{seed}",
            )
            res["runtime_s"] = round(time.perf_counter() - t0, 3)
            out_rows.append({"loss": loss_name, "seed": seed, **res})
    df_out = pd.DataFrame(out_rows)
    df_out.to_csv("results/phase_14/algebraic/outlier_noise_results.csv", index=False)
    print("Outlier comparison:\n", df_out.groupby("loss")[["test_rmse", "runtime_s"]].mean())

    # 2. D00..D03 Denoising comparison at 10% Gaussian noise on A02
    den_rows = []
    for d_id in ["D00_none", "D01_moving_avg", "D02_savgol", "D03_spline"]:
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            x = rng.uniform(-5.0, 5.0, 300)
            y_clean = 2.0 * x**2 + 3.0 * x + 1.0
            y_obs = add_gaussian_noise(y_clean, 0.10, np.random.default_rng(seed + 30))
            X = x.reshape(-1, 1)
            X_tr, X_tmp, y_tr, y_tmp, _, yc_tmp = train_test_split(X, y_obs, y_clean, test_size=0.4, random_state=seed)
            X_va, X_te, y_va, _, _, yc_te = train_test_split(X_tmp, y_tmp, yc_tmp, test_size=0.5, random_state=seed)
            # Apply denoising on sorted training data
            order = np.argsort(X_tr[:, 0])
            X_fit = X_tr[order]
            y_fit = y_tr[order]
            if d_id == "D01_moving_avg":
                y_fit = moving_average(y_fit, window=7)
            elif d_id == "D02_savgol":
                y_fit = savitzky_golay(y_fit, window=15, polynomial_order=2)
            elif d_id == "D03_spline":
                y_fit = smoothing_spline(X_fit[:, 0], y_fit)
            res = run_pysr_with_loss(
                X_fit, y_fit, X_va, y_va, X_te, yc_te, ["x"],
                niterations=12, populations=4, population_size=25, seed=seed,
                output_dir=f"results/phase_14/algebraic/ckpt_{d_id}_s{seed}",
            )
            den_rows.append({"method": d_id, "seed": seed, **res})
    df_den = pd.DataFrame(den_rows)
    df_den.to_csv("results/phase_14/algebraic/denoising_d00_d03_results.csv", index=False)
    print("\nDenoising D00-D03:\n", df_den.groupby("method")[["test_rmse", "complexity"]].mean())

    # 3. 6 benchmarks (A01, A02, A03, A04, A05, A07) at 10% Gaussian noise (5 seeds)
    b6_rows = []
    for aid in ["A01", "A02", "A03", "A04", "A05", "A07"]:
        spec = get_algebraic_spec(aid)
        ops_u = ["square", "sin", "cos", "exp", "sqrt"]
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            low, high = spec.train_domain["x"]
            x = rng.uniform(low, high, 300)
            y_clean = spec.func({"x": x})
            y_obs = add_gaussian_noise(y_clean, 0.10, np.random.default_rng(seed + 40))
            X = x.reshape(-1, 1)
            X_tr, X_tmp, y_tr, y_tmp, _, yc_tmp = train_test_split(X, y_obs, y_clean, test_size=0.4, random_state=seed)
            X_va, X_te, y_va, _, _, yc_te = train_test_split(X_tmp, y_tmp, yc_tmp, test_size=0.5, random_state=seed)
            t0 = time.perf_counter()
            res = run_pysr_with_loss(
                X_tr, y_tr, X_va, y_va, X_te, yc_te, ["x"],
                binary_operators=["+", "-", "*", "/"], unary_operators=ops_u,
                niterations=12, populations=4, population_size=25, seed=seed,
                output_dir=f"results/phase_14/algebraic/ckpt_b6_{aid}_s{seed}",
            )
            res["runtime_s"] = round(time.perf_counter() - t0, 3)
            b6_rows.append({"dataset_id": aid, "seed": seed, **res})
    df_b6 = pd.DataFrame(b6_rows)
    df_b6.to_csv("results/phase_14/algebraic/six_benchmarks_10pct_noise.csv", index=False)
    print("\n6 Benchmarks @ 10% Noise:\n", df_b6.groupby("dataset_id")[["test_rmse", "complexity", "runtime_s"]].mean())


if __name__ == "__main__":
    main()
