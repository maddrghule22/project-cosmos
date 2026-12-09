# Phase 20: Physics-Informed Validation Methodology

## 1. Objective
An equation that fits noisy observations accurately can still violate physical laws, units, or mathematical domain requirements. Phase 20 introduces a two-stage validation framework across six independent categories:
1. Dimensional consistency (`dimensions.py`)
2. Physical parameter constraints (`constraints.py`)
3. Conservation & dissipation laws (`conservation.py`)
4. Equilibrium conditions (`equilibrium.py`)
5. Stability & dynamical consistency (`stability.py`)
6. Mathematical domain & numerical validity (`domain.py`)

## 2. Two-Stage Decision Architecture (`validation_engine.py`)
- **Stage A (Hard Gates):** Definite dimensional contradictions, undefined expressions on the evaluation domain, numerical overflow/NaNs, or violations of explicitly required parameter bounds cause immediate `Fail`.
- **Stage B (Scientific Evidence Scoring):** Remaining candidates are scored on conservation/dissipation agreement and equilibrium stability, returning `Pass` or `Warning` (when a soft scientific check exceeds tolerance without a hard contradiction).
