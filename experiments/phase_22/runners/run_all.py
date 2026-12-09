"""End-to-end runner for Phase 22 ablation studies."""

from experiments.phase_22.analysis.aggregate_results import aggregate_all
from experiments.phase_22.analysis.compare_variants import build_comparison_tables
from experiments.phase_22.analysis.plot_ablation_results import generate_plots
from experiments.phase_22.analysis.statistical_tests import run_statistical_tests
from experiments.phase_22.runners.run_algebraic import run_algebraic_ablations
from experiments.phase_22.runners.run_ode import run_ode_ablations


def main():
    print("Running Phase 22 Track A algebraic ablations...")
    run_algebraic_ablations()
    print("Running Phase 22 Track B ODE ablations...")
    run_ode_ablations()
    print("Aggregating results & statistical tests...")
    aggregate_all()
    run_statistical_tests()
    build_comparison_tables()
    generate_plots()
    print("Phase 22 ablation suite complete.")


if __name__ == "__main__":
    main()
