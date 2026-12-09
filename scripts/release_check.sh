#!/usr/bin/env bash
set -euo pipefail

echo "=== COSMOS Release Verification ==="
python --version
pytest tests/validation tests/evaluation tests/algorithm tests/backend tests/integration -q
cd app/frontend && npm run build
echo "=== Release Verification Passed ==="
