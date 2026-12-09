# Synthetic Feature Generation — PROJECT COSMOS (Phase 16)

Implemented in [irrelevant_features.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/preprocessing/irrelevant_features.py) and [correlated_features.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/preprocessing/correlated_features.py):
- `add_irrelevant_features`: independent $\mathcal{N}(0, 1)$ distractors.
- `add_correlated_redundant`: near-duplicate copies ($x_1 + \mathcal{N}(0, 0.05^2)$).
- `add_noisy_proxy`: noisy sensor proxy ($x_1 + \mathcal{N}(0, 0.25^2)$).
- `add_nonlinear_irrelevant`: $\cos(x_1)$ and $|x_1|$ distractors.
