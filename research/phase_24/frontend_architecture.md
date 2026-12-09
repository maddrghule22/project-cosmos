# Frontend Architecture (`app/frontend/`)

- `src/types/studio.ts`: Strict TypeScript interfaces (`DashboardSummary`, `DatasetInfo`, `CandidateInfo`, `ExperimentInfo`).
- `src/services/api.ts`: Typed Axios client for `/api/v1/*`.
- `src/components/KatexMath.tsx`: KaTeX math rendering for candidate expressions.
- `src/components/ParetoChart.tsx`: SVG Complexity vs. Validation RMSE Pareto chart highlighting the selected candidate.
- `src/App.tsx`: Unified 5-tab workspace.
- Verified with `tsc && vite build` (`0` errors, `824 ms`).
