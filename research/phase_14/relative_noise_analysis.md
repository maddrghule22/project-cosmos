# Relative Noise Analysis — PROJECT COSMOS (Phase 14)

Heteroscedastic `relative_gaussian` noise (`noise_floor = 0.05`) produced the highest degradation on `A02` (`test_rmse = 0.0707` at `1%`, `0.2292` at `5%`, `0.4893` at `10%`, `0.8229` at `20%`, `1.0363` at `30%`), because large $|y|$ values near $x = \pm 5$ receive disproportionately large variance under unweighted `L2` fitting.
