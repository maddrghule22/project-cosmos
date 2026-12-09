# Fair Comparison Protocol

- All algorithms receive identical underlying datasets and matched seeds (`0..4`).
- ODE splits are strictly trajectory-level (never splitting time points from a single trajectory across train and validation).
- Prediction error (`rmse`) and `structural_recovery` are reported separately so non-symbolic methods (`RandomForest`) are evaluated fairly on prediction without misclassifying them as equation discovery.
- Runtime (`runtime_seconds`) and peak traced memory (`peak_memory_mb`) are logged for every run.
