import { useEffect, useMemo, useState } from 'react';
import axios from 'axios';
import { ArrowRight, Mic, Upload } from 'lucide-react';
import { predictionModes } from '../data/metrics';

interface PredictionResult {
  prediction: string;
  confidence: number;
  note?: string;
}

export default function Predictor() {
  const [mode, setMode] = useState('speech');
  const [text, setText] = useState('happy');
  const [audioFile, setAudioFile] = useState<File | null>(null);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [status, setStatus] = useState('Ready for real-time prediction');
  const [result, setResult] = useState<PredictionResult | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!audioFile) {
      setAudioUrl(null);
      return;
    }

    const url = URL.createObjectURL(audioFile);
    setAudioUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [audioFile]);

  const previewLabel = useMemo(() => {
    if (mode === 'text') return 'Text-only predictions use tokenized input.';
    if (mode === 'speech') return 'Upload a WAV file and see the speech label instantly.';
    return 'Fusion uses both speech and text to generate a prediction.';
  }, [mode]);

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0] ?? null;
    if (file && file.type !== 'audio/wav') {
      setStatus('Please upload a WAV file for the demo.');
      setAudioFile(null);
      return;
    }
    setStatus('Ready to analyze audio.');
    setAudioFile(file);
  };

  const mockPrediction = async (): Promise<PredictionResult> => {
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({
          prediction: mode === 'text' ? 'happy' : 'neutral',
          confidence: 0.83,
          note: 'Local preview result. Connect backend to get live prediction.'
        });
      }, 650);
    });
  };

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setLoading(true);
    setResult(null);
    setStatus('Running inference...');

    if ((mode === 'speech' || mode === 'fusion') && !audioFile) {
      setStatus('Choose a WAV audio file before prediction.');
      setLoading(false);
      return;
    }

    if ((mode === 'text' || mode === 'fusion') && !text.trim()) {
      setStatus('Enter a sample word to continue.');
      setLoading(false);
      return;
    }

    const formData = new FormData();
    formData.append('mode', mode);
    formData.append('text_input', text.trim());
    if (audioFile) {
      formData.append('audio_file', audioFile);
    }

    try {
      const response = await axios.post('/predict', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      const payload = response.data as PredictionResult;
      setResult(payload);
      setStatus('Prediction complete.');
    } catch (error) {
      const fallback = await mockPrediction();
      setResult(fallback);
      setStatus('Backend unavailable. Showing preview result.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <section id="predict" className="rounded-[2rem] border border-white/10 bg-slate-900/90 p-6 shadow-soft sm:p-8">
      <div className="grid gap-8 lg:grid-cols-[1.3fr_0.9fr] lg:items-start">
        <div>
          <p className="text-sm uppercase tracking-[0.3em] text-slate-400">Interactive prediction</p>
          <h2 className="mt-3 text-3xl font-semibold text-white sm:text-4xl">Upload audio, enter text, and see model output live.</h2>
          <p className="mt-4 max-w-xl text-slate-400 sm:text-lg">
            This fully responsive interface supports speech-only, text-only, or fusion prediction modes with instant visual feedback.
          </p>

          <form className="mt-8 space-y-6" onSubmit={handleSubmit}>
            <div className="grid gap-4 sm:grid-cols-2">
              {predictionModes.map((item) => (
                <button
                  key={item.value}
                  type="button"
                  onClick={() => setMode(item.value)}
                  className={`rounded-3xl border px-4 py-3 text-left transition ${
                    mode === item.value
                      ? 'border-brand-400 bg-brand-500/15 text-white shadow-soft'
                      : 'border-white/10 bg-white/5 text-slate-300 hover:border-brand-400 hover:bg-white/10'
                  }`}
                >
                  <p className="text-sm font-semibold uppercase tracking-[0.24em] text-slate-300">{item.label}</p>
                  <p className="mt-2 text-sm text-slate-400">{item.value === 'fusion' ? 'Best combined context' : item.label}</p>
                </button>
              ))}
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <label className="grid gap-2">
                <span className="text-sm font-medium text-slate-300">Audio upload</span>
                <input
                  type="file"
                  accept="audio/wav"
                  onChange={handleFileChange}
                  className="rounded-3xl border border-white/10 bg-slate-950/80 px-4 py-3 text-sm text-slate-200 file:mr-4 file:rounded-full file:border-0 file:bg-brand-500/15 file:px-4 file:py-2 file:text-sm file:text-brand-100 file:font-semibold"
                />
              </label>
              <label className="grid gap-2">
                <span className="text-sm font-medium text-slate-300">Text input</span>
                <input
                  type="text"
                  value={text}
                  onChange={(event) => setText(event.target.value)}
                  placeholder="Example: happy"
                  className="rounded-3xl border border-white/10 bg-slate-950/80 px-4 py-3 text-sm text-slate-100 placeholder:text-slate-500"
                />
              </label>
            </div>

            <div className="grid gap-4 sm:grid-cols-[1.2fr_0.8fr]">
              <button
                type="submit"
                className="inline-flex items-center justify-center rounded-3xl bg-brand-500 px-6 py-4 text-sm font-semibold text-white transition hover:bg-brand-400"
                disabled={loading}
              >
                <span>{loading ? 'Analyzing...' : 'Predict emotion'}</span>
                <ArrowRight size={18} className="ml-3" />
              </button>
              <div className="rounded-3xl border border-white/10 bg-white/5 p-4 text-slate-300">
                <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Status</p>
                <p className="mt-2 text-sm text-slate-100">{status}</p>
              </div>
            </div>
          </form>
        </div>

        <div className="space-y-6 rounded-[2rem] border border-white/10 bg-slate-950/80 p-6 shadow-soft">
          <div className="flex items-center gap-3 rounded-3xl bg-brand-500/10 p-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-3xl bg-brand-500/15 text-brand-200">
              <Mic size={22} />
            </div>
            <div>
              <p className="text-sm uppercase tracking-[0.28em] text-slate-400">Realtime output</p>
              <h3 className="mt-2 text-xl font-semibold text-white">Instant emotion label</h3>
            </div>
          </div>

          <div className="rounded-[1.75rem] border border-white/10 bg-slate-900/90 p-6">
            <p className="text-sm uppercase tracking-[0.28em] text-slate-400">Recent result</p>
            <div className="mt-4 space-y-4">
              <div className="rounded-3xl bg-slate-950/70 p-5 text-center">
                <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Prediction</p>
                <p className="mt-3 text-3xl font-bold text-white">{result?.prediction ?? 'waiting...'}</p>
                <p className="mt-2 text-sm text-slate-400">confidence {result ? `${Math.round(result.confidence * 100)}%` : '—'}</p>
              </div>
              <p className="text-sm leading-7 text-slate-400">{result?.note ?? previewLabel}</p>
            </div>
          </div>

          <div className="rounded-[1.75rem] border border-white/10 bg-slate-900/90 p-6">
            <div className="flex items-center justify-between gap-3">
              <p className="text-sm uppercase tracking-[0.28em] text-slate-400">Audio preview</p>
              <span className="rounded-full bg-white/5 px-3 py-1 text-[11px] uppercase tracking-[0.24em] text-slate-300">WAV only</span>
            </div>
            <div className="mt-5 space-y-4">
              {audioUrl ? (
                <audio controls src={audioUrl} className="w-full rounded-3xl bg-slate-950/80 p-3" />
              ) : (
                <div className="flex min-h-[118px] items-center justify-center rounded-3xl border border-dashed border-white/10 bg-slate-950/40 p-4 text-center text-slate-500">
                  <Upload size={20} className="mr-2 inline" />
                  <span>No audio selected yet</span>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
