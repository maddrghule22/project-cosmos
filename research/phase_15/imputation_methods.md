# Imputation Methods — PROJECT COSMOS (Phase 15)

Implemented in [imputation.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/preprocessing/imputation.py):
- `mean_imputation` & `median_imputation` (`SimpleImputer` fitted strictly on training data to prevent validation/test leakage).
- `linear_interpolation` (`interp1d`, `bounds_error=False`) and `spline_interpolation` (`CubicSpline`, `extrapolate=False`) restricted to observed domain bounds.
