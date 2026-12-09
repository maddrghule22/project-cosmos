# ODE Missing-Data Analysis — PROJECT COSMOS (Phase 15)

Evaluates three paths on `O01, O03, O04` with `5%` noise:
- **Path A1 (`linear_interp_stlsq`):** `traj_rmse = 0.0384` (`0%`) $\rightarrow$ `0.0335` (`30%`).
- **Path A2 (`spline_interp_stlsq`):** `traj_rmse = 0.0384` (`0%`) $\rightarrow$ `0.0381` (`30%`).
- **Path C (`weak_form_observed`):** Integrates strictly over observed timestamps (`0.0242` at `0%`, `0.0190` at `10%`, `0.0169` at `20%`, `0.0384` at `30%`), avoiding synthetic trajectory invention.
