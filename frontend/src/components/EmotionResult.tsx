export interface PredictionResult {
  emotion: string | null;
  model_score?: number;
  scores: Record<string, number>;
  score_type: string;
  mode: string;
  status: string;
  token_known?: boolean | null;
  notice: string;
}

export default function EmotionResult({ result }: { result: PredictionResult }) {
  return (
    <div role="status" className="mt-8 rounded-2xl border border-white/10 bg-slate-950/80 p-6">
      <p className="text-sm text-slate-400 capitalize">{result.mode} experiment</p>
      <h3 className="text-2xl font-bold mt-2 capitalize">{result.emotion ?? 'No text-only classification'}</h3>
      <p className="text-slate-300 mt-3">{result.notice}</p>
      {result.mode === 'fusion' && result.token_known === false && <p className="mt-2 text-amber-300">Unseen word: the encoder has ignored the text token.</p>}
      <h4 className="mt-5 font-semibold capitalize">{result.score_type}</h4>
      <div className="mt-3 space-y-3">{Object.entries(result.scores).sort((a,b) => b[1]-a[1]).map(([label, score]) =>
        <div key={label}>
          <div className="flex justify-between text-sm capitalize"><span>{label}</span><span>{(score*100).toFixed(1)}%</span></div>
          <div className="h-2 mt-1 rounded-full bg-slate-800"><div className="h-2 rounded-full bg-brand-400" style={{width: score*100+'%'}} /></div>
        </div>
      )}</div>
    </div>
  );
}
