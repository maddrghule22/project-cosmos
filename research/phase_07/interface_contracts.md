# Interface Contracts & Architecture Rules — PROJECT COSMOS (Phase 07)

## 1. Five Architectural Rules

1. **Rule 1 — Discovery algorithms are interchangeable:** No downstream module (`M06`–`M12`) may depend on PySR or PySINDy internal objects. All discovery engines implement a common `BaseDiscoveryEngine.discover(...) -> DiscoveryResult` contract.
2. **Rule 2 — Preserve the original dataset:** Preprocessing (`M03`) always produces new derived `PreprocessedBundle` objects; raw `Dataset` instances are immutable.
3. **Rule 3 — Every experiment is reproducible:** `M10` records random seed, YAML config, package versions, dataset hash/ID, and algorithm hyperparameters in every `ExperimentManifest`.
4. **Rule 4 — Preserve equation provenance:** Every candidate equation retains its `experiment_id`, `algorithm_name`, `raw_expression`, `normalized_expression`, and associated metrics.
5. **Rule 5 — Never mix validation with discovery:** `train` is used for equation search, `val_in_domain` for candidate selection, and `test_in_domain` / `test_ood` strictly for final evaluation.

---

## 2. Core Data Contracts (Python Dataclass / Protocol Signatures)

```python
@dataclass(frozen=True)
class Dataset:
    dataset_id: str
    track: Literal["algebraic", "ode"]
    X: np.ndarray                 # Input features or ODE state trajectories
    y: Optional[np.ndarray]       # Target values (algebraic) or None (ODE)
    t: Optional[np.ndarray]       # Time vector (ODE) or None (algebraic)
    feature_names: tuple[str, ...]
    target_name: Optional[str]
    units: dict[str, str]         # e.g. {"m": "kg", "a": "m/s^2", "F": "N"}
    ground_truth: Optional[str]   # Exact symbolic string if synthetic
    metadata: dict[str, Any]      # Parameters, ICs, sampling range, seed

@dataclass
class CandidateEquation:
    candidate_id: str
    algorithm: str
    raw_expression: str
    sympy_expr: Optional[sp.Expr]
    complexity: int
    train_loss: float
    coefficients: Optional[dict[str, float]] = None
    uncertainty: Optional[dict[str, Any]] = None  # Bootstrap CIs / inclusion probs

@dataclass
class DiscoveryResult:
    experiment_id: str
    track: Literal["algebraic", "ode"]
    algorithm: str
    candidates: list[CandidateEquation]
    runtime_seconds: float
    provenance: dict[str, Any]

@dataclass
class ValidationReport:
    candidate_id: str
    dimensionally_consistent: Optional[bool]
    hard_constraints_passed: bool
    soft_priors_passed: bool
    violations: list[str]
    constraint_penalty: float

@dataclass
class EvaluationReport:
    candidate_id: str
    in_domain_metrics: dict[str, float]   # RMSE, R2
    ood_metrics: dict[str, float]         # OOD RMSE, degradation ratio
    structural_metrics: dict[str, float]  # Exact, NED, F1, coeff_err (if GT known)
    stability_metrics: dict[str, float]   # Seed agreement, bootstrap CI width
    validation: ValidationReport
```
