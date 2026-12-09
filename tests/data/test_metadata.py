import json
from pathlib import Path
import pandas as pd

from cosmos.generators import ALGEBRAIC_BENCHMARKS, ODE_BENCHMARKS


def test_manifests_exist_and_complete():
    alg_manifest = pd.read_csv("data/manifests/algebraic_manifest.csv")
    ode_manifest = pd.read_csv("data/manifests/ode_manifest.csv")
    ext_manifest = pd.read_csv("data/manifests/external_sources.csv")

    assert set(alg_manifest["dataset_id"]) == set(ALGEBRAIC_BENCHMARKS.keys())
    assert set(ode_manifest["dataset_id"]) == set(ODE_BENCHMARKS.keys())
    assert len(ext_manifest) >= 4


def test_saved_metadata_fields():
    for aid in ALGEBRAIC_BENCHMARKS:
        base = Path(f"data/synthetic/algebraic/{aid}")
        eq = json.loads((base / "equation.json").read_text(encoding="utf-8"))
        meta = json.loads((base / "metadata.json").read_text(encoding="utf-8"))
        assert eq["dataset_id"] == aid
        assert "sympy_expression" in eq
        assert "units" in meta and "train_domain" in meta and "ood_domain" in meta

    for oid in ODE_BENCHMARKS:
        base = Path(f"data/synthetic/ode/{oid}")
        eq = json.loads((base / "equation.json").read_text(encoding="utf-8"))
        params = json.loads((base / "parameters.json").read_text(encoding="utf-8"))
        assert eq["dataset_id"] == oid
        assert "original_equation" in eq and "first_order_form" in eq
        assert len(params) > 0
