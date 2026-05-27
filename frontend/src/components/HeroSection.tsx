import { motion } from 'framer-motion';
import { Mic } from 'lucide-react';

export default function Hero() {
  return (
    <section className="min-h-[60vh] flex flex-col items-center justify-center text-center py-12">
      <motion.div
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
        className="space-y-6 max-w-3xl"
      >
        <div className="flex justify-center mb-4">
          <div className="flex h-16 w-16 items-center justify-center rounded-3xl bg-gradient-to-br from-brand-500 to-sky-500 text-white shadow-lg">
            <Mic size={32} />
          </div>
        </div>

        <h1 className="text-5xl sm:text-6xl md:text-7xl font-bold leading-tight text-white">
          Discover Your<br />
          <span className="bg-gradient-to-r from-brand-400 to-sky-400 bg-clip-text text-transparent">
            Emotional Tone
          </span>
        </h1>

        <p className="text-lg sm:text-xl text-slate-300 leading-relaxed">
          Upload your voice or audio and get instant insights into the emotion it expresses. Powered by advanced AI, our emotion recognition understands how you really feel.
        </p>

        <div className="flex flex-col sm:flex-row gap-4 justify-center pt-4">
          <a
            href="#predict"
            className="inline-flex items-center justify-center rounded-lg bg-brand-500 px-8 py-3 text-sm font-semibold text-white transition hover:bg-brand-400 shadow-lg hover:shadow-brand-500/50"
          >
            Upload Audio
          </a>
          <a
            href="#features"
            className="inline-flex items-center justify-center rounded-lg border border-brand-400/50 bg-brand-400/10 px-8 py-3 text-sm font-semibold text-brand-200 transition hover:bg-brand-400/20"
          >
            Learn More
          </a>
        </div>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.8, delay: 0.2 }}
        className="mt-16 w-full max-w-2xl"
      >
        <div className="aspect-video rounded-2xl border border-white/10 bg-gradient-to-br from-slate-800/50 to-slate-900/50 p-8 backdrop-blur-sm overflow-hidden">
          <div className="h-full w-full flex items-center justify-center">
            <div className="text-center space-y-4">
              <div className="flex justify-center gap-2">
                {[1, 2, 3, 4, 5].map((i) => (
                  <motion.div
                    key={i}
                    animate={{ scaleY: [0.4, 1, 0.4] }}
                    transition={{ duration: 0.8, delay: i * 0.1, repeat: Infinity }}
                    className="w-1 rounded-full bg-gradient-to-t from-brand-500 to-sky-400"
                    style={{ height: `${24 + i * 12}px` }}
                  />
                ))}
              </div>
              <p className="text-sm text-slate-400">Audio visualization preview</p>
            </div>
          </div>
        </div>
      </motion.div>
    </section>
  );
}
