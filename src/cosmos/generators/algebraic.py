"""Engine A: Algebraic function generator for PROJECT COSMOS."""

import json
from pathlib import Path
from typing import Any, Dict
import numpy as np
import pandas as pd
import sympy as sp
import yaml

from .base import validate_algebraic_config
from .benchmark_registry import get_algebraic_spec
from .metadata import build_algebraic_equation_json, build_generation_metadata
from .missingness import apply_missingness
from .noise import apply_noise
from .sampling import sample_inputs
from .splitting import split_algebraic_dataset


def generate_polynomial(
    sample_count: int = 1000,
    x_range: tuple[float, float] = (-5.0, 5.0),
    noise_level: float = 0.0,
    seed: int = 42,
) -> Dict[str, Any]:
    """Generate clean and noisy observations for y = 2*x**2 + 3*x + 1."""
    rng = np.random.default_rng(seed)
    x = rng.uniform(x_range[0], x_range[1], sample_count)
    y_true = 2.0 * (x ** 2) + 3.0 * x + 1.0
    noise_std = noise_level * float(np.std(y_true))
    noise = rng.normal(0.0, noise_std, sample_count)
    y_observed = y_true + noise
    return {
        "x": x,
        "y_true": y_true,
        "y_observed": y_observed,
        "equation": "2*x**2 + 3*x + 1",
        "seed": seed,
    }


def generate_algebraic_from_config(cfg: Dict[str, Any]) -> Dict[str, Any]:
    """Generate a complete Phase 10 algebraic dataset bundle from YAML/dict config."""
    validate_algebraic_config(cfg)
    ds_id = cfg["dataset"]["id"]
    spec = get_algebraic_spec(ds_id)

    sampling_cfg = cfg.get("sampling", {})
    method = str(sampling_cfg.get("method", "uniform"))
    n_samples = int(sampling_cfg.get("sample_count", 1000))
    ranges = sampling_cfg.get("ranges", spec.train_domain)
    ranges_tuples = {v: (float(ranges[v][0]), float(ranges[v][1])) for v in spec.variables}

    noise_cfg = cfg.get("noise", {"type": "gaussian", "level": 0.0})
    noise_type = str(noise_cfg.get("type", "gaussian"))
    noise_level = float(noise_cfg.get("level", 0.0))

    miss_cfg = cfg.get("missing", {"type": "random", "fraction": 0.0})
    miss_type = str(miss_cfg.get("type", "random"))
    miss_frac = float(miss_cfg.get("fraction", 0.0))

    n_dummy = int(cfg.get("irrelevant_variables", {}).get("count", 0))
    base_seed = int(cfg.get("reproducibility", {}).get("seed", 42))
    seeds = {"sampling": base_seed, "noise": base_seed + 100, "missingness": base_seed + 200, "dummy": base_seed + 300, "split": base_seed + 400}

    data_dict = sample_inputs(ranges_tuples, sample_count=n_samples, method=method, seed=seeds["sampling"])
    y_true = np.asarray(spec.func(data_dict), dtype=float)
    if not np.all(np.isfinite(y_true)):
        raise ValueError(f"Non-finite values in {ds_id} for ranges {ranges_tuples}")

    y_noisy = apply_noise(y_true, noise_type=noise_type, noise_level=noise_level, seed=seeds["noise"])
    y_obs, obs_mask = apply_missingness(y_noisy, missing_type=miss_type, missing_fraction=miss_frac, seed=seeds["missingness"])

    obs_df = pd.DataFrame({"sample_id": np.arange(n_samples)})
    for v in spec.variables:
        obs_df[v] = data_dict[v]

    rng_dummy = np.random.default_rng(seeds["dummy"])
    dummy_names = []
    for i in range(1, n_dummy + 1):
        zname = f"z{i}"
        dummy_names.append(zname)
        obs_df[zname] = rng_dummy.normal(0.0, 1.0, size=n_samples)

    split_labels, split_counts = split_algebraic_dataset(n_samples, seed=seeds["split"])
    obs_df["y_observed"] = y_obs
    obs_df["observed_mask"] = obs_mask
    obs_df["split"] = split_labels

    gt_df = pd.DataFrame({"sample_id": np.arange(n_samples), "y_true": y_true})

    eq_json = build_algebraic_equation_json(spec)
    meta_json = build_generation_metadata(
        dataset_id=ds_id,
        track="algebraic",
        seeds=seeds,
        noise_cfg={"type": noise_type, "level": noise_level},
        missing_cfg={"type": miss_type, "fraction": miss_frac},
        extra={"sampling_method": method, "sample_count": n_samples, "ranges": ranges_tuples, "dummy_variables": dummy_names},
    )

    return {
        "spec": spec,
        "observations_df": obs_df,
        "ground_truth_df": gt_df,
        "equation_json": eq_json,
        "metadata_json": meta_json,
        "split_manifest": split_counts,
        "config": cfg,
    }


