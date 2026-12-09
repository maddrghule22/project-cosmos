# Feature Library Design — PROJECT COSMOS (Phase 11)

Implemented in `src/cosmos/models/baselines/feature_library.py`:
- Uses `PolynomialFeatures(degree=2, include_bias=True)` to construct $\Theta(X) = [1, x_1, x_2, x_1^2, x_1x_2, x_2^2, \dots]$.
- `unscale_linear_coefficients` reverses `StandardScaler` mean/scale transformations so learned coefficients map directly to physical terms.
- **Limitation:** Fixed polynomial libraries cannot represent non-polynomial laws such as `A03` ($\sin(x)$) or `A04` ($e^{-0.5x}$), motivating symbolic search in Phase 12.
