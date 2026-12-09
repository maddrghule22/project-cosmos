# API Specification (`/api/v1`)

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/v1/health` | Health check |
| `GET` | `/api/v1/dashboard` | Experiment and dataset counts |
| `POST` | `/api/v1/datasets` | Upload CSV/JSON/Parquet/NPY |
| `POST` | `/api/v1/datasets/sample` | Create synthetic A02 or O03 dataset |
| `GET` | `/api/v1/datasets` / `/{id}` | List or inspect datasets |
| `POST` | `/api/v1/experiments` | Create immutable experiment config |
| `GET` | `/api/v1/experiments` / `/{id}` | List or inspect experiments |
| `POST` | `/api/v1/experiments/{id}/run` | Launch background worker |
| `POST` | `/api/v1/experiments/{id}/cancel` | Request cancellation |
| `GET` | `/api/v1/experiments/{id}/logs` | Retrieve execution logs |
| `GET` | `/api/v1/experiments/{id}/candidates` | List candidates, metrics, validations |
| `POST` | `/api/v1/candidates/{id}/validate` | Run domain/physics validation |
| `GET` | `/api/v1/candidates/{id}/report` | Export `markdown`/`json`/`csv`/`pdf` |
| `GET` | `/api/v1/benchmarks/{id}` | Retrieve Phase 23 benchmark tables |
