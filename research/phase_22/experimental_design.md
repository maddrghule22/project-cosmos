# Phase 22 Experimental Design

- **Variants:** `C0` (Full COSMOS), `A1` (No variable screening), `A2` (No complexity optimization), `A3` (No uncertainty estimation), `A4` (No physics validation), `A5` (No OOD evaluation), plus 4 interaction variants (`I_no_var_comp`, `I_no_comp_unc`, `I_no_phys_ood`, `I_no_var_unc`).
- **Track A Benchmarks:** `A02` ($2x^2+3x+1$), `A06` ($x_1^2+2x_2$), `A07` ($x^2+0.5\sin x$) under `E0_clean` (0% noise, 0% missing, 0 dummy) and `E2_moderate` (10% noise, 10% missing, 5 dummy variables).
- **Track B Benchmarks:** `O01` ($\dot{x}=-0.5x$), `O03` ($\ddot{x}=-4x$), `O04` ($\ddot{x}=-0.4\dot{x}-4x$) under `E0_clean` and `E1_mild` (5% noise).
- **Configs & Runners:** `experiments/phase_22/configs/*.yaml`, `experiments/phase_22/runners/*.py`.
