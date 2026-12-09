# Noise Models — PROJECT COSMOS (Phase 10)

Implemented in `src/cosmos/generators/noise.py`:
1. **Gaussian Noise:** $\epsilon \sim \mathcal{N}(0, (\sigma \cdot s_y)^2)$ with optional `abs_floor` for constant signals.
2. **Uniform Noise:** $\epsilon \sim \mathcal{U}(-a, a)$ with $a = \sigma \cdot s_y \sqrt{3}$ (matching variance).
3. **Relative Gaussian Noise:** $y_{\text{obs}} = y_{\text{true}} + \epsilon \cdot \max(|y_{\text{true}}|, \text{floor})$ to prevent zero-division or vanishing noise near zero.
