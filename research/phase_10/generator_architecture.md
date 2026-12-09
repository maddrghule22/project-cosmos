# Generator Architecture — PROJECT COSMOS (Phase 10)

The Phase 10 Synthetic Scientific Data Generator (`src/cosmos/generators/`) implements two independent discovery-data engines sharing a common observation pipeline:

- **Engine A (Algebraic):** `algebraic.py`, `sampling.py`, `registry.py`
- **Engine B (ODE):** `ode.py`, `oscillators.py`, `mechanics.py`, `growth_models.py`, `registry.py`
- **Shared Observation Pipeline:** `noise.py` → `missingness.py` → `splitting.py` → `metadata.py` → `exporter.py`
- **Configuration Validation:** `base.py` validates YAML configs (`configs/datasets/*.yaml`) before generation; `registry.py` maps trusted IDs without executing arbitrary code.
