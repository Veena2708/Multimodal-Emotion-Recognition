import { useEffect, useState } from 'react';
import { Upload, Loader } from 'lucide-react';
import EmotionResult, { PredictionResult } from './EmotionResult';

const API_URL = (import.meta.env.VITE_API_URL ?? '').replace(/\/$/, '');
type Mode = 'speech' | 'text' | 'fusion';

export default function PredictionInterface() {
  const [mode, setMode] = useState<Mode>('speech');
  const [audio, setAudio] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [word, setWord] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<PredictionResult | null>(null);
  useEffect(() => {
    if (!audio) { setPreview(null); return; }
    const url = URL.createObjectURL(audio);
    setPreview(url);
    return () => URL.revokeObjectURL(url);
  }, [audio]);
  const clear = () => { setResult(null); setError(''); };
  const analyze = async (event: React.FormEvent) => {
    event.preventDefault();
    clear();
    if (mode !== 'text' && !audio) { setError('Select a WAV recording.'); return; }
    if (mode !== 'speech' && !/^[a-z]{1,40}$/i.test(word.trim())) { setError('Enter one English spoken word.'); return; }
    setLoading(true);
    try {
      const form = new FormData();
      form.append('mode', mode);
      if (mode !== 'text' && audio) form.append('audio_file', audio);
      if (mode !== 'speech') form.append('text_input', word);
      const response = await fetch(API_URL + '/predict', { method: 'POST', body: form, signal: AbortSignal.timeout(60000) });
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(payload.error || 'Backend unavailable.');
      setResult(payload as PredictionResult);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Analysis failed.');
    } finally { setLoading(false); }
  };
  return (
    <section id="predict" className="rounded-3xl border border-white/10 bg-slate-900/70 p-6 md:p-10">
      <h2 className="text-3xl font-bold text-white">Experiment with the classifiers</h2>
      <p className="my-3 text-slate-300">Use acted or consented short recordings. This demo classifies dataset labels, not a person's actual mood.</p>
      <form className="space-y-5 mt-6" onSubmit={analyze}>
        <fieldset disabled={loading} className="space-y-5">
          <legend className="font-semibold mb-2">Input mode</legend>
          <div className="flex flex-wrap gap-2">
            {(['speech', 'text', 'fusion'] as Mode[]).map(item => (
              <label key={item} className={'rounded-lg px-4 py-2 border cursor-pointer capitalize ' + (item === mode ? 'border-brand-400 bg-brand-500/20' : 'border-slate-700')}>
                <input type="radio" name="mode" checked={item === mode} onChange={() => { setMode(item); clear(); }} className="mr-2" />
                {item}
              </label>
            ))}
          </div>
          {mode !== 'text' && <div>
            <label htmlFor="audio-input" className="flex items-center gap-3 text-slate-200"><Upload size={18} /> WAV audio (up to 8 MiB, 0.15–30 seconds)</label>
            <input required id="audio-input" type="file" accept=".wav,audio/wav" className="mt-2 block max-w-full text-sm" onChange={event => {
              clear();
              const file = event.target.files?.[0];
              if (file && (!file.name.toLowerCase().endsWith('.wav') || file.size > 8 * 1024 * 1024)) {
                setAudio(null); event.target.value = ''; setError('Choose a WAV file up to 8 MiB.'); return;
              }
              setAudio(file ?? null);
            }} />
            {preview && audio && <audio controls src={preview} className="w-full mt-4" />}
          </div>}
          {mode !== 'speech' && <label className="block">Spoken word
            <input value={word} onChange={e => { setWord(e.target.value); clear(); }} required maxLength={40} placeholder="e.g. back" className="block mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-3" />
            <span className="text-sm text-slate-400 block mt-2">Filename-token experiment, not sentence sentiment analysis.</span>
          </label>}
        </fieldset>
        <button disabled={loading} className="flex items-center gap-2 rounded-lg bg-brand-500 px-6 py-3 font-semibold disabled:opacity-50">
          {loading && <Loader size={18} className="animate-spin" />}{loading ? 'Processing…' : 'Run experiment'}
        </button>
      </form>
      {error && <p role="alert" className="mt-4 text-red-300">{error}</p>}
      {result && <EmotionResult result={result} />}
    </section>
  );
}
