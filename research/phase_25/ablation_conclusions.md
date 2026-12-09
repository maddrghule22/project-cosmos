# Ablation Conclusions

1. **Multi-seed uncertainty (`A3`)** and **variable screening (`A1`)** are the two highest-leverage components (`+0.4000` recovery and `+0.2498` Variable F1).
2. **Complexity optimization (`A2`)** cuts expression size by 44%, though its Pareto-knee penalty should be relaxed for clean multivariable/mixed expressions.
3. **Physics validation (`A4`)** and **post-hoc OOD evaluation (`A5`)** impose zero false rejections on valid equations while catching invalid candidates (Phase 20) and overfitting.
