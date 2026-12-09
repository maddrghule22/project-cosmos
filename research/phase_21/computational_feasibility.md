# Computational Feasibility Report

Measured on CPU-first execution (`procs=0`, `niterations=20`, `populations=4`, `population_size=24`):
- **Track A (`B0` single seed):** `1.436 s` median wall-clock time.
- **Track A (`C0_full_cosmos`, 2 seeds + screening + validation):** `2.155 s` median wall-clock time.
- **Track B (`B0`):** `0.626 s` median; **`C0_full_cosmos`:** `0.762 s` median (`+0.136 s` overhead for energy-conservation validation).

The full 9-stage COSMOS pipeline is computationally lightweight and well within laptop-feasible budgets.
