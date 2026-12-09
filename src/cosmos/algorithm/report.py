"""Discovery report builder and Markdown/JSON formatters."""

from typing import Any, Dict, List, Optional

from .cosmos_discovery import CandidateEvaluation, DiscoveryResult, EquationCandidate


def build_discovery_report(
    track: str,
    candidates: List[EquationCandidate],
    evaluations: List[CandidateEvaluation],
    selected_candidate_id: Optional[str],
    warnings: List[str],
    experiment_metadata: Dict[str, Any],
) -> DiscoveryResult:
    """Assemble the final DiscoveryResult object."""
    return DiscoveryResult(
        track=track,
        candidates=candidates,
        evaluations=evaluations,
        selected_candidate_id=selected_candidate_id,
        warnings=warnings,
        experiment_metadata=experiment_metadata,
    )


def format_report_markdown(result: DiscoveryResult) -> str:
    """Format a human-readable Markdown summary of a DiscoveryResult."""
    lines = [
        f"# COSMOS Discovery Report ({result.track.upper()} Track)",
        f"- **Selected Candidate ID:** `{result.selected_candidate_id}`",
        f"- **Total Unique Candidates:** {len(result.candidates)}",
    ]
    if result.warnings:
        lines.append(f"- **Warnings:** {', '.join(result.warnings)}")

    eval_map = {e.equation_id: e for e in result.evaluations}
    lines.append("\n| ID | Expression | Complexity | Val RMSE | Test RMSE | OOD RMSE | Stability | Physics |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for c in result.candidates:
        ev = eval_map[c.equation_id]
        lines.append(
            f"| `{c.equation_id}` | `{c.expression}` | {c.complexity} | "
            f"{ev.validation_rmse:.5f} | "
            f"{ev.test_rmse:.5f} | "
            f"{ev.ood_rmse if ev.ood_rmse is not None else 'N/A'} | "
            f"{ev.stability_score} | {ev.physical_status} |"
        )
    return "\n".join(lines)
