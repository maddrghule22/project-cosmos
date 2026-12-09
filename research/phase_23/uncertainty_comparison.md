# Uncertainty & Multi-Seed Reliability Comparison

Unlike single-run `PySR`, `PolyLasso`, `PySINDy`, and `SparsePolyODE`, `COSMOS` aggregates candidates across independent seeds (`[seed, seed+100]`) and computes structural recurrence `stability_score` alongside validation/OOD error vectors, providing explicit confidence metadata rather than a single uncalibrated point estimate.
