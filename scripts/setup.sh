#!/usr/bin/env bash
set -euo pipefail
uv venv .venv
uv pip install --python .venv/bin/python -r requirements-lock.txt
cd app/frontend && npm install
