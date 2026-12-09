# Application Architecture

COSMOS Studio is implemented as a modular local-first monolith:
- **Frontend (`app/frontend/`):** React + TypeScript + Tailwind CSS + KaTeX + SVG Pareto visualization, communicating with `/api/v1/*` via Vite proxy.
- **Backend (`app/backend/`):** FastAPI (`0.165.2`) REST API orchestrating `src/cosmos/algorithm/cosmos_discover`, `PhysicsValidationEngine`, and `WeakFormODEDiscovery`.
- **Worker (`app/backend/workers/experiment_worker.py`):** Background thread execution with streaming `ExperimentLog` persistence and cancellation support.
- **Storage (`storage/`):** SQLite (`storage/cosmos_studio.db`) for metadata/experiments/candidates/validations + filesystem (`storage/datasets/`, `storage/reports/`) for arrays and exported reports.
