"""Backend API tests for COSMOS Studio (M1-M2, M6, M9)."""

import io
from fastapi.testclient import TestClient

from app.backend.main import app


def test_health_and_dashboard():
    with TestClient(app) as client:
        r = client.get("/api/v1/health")
        assert r.status_code == 200
        assert r.json()["application"] == "COSMOS Studio"

        d = client.get("/api/v1/dashboard")
        assert d.status_code == 200
        assert "total_experiments" in d.json()


def test_dataset_upload_and_security():
    with TestClient(app) as client:
        # Reject invalid extension
        bad = client.post(
            "/api/v1/datasets",
            files={"file": ("evil.py", b"import os", "text/plain")},
            data={"track": "algebraic"},
        )
        assert bad.status_code == 400

        # Accept valid CSV
        csv_bytes = b"x,y\n0.0,1.0\n1.0,6.0\n2.0,15.0\n"
        ok = client.post(
            "/api/v1/datasets",
            files={"file": ("poly.csv", io.BytesIO(csv_bytes), "text/csv")},
            data={"name": "poly_test", "track": "algebraic"},
        )
        assert ok.status_code == 200
        ds_id = ok.json()["id"]
        assert ok.json()["metadata"]["n_rows"] == 3

        detail = client.get(f"/api/v1/datasets/{ds_id}")
        assert detail.status_code == 200
        assert detail.json()["name"] == "poly_test"


def test_benchmarks_endpoint():
    with TestClient(app) as client:
        r = client.get("/api/v1/benchmarks/bench_algebraic")
        assert r.status_code == 200
        assert len(r.json()["rows"]) > 0
