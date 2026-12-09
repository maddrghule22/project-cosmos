# Observation Pipeline — PROJECT COSMOS (Phase 10)

Both Engine A and Engine B pass clean ground-truth values through the shared pipeline:
1. **Sampling (`sampling.py`):** Uniform or grid sampling over validated ranges.
2. **Noise (`noise.py`):** Applied to observed targets (algebraic) or observed states (ODE), never to internal solver states.
3. **Missingness (`missingness.py`):** Produces `observed` values with `np.nan` and a Boolean `observed_mask`.
4. **Irrelevant Variables:** Appends independent distractors (`z1, z2, ...`) for algebraic discovery.
5. **Splitting (`splitting.py`):** `60% train / 20% val / 20% test` (sample-level for algebraic; trajectory-level for ODEs).
