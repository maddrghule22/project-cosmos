# Search Space Design — PROJECT COSMOS (Phase 12)

Six controlled search spaces are defined in [ablation_spaces.yaml](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/configs/algorithms/search_spaces/ablation_spaces.yaml):
- `S01_arithmetic`: `+ - * /`
- `S02_polynomial`: `S01 + square`
- `S03_trigonometric`: `S01 + sin, cos`
- `S04_exponential`: `S01 + exp`
- `S05_radical`: `S01 + sqrt`
- `S06_all`: `S01 + square, sin, cos, exp, log, sqrt`
