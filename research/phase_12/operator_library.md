# Operator Library — PROJECT COSMOS (Phase 12)

- **Binary Operators:** `+`, `-`, `*`, `/` (with division nesting constraint `(-1, 3)`).
- **Unary Operators:** `square` (constraint `5`), `sin` (`5`), `cos` (`5`), `exp` (`4`), `log` (`4`), `sqrt` (`4`).
- Nested constraints prevent pathological compositions such as `sin(sin(sin(...)))` or `exp(exp(...))` during evolutionary search.
