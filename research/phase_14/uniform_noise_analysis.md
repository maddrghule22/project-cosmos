# Uniform Noise Analysis — PROJECT COSMOS (Phase 14)

On `A02` across 5 seeds, bounded `uniform` noise produced lower clean-target `test_rmse` than Gaussian noise at every non-zero level: `0.0155` (`1%`), `0.1092` (`5%`), `0.1694` (`10%`), `0.4558` (`20%`), and `0.6435` (`30%`), because bounded tails prevent extreme residual outliers from skewing `BFGS` constant fitting.
