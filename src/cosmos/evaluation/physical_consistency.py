"""Physical consistency scoring and false-acceptance / false-rejection metrics."""

from typing import Dict, List


def compute_validation_confusion(
    records: List[Dict[str, object]],
) -> Dict[str, float]:
    """Compute false acceptance rate (FAR) and false rejection rate (FRR).

    Each record must contain:
      - `is_physically_valid`: bool (ground-truth label of candidate)
      - `accepted`: bool (validator decision != 'Fail')
    """
    valid_items = [r for r in records if r["is_physically_valid"]]
    invalid_items = [r for r in records if not r["is_physically_valid"]]

    frr = (
        sum(1 for r in valid_items if not r["accepted"]) / len(valid_items)
        if valid_items
        else 0.0
    )
    far = (
        sum(1 for r in invalid_items if r["accepted"]) / len(invalid_items)
        if invalid_items
        else 0.0
    )
    accuracy = (
        sum(1 for r in records if bool(r["accepted"]) == bool(r["is_physically_valid"])) / len(records)
        if records
        else 0.0
    )
    return {
        "n_valid": len(valid_items),
        "n_invalid": len(invalid_items),
        "false_acceptance_rate": round(float(far), 4),
        "false_rejection_rate": round(float(frr), 4),
        "validation_accuracy": round(float(accuracy), 4),
    }
