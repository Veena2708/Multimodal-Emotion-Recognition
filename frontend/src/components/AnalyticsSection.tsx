import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, LineChart, Line } from 'recharts';
import { motion } from 'framer-motion';
import { comparisonData, emotionPerformance } from '../data/metrics';

export default function AnalyticsSection() {
  return (
    <section id="analytics" className="rounded-[2rem] border border-white/10 bg-slate-900/90 p-6 shadow-soft sm:p-8">
      <div className="grid gap-8 xl:grid-cols-[1.2fr_0.8fr]">
        <div>
          <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <p className="text-sm uppercase tracking-[0.3em] text-slate-400">Model comparison</p>
              <h2 className="mt-3 text-3xl font-semibold text-white sm:text-4xl">Where each model shines</h2>
            </div>
            <div className="rounded-full border border-white/10 bg-white/5 px-4 py-3 text-sm text-slate-300">
              Accuracy comparison with fusion insights
            </div>
          </div>

          <div className="mt-8 rounded-[2rem] bg-slate-950/80 p-4">
            <ResponsiveContainer width="100%" height={320}>
              <BarChart data={comparisonData} margin={{ top: 18, right: 12, bottom: 10, left: 0 }}>
                <CartesianGrid strokeDasharray="4 4" stroke="#334155" />
                <XAxis dataKey="name" stroke="#cbd5e1" />
                <YAxis stroke="#cbd5e1" domain={[0, 100]} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #334155' }} />
                <Legend wrapperStyle={{ color: '#cbd5e1' }} />
                <Bar dataKey="score" name="Accuracy" fill="#38bdf8" radius={[12, 12, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.1 }}
          className="rounded-[2rem] bg-slate-950/80 p-6"
        >
          <p className="text-sm uppercase tracking-[0.3em] text-slate-400">Emotion performance</p>
          <h3 className="mt-3 text-2xl font-semibold text-white">Class-wise accuracy insights</h3>
          <p className="mt-3 text-slate-400">
            Compare how each emotion is recognized and identify the classes where fusion delivers the clearest gains.
          </p>

          <div className="mt-6 h-[320px]">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={emotionPerformance} margin={{ top: 16, right: 20, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="emotion" stroke="#cbd5e1" interval={0} />
                <YAxis stroke="#cbd5e1" domain={[0, 1]} tickFormatter={(value) => `${value * 100}%`} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #334155' }} formatter={(value: number) => `${Math.round(value * 100)}%`} />
                <Legend wrapperStyle={{ color: '#cbd5e1' }} />
                <Line type="monotone" dataKey="accuracy" name="Accuracy" stroke="#38bdf8" strokeWidth={3} dot={{ r: 4 }} />
                <Line type="monotone" dataKey="f1" name="F1 Score" stroke="#8b5cf6" strokeWidth={3} dot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
