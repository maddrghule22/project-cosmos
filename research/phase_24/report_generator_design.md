# Report Generator Design (`app/backend/services/report_service.py`)

Generates reproducible reports for any candidate via `GET /api/v1/candidates/{id}/report?format=markdown|json|csv|pdf`, recording experiment configuration, dataset SHA-256 checksum, expression, complexity, evaluation metrics, and validation statuses, and persisting report paths in SQLite.
