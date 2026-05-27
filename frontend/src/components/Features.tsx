import { motion } from 'framer-motion';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, LabelList } from 'recharts';

const insightData = [
  { emotion: 'Happy', score: 82 },
  { emotion: 'Neutral', score: 72 },
  { emotion: 'Sad', score: 58 },
  { emotion: 'Angry', score: 49 },
  { emotion: 'Surprised', score: 46 }
];

const features = [
  {
    title: 'Instant Emotion Detection',
    description: 'Upload audio and get an emotion analysis summary in seconds. No technical skills required.'
  },
  {
    title: 'Human-centered feedback',
    description: 'Designed for clear, actionable results so you can make better decisions with emotional awareness.'
  },
  {
    title: 'Secure local uploads',
    description: 'Process your audio with confidence in a polished interface built for everyday users.'
  }
];

export default function Features() {
  return (
    <motion.section
      initial={{ opacity: 0, y: 24 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.2 }}
      className="grid gap-12 lg:grid-cols-[1fr_0.9fr]"
    >
      <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-10 shadow-2xl shadow-slate-950/20">
        <p className="text-sm uppercase tracking-[0.3em] text-slate-400">Built for users</p>
        <h2 className="mt-4 text-3xl font-semibold text-white">Emotion insights designed for everyone</h2>
        <p className="mt-6 text-slate-300 leading-7">
          Our interface guides you through the emotion detection process with clear visual feedback, fast upload flow, and polished summaries.
          Everything is tailored for a modern, distraction-free experience.
        </p>

        <div className="mt-10 space-y-4">
          {features.map((feature) => (
            <div key={feature.title} className="rounded-3xl bg-slate-950/80 p-5 border border-white/5">
              <h3 className="text-lg font-semibold text-white">{feature.title}</h3>
              <p className="mt-2 text-slate-400 text-sm leading-6">{feature.description}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="rounded-3xl border border-white/10 bg-slate-950/80 p-8">
        <div className="flex items-center justify-between gap-4 mb-8">
          <div>
            <p className="text-sm uppercase tracking-[0.3em] text-slate-400">Emotion trends</p>
            <h3 className="mt-3 text-2xl font-semibold text-white">Audience mood at a glance</h3>
          </div>
        </div>

        <div className="h-[320px]">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={insightData} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
              <XAxis dataKey="emotion" tick={{ fill: '#94a3b8', fontSize: 12 }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fill: '#94a3b8', fontSize: 12 }} axisLine={false} tickLine={false} />
              <Tooltip
                contentStyle={{ background: '#0f172a', border: '1px solid rgba(148, 163, 184, 0.2)', borderRadius: 16 }}
                labelStyle={{ color: '#e2e8f0' }}
                itemStyle={{ color: '#e2e8f0' }}
              />
              <Bar dataKey="score" fill="#38bdf8" radius={[12, 12, 0, 0]}>
                <LabelList dataKey="score" position="top" fill="#e2e8f0" fontSize={12} />
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </motion.section>
  );
}
