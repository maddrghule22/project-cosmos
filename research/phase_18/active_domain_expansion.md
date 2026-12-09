# Active Domain Expansion

## 1. Candidate Disagreement Acquisition (`src/cosmos/discovery/generalization/`)
When multiple candidate equations $E_1, \ldots, E_m$ explain the training domain equally well, we score exterior/boundary regions using pointwise prediction variance:
$$A(x) = \operatorname{Var}\big(E_1(x), E_2(x), \ldots, E_m(x)\big)$$

## 2. Experimental Verification (`results/phase_18/algebraic/predictions/active_expansion.csv`)
Comparing $E_1(x) = x$ and $E_2(x) = \sin(x)$ over $[-\pi, \pi]$:
- Near $x \approx 0$, disagreement is negligible.
- `propose_next_sample_point(["x", "sin(x)"], search_range=(-pi, pi), n_grid=201)` selected `proposed_x = -3.141593` ($-\pi$) with `max_disagreement = 2.467401` and `mean_disagreement = 0.457598`.
- This demonstrates how COSMOS can automatically identify maximally informative domain-expansion queries while respecting physical safety bounds.
