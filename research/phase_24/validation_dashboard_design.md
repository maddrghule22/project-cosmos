# Scientific Validation Dashboard Design

Displays `PhysicsValidationEngine` statuses (`Pass`, `Warning`, `Fail`) per candidate and provides a `Re-Validate` action calling `POST /api/v1/candidates/{id}/validate` to run symbolic domain and numerical stability checks on demand.
