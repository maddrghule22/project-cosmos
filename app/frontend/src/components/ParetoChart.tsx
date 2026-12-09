import type { CandidateInfo } from '../types/studio';

interface Props {
  candidates: CandidateInfo[];
  selectedId: string | null;
}

export function ParetoChart({ candidates, selectedId }: Props) {
  const valid = candidates.filter((c) => typeof c.evaluations.validation_rmse === 'number');
  if (valid.length === 0) {
    return <p className="text-sm text-slate-500">No finite candidates to plot.</p>;
  }
  const maxC = Math.max(...valid.map((c) => c.complexity), 10);
  const maxE = Math.max(...valid.map((c) => c.evaluations.validation_rmse ?? 0), 0.1);
  const w = 440;
  const h = 210;
  const pad = 34;

  return (
    <svg viewBox={`0 0 ${w} ${h}`} className="w-full max-w-lg rounded border border-slate-200 bg-white">
      <line x1={pad} y1={h - pad} x2={w - 16} y2={h - pad} stroke="#64748b" strokeWidth="1" />
      <line x1={pad} y1={16} x2={pad} y2={h - pad} stroke="#64748b" strokeWidth="1" />
      <text x={w / 2} y={h - 6} fontSize="11" textAnchor="middle" fill="#475569">Complexity</text>
      <text x={12} y={h / 2} fontSize="11" textAnchor="middle" transform={`rotate(-90 12 ${h / 2})`} fill="#475569">Val RMSE</text>
      {valid.map((c) => {
        const cx = pad + ((c.complexity / maxC) * (w - pad - 24));
        const cy = h - pad - (((c.evaluations.validation_rmse ?? 0) / maxE) * (h - pad - 24));
        const isSel = c.id === selectedId;
        return (
          <circle
            key={c.id}
            cx={cx}
            cy={cy}
            r={isSel ? 7 : 4.5}
            fill={isSel ? '#e11d48' : '#2563eb'}
            stroke="#fff"
            strokeWidth="1.5"
          >
            <title>{`${c.expression} (C=${c.complexity}, RMSE=${c.evaluations.validation_rmse?.toFixed(4)})`}</title>
          </circle>
        );
      })}
    </svg>
  );
}
