#!/usr/bin/env bash
set -euo pipefail
pytest tests/validation tests/evaluation tests/algorithm tests/backend tests/integration -v
