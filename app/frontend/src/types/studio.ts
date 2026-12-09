export interface DashboardSummary {
  total_experiments: number;
  completed: number;
  failed: number;
  running: number;
  algebraic_runs: number;
  ode_runs: number;
  dataset_count: number;
  recent_experiments: Array<{
    id: string;
    name: string;
    track: string;
    status: string;
    selected_candidate_id: string | null;
  }>;
}

export interface DatasetInfo {
  id: string;
  name: string;
  track: 'algebraic' | 'ode';
  checksum: string;
  metadata: {
    n_rows: number;
    n_cols: number;
    columns: string[];
    missing_counts: Record<string, number>;
    source?: string;
    ground_truth_available?: boolean;
    ground_truth?: string;
    preview: Array<Record<string, unknown>>;
  };
}

export interface CandidateInfo {
  id: string;
  expression: string;
  complexity: number;
  variables: string[];
  evaluations: Record<string, number | null>;
  validations: Array<{
    validation_type: string;
    status: string;
    details: Record<string, unknown>;
  }>;
}

export interface ExperimentInfo {
  id: string;
  dataset_id: string;
  name: string;
  track: 'algebraic' | 'ode';
  status: string;
  selected_candidate_id: string | null;
}
