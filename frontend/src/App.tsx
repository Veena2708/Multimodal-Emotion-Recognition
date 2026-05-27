import { useState } from 'react';
import { motion } from 'framer-motion';
import Navbar from './components/Navbar';
import HeroSection from './components/HeroSection';
import PredictionInterface from './components/PredictionInterface';
import EmotionResult from './components/EmotionResult';
import Features from './components/Features';
import Footer from './components/Footer';

interface PredictionResult {
  emotion: string;
  confidence: number;
}

function App() {
  const [prediction, setPrediction] = useState<PredictionResult | null>(null);
  const [audioFile, setAudioFile] = useState<File | null>(null);

  const handlePrediction = (result: PredictionResult, audio: File) => {
    setPrediction(result);
    setAudioFile(audio);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 text-slate-100">
      <div className="pointer-events-none absolute inset-0 overflow-hidden">
        <div className="absolute -top-40 left-1/4 h-80 w-80 rounded-full bg-brand-500/20 blur-3xl" />
        <div className="absolute -bottom-40 right-1/4 h-96 w-96 rounded-full bg-sky-500/10 blur-3xl" />
      </div>

      <div className="relative z-10 flex flex-col min-h-screen">
        <Navbar />
        <main className="flex-1 space-y-20 px-6 py-12 md:px-10 lg:px-16 max-w-7xl mx-auto w-full">
          <HeroSection />
          <PredictionInterface onPrediction={handlePrediction} />
          {prediction && audioFile && <EmotionResult result={prediction} audioFile={audioFile} />}
          <Features />
        </main>
        <Footer />
      </div>
    </div>
  );
}

export default App;
