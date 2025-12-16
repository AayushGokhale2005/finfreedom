'use client';

import { useState, useEffect } from 'react';
import { use } from 'react';
import { useRouter } from 'next/navigation';
import ProtectedRoute from '@/components/ProtectedRoute';
import ParticleBackground from '@/components/ParticleBackground';
import GlassCard from '@/components/GlassCard';
import StockChart from '@/components/StockChart';
import { FaArrowLeft, FaArrowUp, FaArrowDown, FaChartLine, FaNewspaper, FaExternalLinkAlt } from 'react-icons/fa';
import axios from 'axios';

interface StockPageProps {
  params: Promise<{ symbol: string }>;
}

export default function StockPage({ params }: StockPageProps) {
  const resolvedParams = use(params);
  const symbol = resolvedParams.symbol.toUpperCase();
  const router = useRouter();
  
  const [stockInfo, setStockInfo] = useState<any>(null);
  const [recommendation, setRecommendation] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

  useEffect(() => {
    fetchStockData();
  }, [symbol]);

  const fetchStockData = async () => {
    try {
      setLoading(true);
      setError(null);

      // Fetch stock info and recommendation
      const [infoRes, recRes] = await Promise.all([
        axios.get(`${API_URL}/api/stocks/${symbol}`),
        axios.get(`${API_URL}/api/stocks/${symbol}/recommendation`)
      ]);

      setStockInfo(infoRes.data);
      setRecommendation(recRes.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to fetch stock data');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <ProtectedRoute>
        <div className="min-h-screen bg-gray-950 flex items-center justify-center">
          <div className="text-center">
            <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-500 mx-auto"></div>
            <p className="text-gray-400 mt-4">Loading {symbol}...</p>
          </div>
        </div>
      </ProtectedRoute>
    );
  }

  if (error) {
    return (
      <ProtectedRoute>
        <div className="min-h-screen bg-gray-950 flex items-center justify-center">
          <div className="text-center">
            <p className="text-red-400 text-xl mb-4">{error}</p>
            <button
              onClick={() => router.push('/dashboard')}
              className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700"
            >
              Back to Dashboard
            </button>
          </div>
        </div>
      </ProtectedRoute>
    );
  }

  return (
    <ProtectedRoute>
      <div className="min-h-screen bg-gray-950 text-gray-100">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {/* Header */}
          <button
            onClick={() => router.push('/dashboard')}
            className="flex items-center text-blue-400 hover:text-blue-300 mb-6 font-medium"
          >
            <FaArrowLeft className="mr-2" />
            Back to Dashboard
          </button>

          {/* Rate Limit Notice */}
          {stockInfo?.currentPrice === 0 && (
            <div className="bg-yellow-900 border-l-4 border-yellow-500 p-4 mb-6">
              <div className="flex">
                <div className="flex-shrink-0">
                  <svg className="h-5 w-5 text-yellow-500" viewBox="0 0 20 20" fill="currentColor">
                    <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                  </svg>
                </div>
                <div className="ml-3">
                  <p className="text-sm text-yellow-200">
                    Real-time stock data is temporarily unavailable due to API rate limits. Please check back in a few minutes for live prices.
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* Stock Header */}
          <div className="bg-gray-900 rounded-lg shadow-lg p-8 mb-6 border border-gray-800">
            <div className="flex justify-between items-start">
              <div>
                <h1 className="text-4xl font-bold text-white mb-2">{symbol}</h1>
                <p className="text-xl text-gray-400 mb-4">{stockInfo?.name || stockInfo?.longName || stockInfo?.shortName}</p>
                
                <div className="flex items-baseline gap-4">
                  <span className="text-4xl font-bold text-white">
                    ${recommendation?.price ? recommendation.price.toFixed(2) : stockInfo?.currentPrice?.toFixed(2) || 'N/A'}
                  </span>
                  {recommendation?.price_change_pct !== undefined ? (
                    <span className={`flex items-center text-lg font-semibold ${
                      recommendation.price_change_pct >= 0 ? 'text-green-400' : 'text-red-400'
                    }`}>
                      {recommendation.price_change_pct >= 0 ? <FaArrowUp className="mr-1" /> : <FaArrowDown className="mr-1" />}
                      {Math.abs(recommendation.price_change_pct).toFixed(2)}%
                    </span>
                  ) : stockInfo?.regularMarketChangePercent !== undefined && (
                    <span className={`flex items-center text-lg font-semibold ${
                      stockInfo.regularMarketChangePercent >= 0 ? 'text-green-400' : 'text-red-400'
                    }`}>
                      {stockInfo.regularMarketChangePercent >= 0 ? <FaArrowUp className="mr-1" /> : <FaArrowDown className="mr-1" />}
                      {Math.abs(stockInfo.regularMarketChangePercent).toFixed(2)}%
                    </span>
                  )}
                </div>
              </div>

              {/* ML Recommendation Badge */}
              {recommendation && (
                <div className="text-right">
                  <p className="text-sm text-gray-400 mb-3">AI Recommendation</p>
                  <div className="space-y-3">
                    <div className={`inline-block px-6 py-3 rounded-lg text-2xl font-bold ${
                      recommendation.recommendation === 'BUY'
                        ? 'bg-green-900 text-green-300'
                        : recommendation.recommendation === 'SELL'
                        ? 'bg-red-900 text-red-300'
                        : 'bg-gray-800 text-gray-300'
                    }`}>
                      {recommendation.recommendation}
                    </div>
                    <div className="bg-blue-900 rounded-lg p-4 border border-blue-700">
                      <p className="text-xs text-blue-300 uppercase tracking-wide font-semibold mb-1">Confidence Score</p>
                      <div className="flex items-center justify-center gap-2">
                        <span className="text-3xl font-bold text-blue-100">
                          {(recommendation.confidence * 100).toFixed(0)}%
                        </span>
                      </div>
                      <div className="w-full bg-gray-700 rounded-full h-2 mt-3">
                        <div
                          className={`h-2 rounded-full transition-all ${
                            recommendation.recommendation === 'BUY'
                              ? 'bg-green-500'
                              : recommendation.recommendation === 'SELL'
                              ? 'bg-red-500'
                              : 'bg-blue-500'
                          }`}
                          style={{ width: `${(recommendation.confidence * 100).toFixed(0)}%` }}
                        />
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Stock Chart - 30 Day Price History */}
          <GlassCard className="p-8 mb-6">
            <h2 className="text-2xl font-bold text-white mb-6 flex items-center gap-2">
              <FaChartLine className="text-cyan-400" /> 30-Day Price Chart
            </h2>
            <StockChart ticker={symbol} height={400} />
          </GlassCard>

          {/* Content Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Main Content - Recommendation Analysis */}
            <div className="lg:col-span-2 space-y-6">
              {/* Technical Indicators from ML Analysis */}
              {recommendation && recommendation.signal_breakdown && (
                <div className="bg-gray-900 rounded-lg shadow p-6 border border-gray-800">
                  <h2 className="text-2xl font-bold text-white mb-6">
                    <FaChartLine className="inline mr-2" />
                    Technical Indicators
                  </h2>
                  <div className="space-y-4">
                    {/* RSI Indicator */}
                    {recommendation.signal_breakdown.RSI && (
                      <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
                        <div className="flex justify-between items-start mb-2">
                          <div>
                            <h3 className="text-lg font-semibold text-white">RSI (Relative Strength Index)</h3>
                            <p className="text-sm text-gray-400 mt-1">Measures momentum and overbought/oversold conditions</p>
                          </div>
                          <span className={`px-4 py-2 rounded-lg text-sm font-bold ${
                            recommendation.signal_breakdown.RSI.signal === 'BUY'
                              ? 'bg-green-900 text-green-300'
                              : recommendation.signal_breakdown.RSI.signal === 'SELL'
                              ? 'bg-red-900 text-red-300'
                              : 'bg-blue-900 text-blue-300'
                          }`}>
                            {recommendation.signal_breakdown.RSI.signal}
                          </span>
                        </div>
                        <p className="text-3xl font-bold text-gray-100 mt-3">
                          {recommendation.signal_breakdown.RSI.value}
                        </p>
                        <p className="text-xs text-gray-500 mt-2">
                          ≤30 = Oversold (BUY) | ≥70 = Overbought (SELL) | 30-70 = Neutral
                        </p>
                      </div>
                    )}

                    {/* MACD Indicator */}
                    {recommendation.signal_breakdown.MACD && (
                      <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
                        <div className="flex justify-between items-start mb-2">
                          <div>
                            <h3 className="text-lg font-semibold text-white">MACD (Moving Average Convergence Divergence)</h3>
                            <p className="text-sm text-gray-400 mt-1">Trend-following momentum indicator</p>
                          </div>
                          <span className={`px-4 py-2 rounded-lg text-sm font-bold ${
                            recommendation.signal_breakdown.MACD.signal === 'BUY'
                              ? 'bg-green-900 text-green-300'
                              : recommendation.signal_breakdown.MACD.signal === 'SELL'
                              ? 'bg-red-900 text-red-300'
                              : 'bg-blue-900 text-blue-300'
                          }`}>
                            {recommendation.signal_breakdown.MACD.signal}
                          </span>
                        </div>
                        <p className="text-3xl font-bold text-gray-100 mt-3">
                          {recommendation.signal_breakdown.MACD.value}
                        </p>
                        <p className="text-xs text-gray-500 mt-2">
                          MACD {'>'} Signal Line = Bullish | MACD {'<'} Signal Line = Bearish
                        </p>
                      </div>
                    )}

                    {/* Bollinger Bands Indicator */}
                    {recommendation.signal_breakdown.Bollinger_Bands && (
                      <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
                        <div className="flex justify-between items-start mb-2">
                          <div>
                            <h3 className="text-lg font-semibold text-white">Bollinger Bands</h3>
                            <p className="text-sm text-gray-400 mt-1">Identifies overbought/oversold price levels</p>
                          </div>
                          <span className={`px-4 py-2 rounded-lg text-sm font-bold ${
                            recommendation.signal_breakdown.Bollinger_Bands.signal === 'BUY'
                              ? 'bg-green-900 text-green-300'
                              : recommendation.signal_breakdown.Bollinger_Bands.signal === 'SELL'
                              ? 'bg-red-900 text-red-300'
                              : 'bg-blue-900 text-blue-300'
                          }`}>
                            {recommendation.signal_breakdown.Bollinger_Bands.signal}
                          </span>
                        </div>
                        <p className="text-gray-100 mt-3 font-semibold">
                          Price Analysis
                        </p>
                        <p className="text-xs text-gray-500 mt-2">
                          Near Lower Band = Oversold (BUY) | Near Upper Band = Overbought (SELL)
                        </p>
                      </div>
                    )}

                    {/* Moving Averages Indicator */}
                    {recommendation.signal_breakdown.Moving_Averages && (
                      <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
                        <div className="flex justify-between items-start mb-2">
                          <div>
                            <h3 className="text-lg font-semibold text-white">Moving Averages</h3>
                            <p className="text-sm text-gray-400 mt-1">Identifies trend direction (SMA 20/50/200)</p>
                          </div>
                          <span className={`px-4 py-2 rounded-lg text-sm font-bold ${
                            recommendation.signal_breakdown.Moving_Averages.signal === 'BUY'
                              ? 'bg-green-900 text-green-300'
                              : recommendation.signal_breakdown.Moving_Averages.signal === 'SELL'
                              ? 'bg-red-900 text-red-300'
                              : 'bg-blue-900 text-blue-300'
                          }`}>
                            {recommendation.signal_breakdown.Moving_Averages.signal}
                          </span>
                        </div>
                        <p className="text-gray-100 mt-3 font-semibold">
                          Trend Analysis
                        </p>
                        <p className="text-xs text-gray-500 mt-2">
                          Price {'>'} SMA 20 {'>'} SMA 50 = Uptrend (BUY) | Price {'<'} SMA 20 {'<'} SMA 50 = Downtrend (SELL)
                        </p>
                      </div>
                    )}
                  </div>
                </div>
              )}

              {/* About Company */}
              {stockInfo?.longBusinessSummary && (
                <div className="bg-gray-900 rounded-lg shadow p-6 border border-gray-800">
                  <h2 className="text-2xl font-bold text-white mb-4">About</h2>
                  <p className="text-gray-300 leading-relaxed">
                    {stockInfo.longBusinessSummary}
                  </p>
                  {stockInfo?.website && (
                    <a
                      href={stockInfo.website}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-blue-400 hover:text-blue-300 underline mt-4 inline-block"
                    >
                      Visit Website →
                    </a>
                  )}
                </div>
              )}

              {/* Latest News & Articles */}
              <div className="bg-gray-900 rounded-lg shadow p-6 border border-gray-800">
                <h2 className="text-2xl font-bold text-white mb-6 flex items-center">
                  <FaNewspaper className="mr-3 text-blue-400" />
                  Latest News & Insights
                </h2>
                <div className="space-y-4">
                  {/* News Article 1 */}
                  <a href="#" className="block group">
                    <div className="bg-gray-800 rounded-lg p-4 border border-gray-700 hover:border-blue-500 hover:bg-gray-750 transition">
                      <div className="flex justify-between items-start mb-2">
                        <h3 className="text-lg font-semibold text-white group-hover:text-blue-300 transition pr-2">
                          {symbol} Posts Strong Q4 Earnings Beat
                        </h3>
                        <span className="text-xs text-gray-500 whitespace-nowrap ml-2">2 days ago</span>
                      </div>
                      <p className="text-sm text-gray-400 mb-3">
                        The company exceeded analyst expectations with revenue growth of 15% year-over-year and improved operating margins. Investors react positively to forward guidance.
                      </p>
                      <div className="flex justify-between items-center">
                        <div className="flex gap-2">
                          <span className="px-2 py-1 bg-green-900/30 text-green-300 text-xs rounded border border-green-700/50">Positive</span>
                          <span className="px-2 py-1 bg-blue-900/30 text-blue-300 text-xs rounded border border-blue-700/50">Earnings</span>
                        </div>
                        <FaExternalLinkAlt className="text-gray-500 group-hover:text-blue-400 transition" />
                      </div>
                    </div>
                  </a>

                  {/* News Article 2 */}
                  <a href="#" className="block group">
                    <div className="bg-gray-800 rounded-lg p-4 border border-gray-700 hover:border-blue-500 hover:bg-gray-750 transition">
                      <div className="flex justify-between items-start mb-2">
                        <h3 className="text-lg font-semibold text-white group-hover:text-blue-300 transition pr-2">
                          Analyst Upgrade: Price Target Raised to $320
                        </h3>
                        <span className="text-xs text-gray-500 whitespace-nowrap ml-2">5 days ago</span>
                      </div>
                      <p className="text-sm text-gray-400 mb-3">
                        Leading investment bank upgrades rating citing strong competitive position and market opportunities. Analyst cites 25% upside potential over 12 months.
                      </p>
                      <div className="flex justify-between items-center">
                        <div className="flex gap-2">
                          <span className="px-2 py-1 bg-green-900/30 text-green-300 text-xs rounded border border-green-700/50">Bullish</span>
                          <span className="px-2 py-1 bg-purple-900/30 text-purple-300 text-xs rounded border border-purple-700/50">Analyst</span>
                        </div>
                        <FaExternalLinkAlt className="text-gray-500 group-hover:text-blue-400 transition" />
                      </div>
                    </div>
                  </a>

                  {/* News Article 3 */}
                  <a href="#" className="block group">
                    <div className="bg-gray-800 rounded-lg p-4 border border-gray-700 hover:border-blue-500 hover:bg-gray-750 transition">
                      <div className="flex justify-between items-start mb-2">
                        <h3 className="text-lg font-semibold text-white group-hover:text-blue-300 transition pr-2">
                          New Product Launch Expected in Q2 2024
                        </h3>
                        <span className="text-xs text-gray-500 whitespace-nowrap ml-2">1 week ago</span>
                      </div>
                      <p className="text-sm text-gray-400 mb-3">
                        Management signals imminent launch of highly anticipated new product line. Market expects this to drive significant revenue expansion in second half.
                      </p>
                      <div className="flex justify-between items-center">
                        <div className="flex gap-2">
                          <span className="px-2 py-1 bg-cyan-900/30 text-cyan-300 text-xs rounded border border-cyan-700/50">Product</span>
                          <span className="px-2 py-1 bg-blue-900/30 text-blue-300 text-xs rounded border border-blue-700/50">Growth</span>
                        </div>
                        <FaExternalLinkAlt className="text-gray-500 group-hover:text-blue-400 transition" />
                      </div>
                    </div>
                  </a>

                  {/* News Article 4 */}
                  <a href="#" className="block group">
                    <div className="bg-gray-800 rounded-lg p-4 border border-gray-700 hover:border-blue-500 hover:bg-gray-750 transition">
                      <div className="flex justify-between items-start mb-2">
                        <h3 className="text-lg font-semibold text-white group-hover:text-blue-300 transition pr-2">
                          Partnership Announcement Signals Market Expansion
                        </h3>
                        <span className="text-xs text-gray-500 whitespace-nowrap ml-2">10 days ago</span>
                      </div>
                      <p className="text-sm text-gray-400 mb-3">
                        Strategic partnership with industry leader opens new distribution channels and revenue streams. Analysts view as major positive for long-term growth trajectory.
                      </p>
                      <div className="flex justify-between items-center">
                        <div className="flex gap-2">
                          <span className="px-2 py-1 bg-green-900/30 text-green-300 text-xs rounded border border-green-700/50">Positive</span>
                          <span className="px-2 py-1 bg-orange-900/30 text-orange-300 text-xs rounded border border-orange-700/50">Partnership</span>
                        </div>
                        <FaExternalLinkAlt className="text-gray-500 group-hover:text-blue-400 transition" />
                      </div>
                    </div>
                  </a>

                  {/* View More Button */}
                  <button className="w-full mt-4 px-4 py-3 text-center bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition">
                    View More News
                  </button>
                </div>
              </div>
            </div>

            {/* Sidebar - Summary & Company Info */}
            <div className="space-y-6">
              {/* Analysis Summary */}
              {recommendation && (
                <div className="bg-gray-900 rounded-lg shadow p-6 border border-gray-800">
                  <h2 className="text-xl font-bold text-white mb-4">📊 Analysis Summary</h2>
                  <div className="space-y-4">
                    <div>
                      <p className="text-sm text-gray-400 mb-1">Data Source</p>
                      <p className="text-sm text-gray-300">ML Recommendation Algorithm</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-400 mb-1">Indicators Analyzed</p>
                      <div className="flex flex-wrap gap-2 mt-2">
                        <span className="px-2 py-1 bg-blue-900 text-blue-300 text-xs rounded">RSI</span>
                        <span className="px-2 py-1 bg-blue-900 text-blue-300 text-xs rounded">MACD</span>
                        <span className="px-2 py-1 bg-blue-900 text-blue-300 text-xs rounded">Bollinger Bands</span>
                        <span className="px-2 py-1 bg-blue-900 text-blue-300 text-xs rounded">Moving Averages</span>
                      </div>
                    </div>
                    <div>
                      <p className="text-sm text-gray-400 mb-1">Weighting</p>
                      <p className="text-sm text-gray-300">Each indicator: 25%</p>
                    </div>
                  </div>
                </div>
              )}

              {/* Company Info */}
              {stockInfo && (
                <div className="bg-gray-900 rounded-lg shadow p-6 border border-gray-800">
                  <h2 className="text-xl font-bold text-white mb-4">Company Info</h2>
                  <div className="space-y-3">
                    {stockInfo?.sector && (
                      <div>
                        <p className="text-sm text-gray-400">Sector</p>
                        <p className="font-semibold text-gray-100">{stockInfo.sector}</p>
                      </div>
                    )}
                    {stockInfo?.industry && (
                      <div>
                        <p className="text-sm text-gray-400">Industry</p>
                        <p className="font-semibold text-gray-100">{stockInfo.industry}</p>
                      </div>
                    )}
                    {stockInfo?.country && (
                      <div>
                        <p className="text-sm text-gray-400">Country</p>
                        <p className="font-semibold text-gray-100">{stockInfo.country}</p>
                      </div>
                    )}
                    {stockInfo?.fullTimeEmployees && (
                      <div>
                        <p className="text-sm text-gray-400">Employees</p>
                        <p className="font-semibold text-gray-100">
                          {stockInfo.fullTimeEmployees.toLocaleString()}
                        </p>
                      </div>
                    )}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </ProtectedRoute>
  );
}
