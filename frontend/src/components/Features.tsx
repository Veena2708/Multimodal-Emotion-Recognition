export default function Features() {
  return (
    <section id="features" className="rounded-3xl border border-white/10 bg-slate-900/70 p-8">
      <h2 className="text-3xl font-bold">Word-held-out evaluation</h2>
      <p className="mt-3 text-slate-300">2,800 acted recordings · 200 distinct words · 7 classes · 560 test recordings over 40 unseen words.</p>
      <div className="grid gap-4 sm:grid-cols-3 mt-6">
        {[['Majority baseline','14.29%'],['Speech','93.93%'],['Fusion','94.46%']].map(([label,score]) => <div key={label} className="rounded-xl border border-white/10 bg-slate-950 p-5"><p className="text-slate-400">{label}</p><p className="text-3xl font-bold mt-2">{score}</p></div>)}
      </div>
      <p className="mt-5 text-slate-300">All words occur equally across all classes. The fusion encoder ignores unseen words, so the small gain does not establish text value. The split is not speaker-independent; results are not real-world accuracy.</p>
    </section>
  );
}
