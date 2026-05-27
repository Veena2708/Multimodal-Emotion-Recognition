import { motion } from 'framer-motion';

interface PredictionResult {
  emotion: string;
  confidence: number;
}

interface Props {
  result: PredictionResult;
  audioFile: File;
}

const emotionStyles: Record<string, { label: string; accent: string; emoji: string }> = {
  happy: { label: 'Happy', accent: 'bg-amber-500/15 text-amber-300', emoji: '😊' },
  sad: { label: 'Sad', accent: 'bg-blue-500/15 text-blue-300', emoji: '😢' },
  angry: { label: 'Angry', accent: 'bg-red-500/15 text-red-300', emoji: '😠' },
  neutral: { label: 'Neutral', accent: 'bg-slate-500/15 text-slate-300', emoji: '😐' },
  surprised: { label: 'Surprised', accent: 'bg-violet-500/15 text-violet-300', emoji: '😮' },
  fearful: { label: 'Fearful', accent: 'bg-cyan-500/15 text-cyan-300', emoji: '😨' }
};

export default function EmotionResult({ result, audioFile }: Props) {
  const emotion = emotionStyles[result.emotion.toLowerCase()] ?? {
    label: result.emotion,
    accent: 'bg-slate-500/15 text-slate-300',
    emoji: '🎧'
  };

  return (
    <motion.section
      initial={{ opacity: 0, y: 24 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.2 }}
      className="rounded-3xl border border-white/10 bg-slate-900/70 p-8 shadow-2xl shadow-slate-950/20"
    >
      <div className="flex flex-col gap-6 md:flex-row md:items-center md:justify-between">
        <div>
          <p className="text-sm uppercase tracking-[0.3em] text-slate-400">Latest Emotion</p>
          <h2 className="mt-3 text-3xl font-semibold text-white">Your audio feels like</h2>
          <div className="mt-5 flex flex-wrap items-center gap-3">
            <span className={`inline-flex items-center gap-2 rounded-full px-4 py-2 text-sm font-medium ${emotion.accent}`}>
              <span>{emotion.emoji}</span>
              {emotion.label}
            </span>
            <span className="rounded-full bg-slate-800 px-4 py-2 text-sm text-slate-300">
              Confidence {Math.round(result.confidence * 100)}%
            </span>
          </div>
        </div>

        <div className="rounded-3xl bg-slate-950/80 p-5 text-slate-300 shadow-inner shadow-slate-950/30">
          <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Audio file</p>
          <p className="mt-3 max-w-md text-sm leading-6">{audioFile.name}</p>
          <p className="mt-4 text-xs text-slate-500">Uploaded file type: {audioFile.type || 'audio'}</p>
        </div>
      </div>

      <div className="mt-8 grid gap-4 sm:grid-cols-2">
        <div className="rounded-3xl border border-white/10 bg-slate-950/80 p-6">
          <p className="text-sm uppercase tracking-[0.3em] text-slate-400 mb-4">Why this matters</p>
          <p className="text-slate-300 text-sm leading-6">
            Understand the emotional context behind your message so you can respond with empathy, clarity, and confidence.
            The model analyzes tone, pitch, and speech patterns to identify the strongest emotion in your audio.
          </p>
        </div>

        <div className="rounded-3xl border border-white/10 bg-slate-950/80 p-6">
          <p className="text-sm uppercase tracking-[0.3em] text-slate-400 mb-4">Next step</p>
          <ul className="space-y-3 text-slate-300 text-sm leading-6">
            <li>• Save or share insights with your team</li>
            <li>• Upload another clip to compare moods</li>
            <li>• Use emotion feedback to enhance communication</li>
          </ul>
        </div>
      </div>
    </motion.section>
  );
}
