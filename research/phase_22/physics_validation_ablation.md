# Physics Validation Ablation (`A4` vs `C0`)

- **RQ22.4:** *Does physics-informed validation reduce scientifically invalid candidates?*
- **Observed impact in Phase 22:** On `A02`, `A06`, `A07` (where all candidate expressions from PySR were already mathematically well-defined on `[-3, 3]`), disabling physics validation (`A4`) produced `delta = 0.0000` relative to `C0` and saved `0.9393 s` mean runtime.
- **Combined interpretation with Phase 20:** Phase 20 (`V12`–`V15`) demonstrated that physics validation reduces false acceptance of physically invalid equations from `1.0000` to `0.0000` at only `8.15 ms` per candidate. Thus, physics validation acts as a zero-false-rejection safety net that activates only when invalid candidates appear.
