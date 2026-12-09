# Reproducibility Protocol — PROJECT COSMOS (Phase 10)

Implemented in `src/cosmos/generators/metadata.py` and `exporter.py`:
- Independent derived seeds for `sampling`, `noise`, `missingness`, `dummy`, and `split` recorded in `metadata.json`.
- Software & dependency versions (`cosmos_generator`, `python`, `numpy`, `scipy`, `sympy`), UTC timestamp, solver method/tolerances, and full `generation_config.yaml` persisted alongside every dataset.
- Verified by `tests/generators/test_reproducibility.py`.
