"""End-to-end integration tests for COSMOS Studio (Track A, Track B, validation, reports)."""

import time
from fastapi.testclient import TestClient

from app.backend.main import app


def _poll_until_done(client: TestClient, exp_id: str, timeout: float = 45.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        res = client.get(f"/api/v1/experiments/{exp_id}").json()
        if res["status"] in ("completed", "failed", "cancelled"):
            return res
        time.sleep(0.4)
    raise TimeoutError(f"Experiment {exp_id} did not finish within {timeout}s")


def test_studio_ode_e2e_and_report_export():
    with TestClient(app) as client:
        ds = client.post("/api/v1/datasets/sample", json={"preset": "O03_oscillator", "noise_level": 0.01, "seed": 42}).json()
        exp = client.post("/api/v1/experiments", json={
            "dataset_id": ds["id"],
            "name": "E2E_ODE_Test",
            "track": "ode",
            "ode_degree": 2,
            "ode_threshold": 0.1,
        }).json()
        exp_id = exp["experiment_id"]

        run_resp = client.post(f"/api/v1/experiments/{exp_id}/run")
        assert run_resp.status_code == 200

        done = _poll_until_done(client, exp_id, timeout=30.0)
        assert done["status"] == "completed"
        assert done["selected_candidate_id"] is not None

        logs = client.get(f"/api/v1/experiments/{exp_id}/logs").json()
        assert len(logs) >= 2

        cands = client.get(f"/api/v1/experiments/{exp_id}/candidates").json()
        assert len(cands) >= 1
        cid = done["selected_candidate_id"]

        # Export Markdown, JSON, CSV, PDF reports
        for fmt in ("markdown", "json", "csv", "pdf"):
            rep = client.get(f"/api/v1/candidates/{cid}/report?format={fmt}")
            assert rep.status_code == 200
            assert len(rep.content) > 20


def test_studio_algebraic_e2e_and_validation():
    with TestClient(app) as client:
        ds = client.post("/api/v1/datasets/sample", json={"preset": "A02_polynomial", "noise_level": 0.0, "seed": 42}).json()
        exp = client.post("/api/v1/experiments", json={
            "dataset_id": ds["id"],
            "name": "E2E_Algebraic_Test",
            "track": "algebraic",
            "seeds": [0],
            "niterations": 12,
            "populations": 3,
            "population_size": 20,
        }).json()
        exp_id = exp["experiment_id"]
        client.post(f"/api/v1/experiments/{exp_id}/run")
        done = _poll_until_done(client, exp_id, timeout=45.0)
        assert done["status"] == "completed"
        cid = done["selected_candidate_id"]
        val = client.post(f"/api/v1/candidates/{cid}/validate", json={"domain_variable": "x", "domain_min": -3.0, "domain_max": 3.0})
        assert val.status_code == 200
        assert val.json()["hard_gates_passed"] is True
