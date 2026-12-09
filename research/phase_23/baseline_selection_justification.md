# Baseline Selection Justification

Following SRBench's recommendation to compare against a representative, practical suite rather than attempting all 25 methods simultaneously:
- **Track A:** `PySR` (primary evolutionary symbolic regression), `PolyLasso` (sparse polynomial baseline), `RandomForest` (non-symbolic predictive reference), and `AI_Feynman` (marked `unsupported` due to missing `aifeynman` dependency).
- **Track B:** `PySINDy` with `STLSQ`, `SR3`, and `Lasso` optimizers, plus `SparsePolyODE` and `NeuralODE` (marked `unsupported` due to missing `torch`).
