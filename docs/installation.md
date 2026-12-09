# Installation Guide

## Prerequisites
- Python 3.11+
- `uv` (or `pip`)
- Node.js 20+ & npm (for COSMOS Studio frontend)
- Julia 1.10+ (automatically managed by PySR on first run)

## Setup
```bash
uv venv .venv
uv pip install --python .venv/Scripts/python.exe -r requirements-lock.txt
cd app/frontend && npm install
```
