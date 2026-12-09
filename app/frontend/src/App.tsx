import { useEffect, useState } from 'react';
import {
  Activity,
  BarChart3,
  CheckCircle2,
  Database,
  FileText,
  FlaskConical,
  Play,
  ShieldCheck,
  Square,
} from 'lucide-react';
import { KatexMath } from './components/KatexMath';
import { ParetoChart } from './components/ParetoChart';
import {
  cancelExperiment,
  createAndRunExperiment,
  createSampleDataset,
  fetchBenchmarks,
  fetchCandidates,
  fetchDashboard,
  fetchDatasets,
  fetchExperimentLogs,
  fetchExperiments,
  uploadDataset,
  validateCandidateDomain,
} from './services/api';
import type { CandidateInfo, DashboardSummary, DatasetInfo, ExperimentInfo } from './types/studio';

type Tab = 'dashboard' | 'datasets' | 'discovery' | 'explorer' | 'benchmarks';

export function App() {
  const [tab, setTab] = useState<Tab>('dashboard');
  const [dash, setDash] = useState<DashboardSummary | null>(null);
  const [datasets, setDatasets] = useState<DatasetInfo[]>([]);
  const [experiments, setExperiments] = useState<ExperimentInfo[]>([]);
  const [selectedDataset, setSelectedDataset] = useState<DatasetInfo | null>(null);
  const [activeExpId, setActiveExpId] = useState<string>('');
  const [candidates, setCandidates] = useState<CandidateInfo[]>([]);
  const [logs, setLogs] = useState<Array<{ id: number; timestamp: string; message: string }>>([]);
  const [benchTrack, setBenchTrack] = useState<'algebraic' | 'ode'>('algebraic');
  const [benchRows, setBenchRows] = useState<Array<Record<string, unknown>>>([]);
  const [expName, setExpName] = useState('COSMOS Studio Run');
  const [track, setTrack] = useState<'algebraic' | 'ode'>('algebraic');
  const [nIterations, setNIterations] = useState(15);
  const [odeThreshold, setOdeThreshold] = useState(0.1);
  const [useVarScreen, setUseVarScreen] = useState(true);
  const [useComplexity, setUseComplexity] = useState(true);
  const [usePhysics, setUsePhysics] = useState(true);
  const [statusMsg, setStatusMsg] = useState('');

  const refreshAll = async () => {
    const [d, ds, exps] = await Promise.all([fetchDashboard(), fetchDatasets(), fetchExperiments()]);
    setDash(d);
    setDatasets(ds);
    setExperiments(exps);
    if (!selectedDataset && ds.length > 0) setSelectedDataset(ds[0]);
    if (!activeExpId && exps.length > 0) setActiveExpId(exps[0].id);
  };

  useEffect(() => {
    refreshAll().catch(() => setStatusMsg('Backend API offline on :8000'));
  }, []);

  useEffect(() => {
    if (!activeExpId) return;
    const loadExp = async () => {
      const [c, l] = await Promise.all([fetchCandidates(activeExpId), fetchExperimentLogs(activeExpId)]);
      setCandidates(c);
      setLogs(l);
    };
    loadExp().catch(() => {});
  }, [activeExpId]);

  useEffect(() => {
    fetchBenchmarks(benchTrack).then((r) => setBenchRows(r.rows)).catch(() => {});
  }, [benchTrack]);

  const handleLoadSample = async (preset: 'A02_polynomial' | 'O03_oscillator') => {
    const ds = await createSampleDataset(preset, 0.02);
    setSelectedDataset(ds);
    setTrack(ds.track);
    await refreshAll();
    setStatusMsg(`Loaded synthetic dataset ${ds.name}`);
  };

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const ds = await uploadDataset(file, track);
    setSelectedDataset(ds);
    await refreshAll();
    setStatusMsg(`Imported ${ds.name}`);
  };

  const handleRunDiscovery = async () => {
    if (!selectedDataset) return;
    const expId = await createAndRunExperiment({
      dataset_id: selectedDataset.id,
      name: expName,
      track,
      niterations: nIterations,
      ode_threshold: odeThreshold,
      use_variable_screening: useVarScreen,
      use_complexity_selection: useComplexity,
      use_physics_validation: usePhysics,
    });
    setActiveExpId(expId);
    setStatusMsg(`Launched experiment ${expId}`);
    setTimeout(() => refreshAll(), 1200);
  };

  const activeExp = experiments.find((e) => e.id === activeExpId) ?? null;

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200 bg-white px-6 py-4 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-slate-900">COSMOS Studio</h1>
          <p className="text-xs text-slate-500">Discover equations. Understand systems. Validate scientific evidence.</p>
        </div>
        <div className="flex gap-2">
          {(
            [
              ['dashboard', 'Dashboard', Activity],
              ['datasets', 'Datasets', Database],
              ['discovery', 'Discovery', FlaskConical],
              ['explorer', 'Explorer & Validation', ShieldCheck],
              ['benchmarks', 'Benchmarks', BarChart3],
            ] as const
          ).map(([id, label, Icon]) => (
            <button
              key={id}
              onClick={() => setTab(id)}
              className={`flex items-center gap-1.5 rounded-md px-3 py-1.5 text-sm font-medium ${
                tab === id ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              }`}
            >
              <Icon className="h-4 w-4" />
              {label}
            </button>
          ))}
        </div>
      </header>

      <main className="mx-auto max-w-6xl p-6 space-y-6">
        {statusMsg && (
          <div className="rounded-md border border-blue-200 bg-blue-50 px-4 py-2 text-sm text-blue-800">
            {statusMsg}
          </div>
        )}

        {tab === 'dashboard' && dash && (
          <section className="space-y-6">
            <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
              {[
                ['Total Experiments', dash.total_experiments],
                ['Completed', dash.completed],
                ['Algebraic / ODE', `${dash.algebraic_runs} / ${dash.ode_runs}`],
                ['Datasets', dash.dataset_count],
              ].map(([label, val]) => (
                <div key={String(label)} className="rounded-lg border border-slate-200 bg-white p-4">
                  <p className="text-xs text-slate-500">{label}</p>
                  <p className="mt-1 text-2xl font-semibold">{val}</p>
                </div>
              ))}
            </div>
            <div className="rounded-lg border border-slate-200 bg-white p-4">
              <h2 className="mb-3 font-semibold">Recent Experiments</h2>
              <div className="space-y-2 text-sm">
                {dash.recent_experiments.map((e) => (
                  <div key={e.id} className="flex items-center justify-between border-b border-slate-100 pb-2">
                    <span className="font-medium">{e.name} <span className="text-xs text-slate-400">({e.track})</span></span>
                    <button
                      onClick={() => { setActiveExpId(e.id); setTab('explorer'); }}
                      className="rounded bg-slate-100 px-2.5 py-1 text-xs hover:bg-slate-200"
                    >
                      {e.status} — Inspect
                    </button>
                  </div>
                ))}
              </div>
            </div>
          </section>
        )}

        {tab === 'datasets' && (
          <section className="space-y-4">
            <div className="flex flex-wrap items-center gap-3 rounded-lg border border-slate-200 bg-white p-4">
              <button onClick={() => handleLoadSample('A02_polynomial')} className="rounded bg-indigo-600 px-3 py-1.5 text-sm text-white hover:bg-indigo-700">
                Load Synthetic A02 Polynomial
              </button>
              <button onClick={() => handleLoadSample('O03_oscillator')} className="rounded bg-emerald-600 px-3 py-1.5 text-sm text-white hover:bg-emerald-700">
                Load Synthetic O03 Oscillator
              </button>
              <label className="cursor-pointer rounded border border-slate-300 px-3 py-1.5 text-sm hover:bg-slate-50">
                Upload CSV / JSON / Parquet / NPY
                <input type="file" className="hidden" onChange={handleUpload} />
              </label>
            </div>
            {selectedDataset && (
              <div className="rounded-lg border border-slate-200 bg-white p-4 space-y-2">
                <h3 className="font-semibold">{selectedDataset.name} ({selectedDataset.track})</h3>
                <p className="text-xs text-slate-500">
                  Rows: {selectedDataset.metadata.n_rows} | Cols: {selectedDataset.metadata.columns.join(', ')} | SHA-256: {selectedDataset.checksum.slice(0, 12)}...
                </p>
                <div className="overflow-x-auto">
                  <table className="min-w-full text-xs">
                    <thead>
                      <tr className="border-b bg-slate-50 text-left">
                        {selectedDataset.metadata.columns.map((c) => <th key={c} className="p-2">{c}</th>)}
                      </tr>
                    </thead>
                    <tbody>
                      {selectedDataset.metadata.preview.slice(0, 6).map((row, idx) => (
                        <tr key={idx} className="border-b border-slate-100">
                          {selectedDataset.metadata.columns.map((c) => <td key={c} className="p-2">{String(row[c] ?? '')}</td>)}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </section>
        )}

        {tab === 'discovery' && (
          <section className="grid gap-6 md:grid-cols-2">
            <div className="rounded-lg border border-slate-200 bg-white p-5 space-y-4">
              <h2 className="font-semibold">Configure Discovery Experiment</h2>
              <div>
                <label className="block text-xs text-slate-600">Experiment Name</label>
                <input value={expName} onChange={(e) => setExpName(e.target.value)} className="mt-1 w-full rounded border px-3 py-1.5 text-sm" />
              </div>
              <div>
                <label className="block text-xs text-slate-600">Dataset</label>
                <select
                  value={selectedDataset?.id ?? ''}
                  onChange={(e) => {
                    const ds = datasets.find((d) => d.id === e.target.value) ?? null;
                    setSelectedDataset(ds);
                    if (ds) setTrack(ds.track);
                  }}
                  className="mt-1 w-full rounded border px-3 py-1.5 text-sm"
                >
                  {datasets.map((d) => <option key={d.id} value={d.id}>{d.name} ({d.track})</option>)}
                </select>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs text-slate-600">Track</label>
                  <select value={track} onChange={(e) => setTrack(e.target.value as 'algebraic' | 'ode')} className="mt-1 w-full rounded border px-3 py-1.5 text-sm">
                    <option value="algebraic">Algebraic (PySR)</option>
                    <option value="ode">ODE (Weak-Form)</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs text-slate-600">{track === 'algebraic' ? 'PySR Iterations' : 'STLSQ Threshold'}</label>
                  {track === 'algebraic' ? (
                    <input type="number" value={nIterations} onChange={(e) => setNIterations(Number(e.target.value))} className="mt-1 w-full rounded border px-3 py-1.5 text-sm" />
                  ) : (
                    <input type="number" step="0.05" value={odeThreshold} onChange={(e) => setOdeThreshold(Number(e.target.value))} className="mt-1 w-full rounded border px-3 py-1.5 text-sm" />
                  )}
                </div>
              </div>
              <div className="flex flex-wrap gap-4 text-sm">
                <label className="flex items-center gap-1.5"><input type="checkbox" checked={useVarScreen} onChange={(e) => setUseVarScreen(e.target.checked)} /> Variable Screening</label>
                <label className="flex items-center gap-1.5"><input type="checkbox" checked={useComplexity} onChange={(e) => setUseComplexity(e.target.checked)} /> Complexity Pareto</label>
                <label className="flex items-center gap-1.5"><input type="checkbox" checked={usePhysics} onChange={(e) => setUsePhysics(e.target.checked)} /> Physics Validation</label>
              </div>
              <div className="flex gap-3">
                <button onClick={handleRunDiscovery} className="flex items-center gap-1.5 rounded bg-slate-900 px-4 py-2 text-sm text-white hover:bg-slate-800">
                  <Play className="h-4 w-4" /> Run Discovery
                </button>
                {activeExpId && (
                  <button onClick={() => cancelExperiment(activeExpId)} className="flex items-center gap-1.5 rounded border border-red-300 px-3 py-2 text-sm text-red-700 hover:bg-red-50">
                    <Square className="h-4 w-4" /> Cancel
                  </button>
                )}
              </div>
            </div>

            <div className="rounded-lg border border-slate-200 bg-white p-5">
              <div className="mb-2 flex items-center justify-between">
                <h2 className="font-semibold">Execution Logs</h2>
                <button onClick={refreshAll} className="text-xs text-blue-600 hover:underline">Refresh</button>
              </div>
              <div className="h-64 overflow-y-auto rounded bg-slate-950 p-3 font-mono text-xs text-emerald-300 space-y-1">
                {logs.map((l) => <div key={l.id}>[{l.timestamp.slice(11, 19)}] {l.message}</div>)}
              </div>
            </div>
          </section>
        )}

        {tab === 'explorer' && (
          <section className="space-y-6">
            <div className="rounded-lg border border-slate-200 bg-white p-4">
              <h2 className="mb-3 font-semibold">Pareto Frontier & Candidate Equations</h2>
              <ParetoChart candidates={candidates} selectedId={activeExp?.selected_candidate_id ?? null} />
            </div>
            <div className="space-y-3">
              {candidates.map((c) => {
                const isSel = c.id === activeExp?.selected_candidate_id;
                return (
                  <div key={c.id} className={`rounded-lg border p-4 bg-white ${isSel ? 'border-rose-400 ring-1 ring-rose-200' : 'border-slate-200'}`}>
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        {isSel && <CheckCircle2 className="h-4 w-4 text-rose-600" />}
                        <KatexMath expression={c.expression} />
                      </div>
                      <div className="flex gap-2 text-xs">
                        {(['markdown', 'json', 'csv', 'pdf'] as const).map((fmt) => (
                          <a
                            key={fmt}
                            href={`/api/v1/candidates/${c.id}/report?format=${fmt}`}
                            className="flex items-center gap-1 rounded border px-2 py-1 hover:bg-slate-50"
                          >
                            <FileText className="h-3 w-3" /> {fmt.toUpperCase()}
                          </a>
                        ))}
                        <button
                          onClick={() => validateCandidateDomain(c.id, c.variables[0] || 'x', -3, 3).then(() => refreshAll())}
                          className="rounded bg-slate-900 px-2.5 py-1 text-white"
                        >
                          Re-Validate
                        </button>
                      </div>
                    </div>
                    <p className="mt-2 text-xs text-slate-600">
                      Complexity: {c.complexity} | Val RMSE: {c.evaluations.validation_rmse?.toFixed(5)} | Stability: {c.evaluations.stability_score} | Physics: {c.validations.map((v) => `${v.validation_type}:${v.status}`).join(', ')}
                    </p>
                  </div>
                );
              })}
            </div>
          </section>
        )}

        {tab === 'benchmarks' && (
          <section className="rounded-lg border border-slate-200 bg-white p-4 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="font-semibold">Phase 23 Benchmark Center</h2>
              <div className="flex gap-2">
                <button onClick={() => setBenchTrack('algebraic')} className={`rounded px-3 py-1 text-sm ${benchTrack === 'algebraic' ? 'bg-slate-900 text-white' : 'bg-slate-100'}`}>Track A (Algebraic)</button>
                <button onClick={() => setBenchTrack('ode')} className={`rounded px-3 py-1 text-sm ${benchTrack === 'ode' ? 'bg-slate-900 text-white' : 'bg-slate-100'}`}>Track B (ODE)</button>
              </div>
            </div>
            <div className="overflow-x-auto">
              <table className="min-w-full text-xs">
                <thead>
                  <tr className="border-b bg-slate-50 text-left">
                    {benchRows[0] && Object.keys(benchRows[0]).map((k) => <th key={k} className="p-2">{k}</th>)}
                  </tr>
                </thead>
                <tbody>
                  {benchRows.map((r, i) => (
                    <tr key={i} className="border-b border-slate-100">
                      {Object.values(r).map((v, j) => <td key={j} className="p-2">{String(v)}</td>)}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        )}
      </main>
    </div>
  );
}

export default App;
