# Mathematical Normalization — PROJECT COSMOS (Phase 13)

Implemented in [normalization.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/equations/normalization.py):
- `normalize_expression` applies `sp.simplify(sp.expand(sp.factor(expr)))`.
- `are_symbolically_equivalent` verifies $(a - b) \equiv 0$, confirming reordered (`1+3x+2x^2`) and factored (`(2x+1)(x+1)`) equivalence while rejecting coefficient mismatches (`3.01x`).
- Original expressions and domain restrictions are preserved separately to prevent false equivalence across cancelled singularities such as $(x^2-1)/(x-1)$ at $x=1$.
