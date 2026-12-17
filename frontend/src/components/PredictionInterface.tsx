import { useEffect, useState } from 'react';
import axios from 'axios';
import { motion } from 'framer-motion';
import { Upload, Loader } from 'lucide-react';

const API_URL = (import.meta.env.VITE_API_URL ?? '').replace(/\/$/, '');

interface PredictionResult {
  emotion: string;
  confidence: number;
}

interface Props {
  onPrediction: (result: PredictionResult, audio: File) => void;
}

export default function PredictionInterface({ onPrediction }: Props) {
  const [audioFile, setAudioFile] = useState<File | null>(null);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState('Ready for your audio');

  useEffect(() => {
    if (!audioFile) {
      setAudioUrl(null);
      return;
    }
    const url = URL.createObjectURL(audioFile);
    setAudioUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [audioFile]);

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      const isWav = file.type === 'audio/wav'
        || file.type === 'audio/x-wav'
        || file.name.toLowerCase().endsWith('.wav');
      if (!isWav) {
        setStatus('Please upload a WAV file');
        return;
      }
      setAudioFile(file);
      setStatus('Audio ready for analysis');
    }
  };

  const handleAnalyze = async () => {
    if (!audioFile) {
      setStatus('Please select an audio file first');
      return;
    }

    setLoading(true);
    setStatus('Analyzing your emotion...');

    const formData = new FormData();
    formData.append('audio_file', audioFile);
    formData.append('mode', 'speech');

    try {
      const response = await axios.post(`${API_URL}/predict`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      const result = response.data as PredictionResult;
      onPrediction(result, audioFile);
      setStatus('Emotion detected!');
    } catch (error) {
      const message = axios.isAxiosError(error)
        ? error.response?.data?.error ?? error.message
        : 'Could not analyze the audio.';
      setStatus(`Analysis failed: ${message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <section id="predict" className="w-full">
      <motion.div
        initial={{ opacity: 0, y: 24 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true, amount: 0.2 }}
        className="rounded-2xl border border-white/10 bg-slate-900/50 backdrop-blur-sm p-8 md:p-12"
      >
        <div className="grid gap-12 lg:grid-cols-[1fr_1.2fr] lg:items-center">
          <div>
            <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
              Ready to share?
            </h2>
            <p className="text-slate-300 text-lg mb-8">
              Upload your audio and let our AI understand your emotional tone instantly. It takes just seconds.
            </p>

            <div className="space-y-4">
              <label className="block">
                <div className="relative">
                  <input
                    type="file"
                    accept=".wav,audio/wav"
                    onChange={handleFileChange}
                    className="hidden"
                    id="audio-input"
                  />
                  <label
                    htmlFor="audio-input"
                    className="flex items-center justify-center gap-3 px-6 py-4 rounded-xl border-2 border-dashed border-brand-500/30 bg-brand-500/5 cursor-pointer transition hover:border-brand-400 hover:bg-brand-500/10"
                  >
                    <Upload size={20} className="text-brand-400" />
                    <span className="text-slate-200 font-medium">
                      {audioFile ? audioFile.name : 'Click to upload audio'}
                    </span>
                  </label>
                </div>
              </label>

              <button
                onClick={handleAnalyze}
                disabled={!audioFile || loading}
                className="w-full px-6 py-3 rounded-xl bg-brand-500 text-white font-semibold transition hover:bg-brand-400 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              >
                {loading && <Loader size={18} className="animate-spin" />}
                {loading ? 'Analyzing...' : 'Analyze Emotion'}
              </button>

              <p className="text-sm text-slate-400">{status}</p>
            </div>
          </div>

          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            whileInView={{ opacity: 1, scale: 1 }}
            viewport={{ once: true, amount: 0.2 }}
            className="rounded-2xl border border-white/10 bg-slate-950/50 p-8 space-y-6"
          >
            <div className="text-center">
              <h3 className="text-sm uppercase tracking-widest text-slate-400 mb-4">
                Audio Preview
              </h3>
              {audioUrl ? (
                <div className="space-y-4">
                  <audio controls src={audioUrl} className="w-full rounded-lg" />
                  <p className="text-xs text-slate-400">{audioFile?.name}</p>
                </div>
              ) : (
                <div className="h-32 rounded-lg border border-dashed border-slate-700 flex items-center justify-center">
                  <span className="text-slate-500">No audio selected</span>
                </div>
              )}
            </div>

            <div className="pt-4 border-t border-white/10">
              <p className="text-xs uppercase tracking-widest text-slate-400 mb-3">
                How it works
              </p>
              <ul className="space-y-2 text-sm text-slate-400">
                <li className="flex gap-2">
                  <span className="text-brand-400">✓</span>
                  <span>Upload your audio</span>
                </li>
                <li className="flex gap-2">
                  <span className="text-brand-400">✓</span>
                  <span>AI analyzes tone</span>
                </li>
                <li className="flex gap-2">
                  <span className="text-brand-400">✓</span>
                  <span>Get instant results</span>
                </li>
              </ul>
            </div>
          </motion.div>
        </div>
      </motion.div>
    </section>
  );
}
