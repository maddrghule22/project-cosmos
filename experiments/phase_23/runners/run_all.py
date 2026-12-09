"""Run all Phase 23 competitive comparisons and analyses."""

from experiments.phase_23.analysis.aggregate_results import aggregate_all
from experiments.phase_23.analysis.comparison_tables import build_tables
from experiments.phase_23.analysis.statistical_analysis import run_stats
from experiments.phase_23.analysis.visualization import generate_plots
from experiments.phase_23.runners.run_algebraic_benchmarks import run_algebraic_suite
from experiments.phase_23.runners.run_ode_benchmarks import run_ode_suite


def main():
    print("Running Phase 23 Track A algebraic comparisons...")
    run_algebraic_suite()
    print("Running Phase 23 Track B ODE comparisons...")
    run_ode_suite()
    print("Aggregating, testing significance, and generating plots...")
    aggregate_all()
    run_stats()
    build_tables()
    generate_plots()
    print("Phase 23 complete.")


if __name__ == "__main__":
    main()
