# Database Schema (`app/backend/database/models.py`)

SQLite (`storage/cosmos_studio.db`) via SQLAlchemy 2.0 ORM:
- `projects`: `id`, `name`, `description`, `created_at`
- `datasets`: `id`, `project_id`, `name`, `track`, `path`, `checksum`, `metadata_json`, `created_at`
- `experiments`: `id`, `dataset_id`, `name`, `track`, `status`, `cancel_requested`, `configuration_json`, `selected_candidate_id`, `created_at`
- `experiment_logs`: `id`, `experiment_id`, `timestamp`, `message`
- `candidates`: `id`, `experiment_id`, `expression`, `complexity`, `variables_json`, `metadata_json`
- `evaluations`: `id`, `candidate_id`, `metric_name`, `value`
- `validations`: `id`, `candidate_id`, `validation_type`, `status`, `details_json`
- `reports`: `id`, `experiment_id`, `format`, `file_path`, `created_at`
