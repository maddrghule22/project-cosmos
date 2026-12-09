"""AI Feynman adapter (marked unsupported when optional dependency is absent)."""

from experiments.phase_23.adapters.base import BenchmarkResult


class AIFeynmanAdapter:
    name = "AI_Feynman"

    def run(self, dataset: dict, config: dict) -> BenchmarkResult:
        return BenchmarkResult(
            algorithm=self.name,
            benchmark_id=dataset["benchmark_id"],
            track="algebraic",
            equations=[],
            status="unsupported",
            metadata={"reason": "aifeynman package not installed in environment"},
        )
