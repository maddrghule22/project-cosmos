# Variable Dependency Analysis — PROJECT COSMOS (Phase 13)

Implemented in `identify_dependencies` ([analyzer.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/equations/analyzer.py)):
- Differentiates the discovered expression symbolically with respect to each candidate variable ($\partial f/\partial x_i \neq 0$) to separate active variables from irrelevant ones.
- Distinct from statistical correlation (Phase 09 showed linear correlation misses $x_1^2$).
