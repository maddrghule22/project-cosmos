"""Dataset exporter implementing the Phase 10 output schema."""

import json
from pathlib import Path
from typing import Any, Dict
import yaml


def export_algebraic_bundle(bundle: Dict[str, Any], output_dir: Path | str) -> Path:
    """Export Phase 10 algebraic dataset schema: observations, ground_truth, equation, metadata, config, split."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    bundle["observations_df"].to_csv(out / "observations.csv", index=False)
    bundle["ground_truth_df"].to_csv(out / "ground_truth.csv", index=False)
    (out / "equation.json").write_text(json.dumps(bundle["equation_json"], indent=2), encoding="utf-8")
    (out / "metadata.json").write_text(json.dumps(bundle["metadata_json"], indent=2), encoding="utf-8")
    (out / "split_manifest.json").write_text(json.dumps(bundle["split_manifest"], indent=2), encoding="utf-8")
    (out / "generation_config.yaml").write_text(yaml.safe_dump(bundle["config"], sort_keys=False), encoding="utf-8")
    return out


def export_ode_bundle(bundle: Dict[str, Any], output_dir: Path | str) -> Path:
    """Export Phase 10 ODE dataset schema: trajectories, ground_truth, equation, parameters, ICs, metadata, config, split."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    bundle["trajectories_df"].to_csv(out / "trajectories.csv", index=False)
    bundle["ground_truth_df"].to_csv(out / "ground_truth.csv", index=False)
    bundle["ic_df"].to_csv(out / "initial_conditions.csv", index=False)
    (out / "equation.json").write_text(json.dumps(bundle["equation_json"], indent=2), encoding="utf-8")
    (out / "parameters.json").write_text(json.dumps(bundle["parameters_json"], indent=2), encoding="utf-8")
    (out / "metadata.json").write_text(json.dumps(bundle["metadata_json"], indent=2), encoding="utf-8")
    (out / "split_manifest.json").write_text(json.dumps(bundle["split_manifest"], indent=2), encoding="utf-8")
    (out / "generation_config.yaml").write_text(yaml.safe_dump(bundle["config"], sort_keys=False), encoding="utf-8")
    return out
