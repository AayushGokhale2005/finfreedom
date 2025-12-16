import Link from "next/link";
import ParticleBackground from "@/components/ParticleBackground";
import GlassCard from "@/components/GlassCard";
import { FaChartLine, FaRobot, FaNewspaper, FaShieldAlt, FaBrain, FaDollarSign, FaArrowUp, FaLock, FaClock } from "react-icons/fa";

export default function Home() {
  return (
    <div className="relative min-h-screen bg-gradient-to-b from-slate-950 via-blue-950 to-slate-950 overflow-hidden">
      <ParticleBackground />
      
      {/* Animated background gradient orbs with glass effect */}
      <div className="fixed top-0 left-1/4 w-96 h-96 bg-blue-500/30 rounded-full blur-3xl -z-5 pointer-events-none animate-pulse"></div>
      <div className="fixed bottom-0 right-1/4 w-96 h-96 bg-cyan-500/30 rounded-full blur-3xl -z-5 pointer-events-none animate-pulse" style={{ animationDelay: '2s' }}></div>
      <div className="fixed top-1/2 right-0 w-80 h-80 bg-purple-500/20 rounded-full blur-3xl -z-5 pointer-events-none animate-pulse" style={{ animationDelay: '1s' }}></div>

      {/* Hero Section */}
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-32 pb-24">
        <div className="text-center mb-16">
          <GlassCard className="inline-block mb-8">
            <p className="text-sm text-blue-300 font-semibold px-6 py-3">Advanced AI-Powered Stock Analysis for Everyone</p>
          </GlassCard>
          
          <h1 className="text-6xl md:text-7xl lg:text-8xl font-bold text-white mb-8 leading-tight">
            Democratizing <span className="gradient-text font-black">Investment Intelligence</span>
          </h1>
          
          <p className="text-xl md:text-2xl text-gray-300 mb-6 max-w-4xl mx-auto leading-relaxed font-light">
            Investment decisions shouldn't require years of experience or expensive advisors. FinFreedom brings institutional-grade AI analysis to retail investors, delivering real-time stock predictions powered by ensemble machine learning models that adapt to market conditions.
          </p>

          <p className="text-lg text-gray-400 mb-12 max-w-3xl mx-auto leading-relaxed">
            Make informed decisions backed by advanced technical analysis, market sentiment evaluation, and three independent AI models working in concert to identify opportunities across the S&P 500.
          </p>

          <div className="flex flex-col sm:flex-row gap-6 justify-center mb-16">
            <Link
              href="/signup"
              className="group relative px-8 py-4 rounded-xl font-semibold text-lg text-white transition-all duration-300 overflow-hidden"
            >
              <div className="absolute inset-0 bg-gradient-to-r from-blue-600 to-cyan-600 rounded-xl"></div>
              <div className="absolute inset-0 bg-gradient-to-r from-blue-500 to-cyan-500 rounded-xl opacity-0 group-hover:opacity-100 transition-opacity"></div>
              <span className="relative flex items-center justify-center gap-2">
                Start Free Trial
                <FaArrowUp className="group-hover:translate-y-0.5 transition-transform" />
              </span>
            </Link>
            
            <Link
              href="/login"
              className="px-8 py-4 rounded-xl font-semibold text-lg glass-effect text-white hover:scale-105 transition-all duration-300"
            >
              Sign In
            </Link>
          </div>

          {/* Key Stats */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-2xl mx-auto">
            <GlassCard className="p-6">
              <div className="text-3xl font-bold gradient-text mb-2">503</div>
              <p className="text-gray-300 text-sm">S&P 500 Stocks Analyzed</p>
            </GlassCard>
            <GlassCard className="p-6">
              <div className="text-3xl font-bold gradient-text mb-2">3</div>
              <p className="text-gray-300 text-sm">Ensemble ML Models</p>
            </GlassCard>
            <GlassCard className="p-6">
              <div className="text-3xl font-bold gradient-text mb-2">Real-Time</div>
              <p className="text-gray-300 text-sm">Live Market Data</p>
            </GlassCard>
          </div>
        </div>
      </div>

      {/* The Problem Section */}
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
        <GlassCard className="p-12 md:p-16 mb-12">
          <h2 className="text-4xl md:text-5xl font-bold text-white mb-8 text-center">
            The Challenge We Solve
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="space-y-4">
              <div className="text-blue-400 text-4xl font-bold">1</div>
              <h3 className="text-2xl font-bold text-white">Information Overload</h3>
              <p className="text-gray-300 leading-relaxed">
                Retail investors face overwhelming amounts of market data, conflicting analyst opinions, and complex technical indicators without a clear way to synthesize them into actionable decisions.
              </p>
            </div>
            
            <div className="space-y-4">
              <div className="text-cyan-400 text-4xl font-bold">2</div>
              <h3 className="text-2xl font-bold text-white">Inconsistent Analysis</h3>
              <p className="text-gray-300 leading-relaxed">
                Traditional analysis relies on single methodologies or individual analyst biases. Market dynamics change rapidly, and yesterday's proven strategy may fail today without adaptive systems.
              </p>
            </div>
            
            <div className="space-y-4">
              <div className="text-blue-300 text-4xl font-bold">3</div>
              <h3 className="text-2xl font-bold text-white">Expensive Tools</h3>
              <p className="text-gray-300 leading-relaxed">
                Professional-grade investment tools cost thousands per month. Retail investors deserve access to the same analytical power without the institutional price tag.
              </p>
            </div>
          </div>
        </GlassCard>

        {/* The Solution Section */}
        <GlassCard className="p-12 md:p-16">
          <h2 className="text-4xl md:text-5xl font-bold text-white mb-12 text-center">
            Our Solution: Ensemble Intelligence
          </h2>
          
          <div className="space-y-8">
            <div className="flex gap-8 items-start">
              <div className="flex-shrink-0">
                <div className="flex items-center justify-center h-16 w-16 rounded-xl bg-gradient-to-br from-blue-500/20 to-blue-600/10">
                  <FaBrain className="text-blue-400 text-2xl" />
                </div>
              </div>
              <div>
                <h3 className="text-2xl font-bold text-white mb-3">Three Independent AI Models</h3>
                <p className="text-gray-300 leading-relaxed mb-4">
                  Our system combines Random Forest, Gradient Boosting, and Neural Networks. Each model brings unique strengths: Random Forest excels at non-linear patterns, Gradient Boosting captures complex relationships, and Neural Networks identify emerging market dynamics. By combining their predictions through intelligent decision-making, we achieve superior accuracy.
                </p>
                <div className="flex flex-wrap gap-3">
                  <span className="px-3 py-1 rounded-full bg-blue-500/20 text-blue-300 text-sm border border-blue-500/30">Random Forest</span>
                  <span className="px-3 py-1 rounded-full bg-cyan-500/20 text-cyan-300 text-sm border border-cyan-500/30">Gradient Boosting</span>
                  <span className="px-3 py-1 rounded-full bg-purple-500/20 text-purple-300 text-sm border border-purple-500/30">Neural Networks</span>
                </div>
              </div>
            </div>

            <div className="flex gap-8 items-start">
              <div className="flex-shrink-0">
                <div className="flex items-center justify-center h-16 w-16 rounded-xl bg-gradient-to-br from-green-500/20 to-green-600/10">
                  <FaChartLine className="text-green-400 text-2xl" />
                </div>
              </div>
              <div>
                <h3 className="text-2xl font-bold text-white mb-3">Advanced Technical Analysis</h3>
                <p className="text-gray-300 leading-relaxed mb-4">
                  We compute 100+ technical indicators in real-time: RSI for momentum, MACD for trend confirmation, Bollinger Bands for volatility, moving averages for trend direction, and market regime detection. These indicators feed directly into our ML models for context-aware predictions.
                </p>
                <div className="flex flex-wrap gap-3">
                  <span className="px-3 py-1 rounded-full bg-green-500/20 text-green-300 text-sm border border-green-500/30">RSI & Momentum</span>
                  <span className="px-3 py-1 rounded-full bg-green-500/20 text-green-300 text-sm border border-green-500/30">MACD & Trends</span>
                  <span className="px-3 py-1 rounded-full bg-green-500/20 text-green-300 text-sm border border-green-500/30">Volatility Detection</span>
                </div>
              </div>
            </div>

            <div className="flex gap-8 items-start">
              <div className="flex-shrink-0">
                <div className="flex items-center justify-center h-16 w-16 rounded-xl bg-gradient-to-br from-orange-500/20 to-orange-600/10">
                  <FaClock className="text-orange-400 text-2xl" />
                </div>
              </div>
              <div>
                <h3 className="text-2xl font-bold text-white mb-3">Real-Time Intelligence</h3>
                <p className="text-gray-300 leading-relaxed">
                  Live data from Yahoo Finance feeds our pipeline continuously. Predictions update with market movements, ensuring you always have the latest insights. No stale data, no delays—pure real-time analysis.
                </p>
              </div>
            </div>
          </div>
        </GlassCard>
      </div>

      {/* Features Section */}
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
        <div className="text-center mb-16">
          <h2 className="text-4xl md:text-5xl font-bold text-white mb-4">
            What You Get
          </h2>
          <p className="text-xl text-gray-400">
            Institutional-grade tools designed for every investor
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
          <GlassCard className="p-8 group">
            <div className="bg-gradient-to-br from-blue-500/20 to-blue-600/10 w-16 h-16 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
              <FaChartLine className="text-blue-300 text-2xl" />
            </div>
            <h3 className="text-xl font-bold text-white mb-3">Real-Time Predictions</h3>
            <p className="text-gray-400 leading-relaxed">
              Get instant AI predictions for any S&P 500 stock with confidence scores
            </p>
          </GlassCard>

          <GlassCard className="p-8 group">
            <div className="bg-gradient-to-br from-green-500/20 to-green-600/10 w-16 h-16 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
              <FaBrain className="text-green-300 text-2xl" />
            </div>
            <h3 className="text-xl font-bold text-white mb-3">ML Ensemble</h3>
            <p className="text-gray-400 leading-relaxed">
              Three independent models combined for superior prediction accuracy
            </p>
          </GlassCard>

          <GlassCard className="p-8 group">
            <div className="bg-gradient-to-br from-purple-500/20 to-purple-600/10 w-16 h-16 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
              <FaNewspaper className="text-purple-300 text-2xl" />
            </div>
            <h3 className="text-xl font-bold text-white mb-3">Market Analysis</h3>
            <p className="text-gray-400 leading-relaxed">
              100+ technical indicators and market regime detection
            </p>
          </GlassCard>

          <GlassCard className="p-8 group">
            <div className="bg-gradient-to-br from-orange-500/20 to-orange-600/10 w-16 h-16 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
              <FaShieldAlt className="text-orange-300 text-2xl" />
            </div>
            <h3 className="text-xl font-bold text-white mb-3">Secure & Private</h3>
            <p className="text-gray-400 leading-relaxed">
              Enterprise security with Firebase authentication
            </p>
          </GlassCard>
        </div>
      </div>

      {/* Technology Stack */}
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
        <div className="text-center mb-16">
          <h2 className="text-4xl md:text-5xl font-bold text-white mb-4">
            Built with Industry-Leading Technology
          </h2>
        </div>

        <GlassCard className="p-12 md:p-16">
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-8">
            {/* scikit-learn */}
            <div className="text-center flex flex-col items-center gap-4">
              <div className="w-16 h-16 rounded-xl bg-gradient-to-br from-orange-500/20 to-orange-600/10 flex items-center justify-center text-3xl">
                📦
              </div>
              <div>
                <p className="font-semibold text-white text-sm">scikit-learn</p>
                <p className="text-xs text-gray-400">ML Models</p>
              </div>
            </div>

            {/* Python */}
            <div className="text-center flex flex-col items-center gap-4">
              <div className="w-16 h-16 rounded-xl bg-gradient-to-br from-blue-500/20 to-blue-600/10 flex items-center justify-center text-3xl">
                🐍
              </div>
              <div>
                <p className="font-semibold text-white text-sm">Python</p>
                <p className="text-xs text-gray-400">Core Engine</p>
              </div>
            </div>

            {/* FastAPI */}
            <div className="text-center flex flex-col items-center gap-4">
              <div className="w-16 h-16 rounded-xl bg-gradient-to-br from-green-500/20 to-green-600/10 flex items-center justify-center text-3xl">
                ⚡
              </div>
              <div>
                <p className="font-semibold text-white text-sm">FastAPI</p>
                <p className="text-xs text-gray-400">Backend API</p>
              </div>
            </div>

            {/* Next.js */}
            <div className="text-center flex flex-col items-center gap-4">
              <div className="w-16 h-16 rounded-xl bg-gradient-to-br from-slate-500/20 to-slate-600/10 flex items-center justify-center text-3xl">
                ⚛
              </div>
              <div>
                <p className="font-semibold text-white text-sm">Next.js 14</p>
                <p className="text-xs text-gray-400">Frontend UI</p>
              </div>
            </div>

            {/* Firebase */}
            <div className="text-center flex flex-col items-center gap-4">
              <div className="w-16 h-16 rounded-xl bg-gradient-to-br from-yellow-500/20 to-yellow-600/10 flex items-center justify-center text-3xl">
                🔥
              </div>
              <div>
                <p className="font-semibold text-white text-sm">Firebase</p>
                <p className="text-xs text-gray-400">Auth & Database</p>
              </div>
            </div>

            {/* Yahoo Finance */}
            <div className="text-center flex flex-col items-center gap-4">
              <div className="w-16 h-16 rounded-xl bg-gradient-to-br from-purple-500/20 to-purple-600/10 flex items-center justify-center text-3xl">
                📊
              </div>
              <div>
                <p className="font-semibold text-white text-sm">Yahoo Finance</p>
                <p className="text-xs text-gray-400">Market Data</p>
              </div>
            </div>
          </div>
        </GlassCard>
      </div>

      {/* How It Works */}
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
        <h3 className="text-3xl font-bold text-white mb-8 text-center">How It Works</h3>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {[
            { num: 1, title: "Search", desc: "Find any S&P 500 stock instantly" },
            { num: 2, title: "Analyze", desc: "AI evaluates 100+ indicators" },
            { num: 3, title: "Predict", desc: "Get ensemble predictions & confidence" },
            { num: 4, title: "Decide", desc: "Make informed investment decisions" }
          ].map((step) => (
            <div key={step.num} className="relative">
              <GlassCard className="p-6 h-full text-center">
                <div className="inline-flex items-center justify-center w-12 h-12 rounded-full bg-gradient-to-br from-blue-500 to-cyan-500 text-white font-bold mb-4">
                  {step.num}
                </div>
                <h4 className="font-bold text-white mb-2">{step.title}</h4>
                <p className="text-sm text-gray-400">{step.desc}</p>
              </GlassCard>
            </div>
          ))}
        </div>
      </div>

      {/* CTA Section */}
      <div className="relative max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
        <GlassCard className="p-12 md:p-16 text-center overflow-hidden">
          <div className="absolute inset-0 bg-gradient-to-r from-blue-600/20 via-cyan-600/20 to-blue-600/20 opacity-30 pointer-events-none"></div>
          <div className="relative z-10">
            <h2 className="text-3xl md:text-5xl font-bold text-white mb-6">
              Start Making Smarter Investment Decisions
            </h2>
            <p className="text-xl text-gray-300 mb-10 max-w-2xl mx-auto">
              Join investors who are using AI-powered analysis to outperform the market. No experience required, just intelligent analysis.
            </p>
            <div className="flex flex-col sm:flex-row gap-6 justify-center">
              <Link
                href="/signup"
                className="group relative px-8 py-4 rounded-xl font-semibold text-lg text-white transition-all duration-300 overflow-hidden"
              >
                <div className="absolute inset-0 bg-gradient-to-r from-blue-600 to-cyan-600 rounded-xl"></div>
                <div className="absolute inset-0 bg-gradient-to-r from-blue-500 to-cyan-500 rounded-xl opacity-0 group-hover:opacity-100 transition-opacity"></div>
                <span className="relative flex items-center justify-center gap-2">
                  <FaDollarSign /> Create Free Account
                </span>
              </Link>
              <Link
                href="/login"
                className="px-8 py-4 rounded-xl font-semibold text-lg glass-effect text-white hover:scale-105 transition-all duration-300"
              >
                Sign In to Dashboard
              </Link>
            </div>
          </div>
        </GlassCard>
      </div>

      {/* Footer */}
      <div className="relative border-t border-white/10 mt-24 py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
            <div>
              <h4 className="font-bold text-white mb-4">FinFreedom</h4>
              <p className="text-gray-400 text-sm">Democratizing investment intelligence through advanced AI analysis</p>
            </div>
            <div>
              <h5 className="font-semibold text-white mb-4">Product</h5>
              <ul className="space-y-2 text-gray-400 text-sm">
                <li><Link href="#" className="hover:text-blue-400 transition">Features</Link></li>
                <li><Link href="#" className="hover:text-blue-400 transition">Pricing</Link></li>
                <li><Link href="#" className="hover:text-blue-400 transition">Documentation</Link></li>
              </ul>
            </div>
            <div>
              <h5 className="font-semibold text-white mb-4">Company</h5>
              <ul className="space-y-2 text-gray-400 text-sm">
                <li><Link href="#" className="hover:text-blue-400 transition">About</Link></li>
                <li><Link href="#" className="hover:text-blue-400 transition">Blog</Link></li>
                <li><Link href="#" className="hover:text-blue-400 transition">Contact</Link></li>
              </ul>
            </div>
            <div>
              <h5 className="font-semibold text-white mb-4">Legal</h5>
              <ul className="space-y-2 text-gray-400 text-sm">
                <li><Link href="#" className="hover:text-blue-400 transition">Privacy</Link></li>
                <li><Link href="#" className="hover:text-blue-400 transition">Terms</Link></li>
                <li><Link href="#" className="hover:text-blue-400 transition">Disclaimer</Link></li>
              </ul>
            </div>
          </div>
          <div className="border-t border-white/10 pt-8 text-center text-gray-400 text-sm">
            <p>&copy; 2024 FinFreedom. All rights reserved. Not financial advice.</p>
          </div>
        </div>
      </div>
    </div>
  );
}
