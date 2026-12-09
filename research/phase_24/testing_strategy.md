# Testing Strategy

- **Backend Unit & Security Tests (`tests/backend/test_studio_api.py`):** Health/dashboard endpoints, extension-allowlist rejection, CSV upload, and benchmark table API (`3 passed`).
- **Integration End-to-End Tests (`tests/integration/test_studio_e2e.py`):** Full Track A (`A02`) and Track B (`O03`) workflows from dataset creation through background execution, polling, domain validation, and `Markdown`/`JSON`/`CSV`/`PDF` report exports (`2 passed`).
- **Frontend Build Verification:** `tsc && vite build` (`0` errors, `824 ms`).
