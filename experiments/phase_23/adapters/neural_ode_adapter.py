"""Neural ODE adapter (marked unsupported when PyTorch is absent)."""

from experiments.phase_23.adapters.base import BenchmarkResult


class NeuralODEAdapter:
    name = "NeuralODE"

    def run(self, dataset: dict, config: dict) -> BenchmarkResult:
        return BenchmarkResult(
            algorithm=self.name,
            benchmark_id=dataset["benchmark_id"],
            track="ode",
            equations=[],
            status="unsupported",
            metadata={"reason": "torch / torchdiffeq not installed in environment"},
        )
