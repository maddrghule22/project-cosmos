# COSMOS Algorithm Specification

## 1. Purpose
`cosmos_discover(dataset, track, config)` unifies data validation, leakage-safe splitting, variable screening, multi-seed discovery (`PySR` for Track A algebraic, `WeakFormODEDiscovery` for Track B ODE), symbolic normalization/deduplication, Pareto + evidence-based selection, physics-informed validation, and untouched OOD evaluation into a single reproducible pipeline (`src/cosmos/algorithm/`).

## 2. Design Principles
- **Track-specific discovery, shared evaluation:** Algebraic and ODE discovery use distinct mathematical engines while sharing normalization, Pareto selection, reliability estimation, physics gates, and reporting.
- **No test or OOD leakage:** Preprocessing, variable screening, and candidate selection only observe training and validation splits; final test and OOD splits are evaluated strictly post-selection.
- **Evidence-first reporting:** Every `DiscoveryResult` preserves candidate expressions, complexity, uncertainty/stability, physical status, and warnings.
