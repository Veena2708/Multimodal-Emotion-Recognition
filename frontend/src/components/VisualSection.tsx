import { ResponsiveContainer, ScatterChart, Scatter, XAxis, YAxis, Tooltip, Legend, Cell, CartesianGrid } from 'recharts';
import { motion } from 'framer-motion';
import { confusionMatrix, tsnePoints } from '../data/metrics';

const labelColors: Record<string, string> = {
  angry: '#f97316',
  disgust: '#22c55e',
  fear: '#f43f5e',
  happy: '#38bdf8',
  neutral: '#ffffff',
  pleasant: '#c084fc',
  sad: '#a855f7'
};

export default function VisualSection() {
  return (
    <section id="visuals" className="rounded-[2rem] border border-white/10 bg-slate-900/90 p-6 shadow-soft sm:p-8">
      <div className="grid gap-8 xl:grid-cols-[0.9fr_1.1fr]">
        <motion.div
          initial={{ opacity: 0, x: -24 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.7 }}
          className="rounded-[2rem] border border-white/10 bg-slate-950/90 p-6"
        >
          <p className="text-sm uppercase tracking-[0.3em] text-slate-400">Confusion matrix</p>
          <h2 className="mt-3 text-3xl font-semibold text-white">Prediction class accuracy</h2>
          <p className="mt-3 text-slate-400">
            Visualize how the model distributes emotion predictions across the seven TESS classes.
          </p>

          <div className="mt-8 overflow-x-auto rounded-[1.75rem] border border-white/10 bg-slate-950/80 p-4">
            <div className="grid min-w-[24rem] gap-2 text-sm text-slate-400">
              <div className="grid grid-cols-[6rem_repeat(7,minmax(0,1fr))] gap-2 px-3 py-2 text-slate-300">
                <span className="text-right font-semibold">Predicted</span>
                {confusionMatrix.labels.map((label) => (
                  <span key={label} className="text-center font-semibold text-slate-300">
                    {label}
                  </span>
                ))}
              </div>
              {confusionMatrix.values.map((row, rowIndex) => (
                <div key={rowIndex} className="grid grid-cols-[6rem_repeat(7,minmax(0,1fr))] gap-2 rounded-3xl bg-white/5 px-3 py-3">
                  <span className="text-right font-semibold text-slate-200">{confusionMatrix.labels[rowIndex]}</span>
                  {row.map((value, cellIndex) => (
                    <div
                      key={cellIndex}
                      className="rounded-3xl bg-slate-950/90 px-2 py-3 text-center font-semibold"
                      style={{
                        background: rowIndex === cellIndex ? 'rgba(56, 189, 248, 0.18)' : 'transparent'
                      }}
                    >
                      {value}
                    </div>
                  ))}
                </div>
              ))}
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, x: 24 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.7, delay: 0.1 }}
          className="rounded-[2rem] border border-white/10 bg-slate-950/90 p-6"
        >
          <p className="text-sm uppercase tracking-[0.3em] text-slate-400">t-SNE clusters</p>
          <h2 className="mt-3 text-3xl font-semibold text-white">Emotion representation space</h2>
          <p className="mt-3 text-slate-400">Explore how the learned features cluster by emotion label in a 2D projection.</p>

          <div className="mt-8 h-[460px] rounded-[1.75rem] border border-white/10 bg-slate-950/80 p-4">
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart margin={{ top: 10, right: 10, bottom: 10, left: 10 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="x" stroke="#cbd5e1" tick={{ fill: '#cbd5e1', fontSize: 12 }} />
                <YAxis dataKey="y" stroke="#cbd5e1" tick={{ fill: '#cbd5e1', fontSize: 12 }} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #334155' }} cursor={{ strokeDasharray: '3 3' }} />
                <Legend wrapperStyle={{ color: '#cbd5e1' }} />
                <Scatter name="t-SNE" data={tsnePoints} fill="#38bdf8">
                  {tsnePoints.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={labelColors[entry.label] ?? '#38bdf8'} />
                  ))}
                </Scatter>
              </ScatterChart>
            </ResponsiveContainer>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
