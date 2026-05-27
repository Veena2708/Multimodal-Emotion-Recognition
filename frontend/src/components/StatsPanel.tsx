import { motion } from 'framer-motion';
import { emotionEmojis, emotionColors, emotionDescriptions } from '../data/emotions';

interface Result {
  emotion: string;
  confidence: number;
}

interface Props {
  result: Result;
  audioFile: File;
}

export default function EmotionResult({ result, audioFile }: Props) {
  const emotion = result.emotion.toLowerCase();
  const colors = emotionColors[emotion] || emotionColors.neutral;
  const emoji = emotionEmojis[emotion] || '😐';
  const description = emotionDescriptions[emotion] || 'Your emotion is being analyzed.';
  const confidencePercent = Math.round(result.confidence * 100);

  return (
    <section className="w-full">
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        className="rounded-2xl border border-white/10 bg-slate-900/50 backdrop-blur-sm p-8 md:p-12 overflow-hidden relative"
      >
        <div className={`absolute inset-0 ${colors.bg} opacity-20 blur-3xl`} />
        
        <div className="relative z-10 max-w-2xl mx-auto text-center space-y-8">
          <motion.div
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ type: 'spring', stiffness: 200 }}
            className={`inline-flex items-center justify-center w-24 h-24 rounded-full ${colors.bg} border-2 ${colors.border} mx-auto text-5xl`}
          >
            {emoji}
          </motion.div>

          <div>
            <motion.h2
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.2 }}
              className={`text-5xl md:text-6xl font-bold mb-4 capitalize ${colors.text}`}
            >
              {emotion}
            </motion.h2>
            <p className="text-slate-300 text-lg">{description}</p>
          </div>

          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className={`rounded-xl ${colors.bg} border ${colors.border} p-6`}
          >
            <div className="flex items-center justify-between mb-3">
              <span className="text-slate-300 font-medium">Confidence</span>
              <span className={`font-bold text-lg ${colors.text}`}>{confidencePercent}%</span>
            </div>
            <div className="w-full h-3 rounded-full bg-slate-800 overflow-hidden">
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${confidencePercent}%` }}
                transition={{ duration: 1, ease: 'easeOut' }}
                className={`h-full rounded-full bg-gradient-to-r ${colors.text === 'text-red-200' ? 'from-red-600 to-red-400' : colors.text === 'text-green-200' ? 'from-green-600 to-green-400' : colors.text === 'text-purple-200' ? 'from-purple-600 to-purple-400' : colors.text === 'text-yellow-200' ? 'from-yellow-600 to-yellow-400' : colors.text === 'text-blue-200' ? 'from-blue-600 to-blue-400' : colors.text === 'text-pink-200' ? 'from-pink-600 to-pink-400' : 'from-slate-600 to-slate-400'}`}
              />
            </div>
          </motion.div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-6">
            <div className="rounded-lg bg-white/5 border border-white/10 p-4">
              <p className="text-xs uppercase tracking-widest text-slate-400 mb-2">Audio File</p>
              <p className="text-slate-200 font-medium truncate">{audioFile.name}</p>
            </div>
            <div className="rounded-lg bg-white/5 border border-white/10 p-4">
              <p className="text-xs uppercase tracking-widest text-slate-400 mb-2">File Size</p>
              <p className="text-slate-200 font-medium">{(audioFile.size / 1024).toFixed(1)} KB</p>
            </div>
          </div>
        </div>
      </motion.div>
    </section>
  );
}

