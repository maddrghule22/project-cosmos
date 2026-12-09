# User Guide (COSMOS Studio & CLI)

## Running COSMOS Studio
1. Start the backend:
   `.venv\Scripts\python.exe -m uvicorn app.backend.main:app --reload --port 8000`
2. Start the frontend:
   `cd app/frontend && npm run dev`
3. Open `http://localhost:5173`, load a synthetic preset (`A02_polynomial` or `O03_oscillator`) or upload a CSV/JSON/Parquet/NPY file, configure discovery, inspect candidates with KaTeX + Pareto charts, validate physics, and export reports (`MD`, `JSON`, `CSV`, `PDF`).

## Python API
```python
from cosmos.algorithm import COSMOSConfig, cosmos_discover
result = cosmos_discover({"df": df, "ood_df": ood_df}, track="algebraic", config=COSMOSConfig())
```