def load_and_generate_algebraic(yaml_path: str | Path) -> Dict[str, Any]:
    cfg = yaml.safe_load(Path(yaml_path).read_text(encoding="utf-8"))
    return generate_algebraic_from_config(cfg)


def generate_algebraic_dataset(
    dataset_id: str,
    sample_count: int = 500,
    noise_level: float = 0.0,
    missing_rate: float = 0.0,
    n_dummy_vars: int = 0,
    seed: int = 42,
    use_ood_domain: bool = False,
) -> Dict[str, Any]:
    """Generate a reproducible synthetic algebraic dataset (Phase 08/09 API)."""
    if not (0.0 <= noise_level <= 1.0):
        raise ValueError("noise_level must be in [0.0, 1.0]")
    if not (0.0 <= missing_rate < 1.0):
        raise ValueError("missing_rate must be in [0.0, 1.0)")

    spec = get_algebraic_spec(dataset_id)
    rng = np.random.default_rng(seed)
    domain = spec.ood_domain if use_ood_domain else spec.train_domain

    data_dict: Dict[str, np.ndarray] = {}
    for var in spec.variables:
        low, high = domain[var]
        data_dict[var] = rng.uniform(low, high, size=sample_count)

    y_clean = np.asarray(spec.func(data_dict), dtype=float)
    if not np.all(np.isfinite(y_clean)):
        raise ValueError(f"Non-finite values generated for {dataset_id} in domain {domain}")

    y_obs = y_clean.copy()
    if noise_level > 0.0:
        sy = float(np.std(y_clean))
        y_obs = y_clean + rng.normal(0.0, noise_level * sy, size=sample_count)

    df = pd.DataFrame({var: data_dict[var] for var in spec.variables})

    dummy_names = []
    for i in range(1, n_dummy_vars + 1):
        dname = f"dummy_{i}"
        dummy_names.append(dname)
        df[dname] = rng.normal(0.0, 1.0, size=sample_count)

    df["y"] = y_obs
    df["y_clean"] = y_clean

    if missing_rate > 0.0:
        obs_cols = list(spec.variables) + dummy_names + ["y"]
        mask = rng.random((sample_count, len(obs_cols))) < missing_rate
        for col_idx, col in enumerate(obs_cols):
            vals = df[col].to_numpy(dtype=float).copy()
            vals[mask[:, col_idx]] = np.nan
            df[col] = vals

    sym_vars = {v: sp.Symbol(v) for v in spec.variables}
    sym_expr = sp.sympify(spec.sympy_str, locals=sym_vars)

    return {
        "spec": spec,
        "df": df,
        "sym_expr": sym_expr,
        "dummy_names": dummy_names,
        "config": {
            "dataset_id": dataset_id,
            "sample_count": sample_count,
            "noise_level": noise_level,
            "missing_rate": missing_rate,
            "n_dummy_vars": n_dummy_vars,
            "seed": seed,
            "use_ood_domain": use_ood_domain,
        },
    }


def save_algebraic_dataset(bundle: Dict[str, Any], output_dir: Path | str) -> Path:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    spec = bundle["spec"]
    cfg = bundle["config"]

    bundle["df"].to_csv(out / "observations.csv", index=False)
    equation_payload = {
        "dataset_id": spec.dataset_id,
        "name": spec.name,
        "equation": spec.equation_str,
        "sympy_expression": spec.sympy_str,
        "variables": list(spec.variables),
        "constants": spec.constants,
    }
    (out / "equation.json").write_text(json.dumps(equation_payload, indent=2), encoding="utf-8")

    metadata_payload = {
        "dataset_id": spec.dataset_id,
        "track": "algebraic",
        "difficulty": spec.difficulty,
        "train_domain": {k: list(v) for k, v in spec.train_domain.items()},
        "ood_domain": {k: list(v) for k, v in spec.ood_domain.items()},
        "units": spec.units,
        "dummy_variables": bundle["dummy_names"],
        "source": "synthetic",
    }
    (out / "metadata.json").write_text(json.dumps(metadata_payload, indent=2), encoding="utf-8")
    (out / "generation_config.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    return out
