import Navbar from './components/Navbar';
import HeroSection from './components/HeroSection';
import PredictionInterface from './components/PredictionInterface';
import Features from './components/Features';
import Footer from './components/Footer';

export default function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 text-slate-100">
      <Navbar />
      <main className="space-y-16 px-6 py-12 md:px-10 lg:px-16 max-w-7xl mx-auto">
        <HeroSection />
        <PredictionInterface />
        <Features />
      </main>
      <Footer />
    </div>
  );
}
