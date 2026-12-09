# ODE Physics Validation Under Noise & OOD Initial Conditions (V08–V11, V13–V14)

## 1. Benchmark Ground-Truth Validation
All 6 physical benchmarks (`P01_harmonic`, `P02_damped`, `P03_projectile`, `P04_rc_discharge`, `P05_pendulum`, `P06_gravitation`) passed `PhysicsValidationEngine.validate_equation` with `status="Pass"`, `score=1.0`, and `hard_gates_passed=True`.

## 2. Noisy Harmonic Discovery + Unseen IC OOD Validation (`V13`, `V14`)
`WeakFormODEDiscovery(degree=2, threshold=0.1)` was fitted on 3 noisy trajectories (5% Gaussian noise) across 5 seeds (`0..4`) and evaluated on unseen initial state `(1.2, 0.5)` over $t \in [0, 15]$:

| Seed | Status | Score | Trajectory RMSE | Energy Drift |
|---|---|---|---|---|
| 0 | `Warning` | `0.7` | `0.01381` | `0.01483` |
| 1 | `Pass` | `1.0` | `0.08613` | `0.00260` |
| 2 | `Warning` | `0.7` | `0.06667` | `0.01013` |
| 3 | `Pass` | `1.0` | `0.06199` | `0.00030` |
| 4 | `Warning` | `0.7` | `0.03072` | `0.01474` |

All 5 seeds passed all hard gates (`hard_gates_passed=True`), with 2/5 achieving `< 0.01` energy drift (`Pass`) and 3/5 flagged as `Warning` (`0.0101`–`0.0148` drift) due to 5% noise perturbation.
