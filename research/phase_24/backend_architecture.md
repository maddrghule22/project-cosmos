# Backend Architecture (`app/backend/`)

- `main.py`: FastAPI lifespan initializing SQLite + CORS middleware.
- `api/v1/router.py`: Versioned REST endpoints.
- `database/models.py`: SQLAlchemy 2.0 ORM models.
- `security/validation.py`: Extension allowlist, size limit (25 MB), and filename sanitization.
- `services/dataset_service.py`: Parsing, SHA-256 checksums, and synthetic presets.
- `services/report_service.py`: Multi-format report generation (`markdown`, `json`, `csv`, `pdf`).
- `workers/experiment_worker.py`: Background execution calling `cosmos_discover`.
