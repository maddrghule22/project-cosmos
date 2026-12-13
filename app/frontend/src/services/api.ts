import axios from 'axios';
import type { CandidateInfo, DashboardSummary, DatasetInfo, ExperimentInfo } from '../types/studio';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
});

export const fetchDashboard = async (): Promise<DashboardSummary> =>
  (await api.get('/dashboard')).data;

export const fetchDatasets = async (): Promise<DatasetInfo[]> =>
  (await api.get('/datasets')).data;

export const createSampleDataset = async (
  preset: 'A02_polynomial' | 'O03_oscillator',
  noise_level = 0.02
): Promise<DatasetInfo> =>
  (await api.post('/datasets/sample', { preset, noise_level, seed: 42 })).data;

export const uploadDataset = async (file: File, track: 'algebraic' | 'ode'): Promise<DatasetInfo> => {
  const form = new FormData();
  form.append('file', file);
  form.append('track', track);
  return (await api.post('/datasets', form)).data;
};

export const fetchExperiments = async (): Promise<ExperimentInfo[]> =>
  (await api.get('/experiments')).data;

export const createAndRunExperiment = async (payload: {
  dataset_id: string;
  name: string;
  track: 'algebraic' | 'ode';
  niterations: number;
  ode_threshold: number;
  use_variable_screening: boolean;
  use_complexity_selection: boolean;
  use_physics_validation: boolean;
}) => {
  const created = (await api.post('/experiments', payload)).data;
  await api.post(`/experiments/${created.experiment_id}/run`);
  return created.experiment_id as string;
};

export const cancelExperiment = async (expId: string) =>
  (await api.post(`/experiments/${expId}/cancel`)).data;

export const fetchExperimentLogs = async (expId: string) =>
  (await api.get(`/experiments/${expId}/logs`)).data as Array<{ id: number; timestamp: string; message: string }>;

export const fetchCandidates = async (expId: string): Promise<CandidateInfo[]> =>
  (await api.get(`/experiments/${expId}/candidates`)).data;

export const validateCandidateDomain = async (candId: string, variable: string, min: number, max: number) =>
  (await api.post(`/candidates/${candId}/validate`, { domain_variable: variable, domain_min: min, domain_max: max })).data;

export const fetchBenchmarks = async (track: 'algebraic' | 'ode') =>
  (await api.get(`/benchmarks/bench_${track}`)).data as { benchmark_id: string; rows: Array<Record<string, unknown>> };
