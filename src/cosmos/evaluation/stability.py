"""Selection stability metrics across repeated runs."""

from collections import Counter
from typing import Dict, List


def selection_stability(expressions: List[str]) -> Dict[str, object]:
    if not expressions:
        return {"top_expression": "", "selection_frequency": 0.0, "unique_count": 0}
    counts = Counter(expressions)
    top_expr, top_cnt = counts.most_common(1)[0]
    return {
        "top_expression": top_expr,
        "selection_frequency": round(top_cnt / len(expressions), 4),
        "unique_count": len(counts),
    }
