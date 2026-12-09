#!/usr/bin/env bash
set -euo pipefail
python experiments/phase_20/run_phase20.py
python experiments/phase_21/run_phase21.py
python -m experiments.phase_22.runners.run_ode
python -m experiments.phase_23.runners.run_ode_benchmarks
