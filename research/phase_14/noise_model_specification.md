# Noise Model Specification — PROJECT COSMOS (Phase 14)

Implemented in [noise.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/preprocessing/noise.py):
1. **Gaussian:** $\epsilon \sim \mathcal{N}(0, (\rho \cdot \operatorname{std}(y))^2)$
2. **Uniform:** $\epsilon \sim \mathcal{U}(-a, a)$ with $a = \rho \cdot \operatorname{std}(y)\sqrt{3}$
3. **Relative Gaussian:** $\epsilon \sim \mathcal{N}(0, (\rho|y|)^2 + \text{floor}^2)$ with `noise_floor = 0.05`
