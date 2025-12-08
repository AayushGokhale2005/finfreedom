'use client';

import { useState, useEffect } from 'react';
import { use } from 'react';
import { useRouter } from 'next/navigation';
import ProtectedRoute from '@/components/ProtectedRoute';
import { FaArrowLeft, FaArrowUp, FaArrowDown, FaChartLine } from 'react-icons/fa';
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
  const [metrics, setMetrics] = useState<any>(null);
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

      // Fetch stock info, recommendations, and metrics in parallel
      const [infoRes, recRes, metricsRes] = await Promise.all([
        axios.get(`${API_URL}/api/viewstock/${symbol}`),
        axios.get(`${API_URL}/api/stocks/${symbol}/recommendations`),
        axios.get(`${API_URL}/api/stocks/${symbol}/metrics`).catch(() => null)
      ]);

      setStockInfo(infoRes.data);
      setRecommendation(recRes.data);
      if (metricsRes) {
        setMetrics(metricsRes.data);
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to fetch stock data');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <ProtectedRoute>
        <div className="min-h-screen bg-gray-50 flex items-center justify-center">
          <div className="text-center">
            <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-600 mx-auto"></div>
            <p className="text-gray-600 mt-4">Loading {symbol}...</p>
          </div>
        </div>
      </ProtectedRoute>
    );
  }

  if (error) {
    return (
      <ProtectedRoute>
        <div className="min-h-screen bg-gray-50 flex items-center justify-center">
          <div className="text-center">
            <p className="text-red-600 text-xl mb-4">{error}</p>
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
      <div className="min-h-screen bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {/* Header */}
          <button
            onClick={() => router.push('/dashboard')}
            className="flex items-center text-blue-600 hover:text-blue-700 mb-6 font-medium"
          >
            <FaArrowLeft className="mr-2" />
            Back to Dashboard
          </button>

          {/* Rate Limit Notice */}
          {stockInfo?.currentPrice === 0 && (
            <div className="bg-yellow-50 border-l-4 border-yellow-400 p-4 mb-6">
              <div className="flex">
                <div className="flex-shrink-0">
                  <svg className="h-5 w-5 text-yellow-400" viewBox="0 0 20 20" fill="currentColor">
                    <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                  </svg>
                </div>
                <div className="ml-3">
                  <p className="text-sm text-yellow-700">
                    Real-time stock data is temporarily unavailable due to API rate limits. Please check back in a few minutes for live prices.
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* Stock Header */}
          <div className="bg-white rounded-lg shadow-lg p-8 mb-6">
            <div className="flex justify-between items-start">
              <div>
                <h1 className="text-4xl font-bold text-gray-900 mb-2">{symbol}</h1>
                <p className="text-xl text-gray-600 mb-4">{stockInfo?.name || stockInfo?.longName || stockInfo?.shortName}</p>
                
                <div className="flex items-baseline gap-4">
                  <span className="text-4xl font-bold text-gray-900">
                    ${recommendation?.price ? recommendation.price.toFixed(2) : stockInfo?.currentPrice?.toFixed(2) || 'N/A'}
                  </span>
                  {recommendation?.price_change_pct !== undefined ? (
                    <span className={`flex items-center text-lg font-semibold ${
                      recommendation.price_change_pct >= 0 ? 'text-green-600' : 'text-red-600'
                    }`}>
                      {recommendation.price_change_pct >= 0 ? <FaArrowUp className="mr-1" /> : <FaArrowDown className="mr-1" />}
                      {Math.abs(recommendation.price_change_pct).toFixed(2)}%
                    </span>
                  ) : stockInfo?.regularMarketChangePercent !== undefined && (
                    <span className={`flex items-center text-lg font-semibold ${
                      stockInfo.regularMarketChangePercent >= 0 ? 'text-green-600' : 'text-red-600'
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
                  <p className="text-sm text-gray-600 mb-2">AI Recommendation</p>
                  <div className={`inline-block px-6 py-3 rounded-lg text-2xl font-bold ${
                    recommendation.recommendation === 'BUY'
                      ? 'bg-green-100 text-green-800'
                      : recommendation.recommendation === 'SELL'
                      ? 'bg-red-100 text-red-800'
                      : 'bg-gray-100 text-gray-800'
                  }`}>
                    {recommendation.recommendation}
                  </div>
                  <p className="text-sm text-gray-600 mt-2">
                    Confidence: {(recommendation.confidence * 100).toFixed(0)}%
                  </p>
                </div>
              )}
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Main Info */}
            <div className="lg:col-span-2 space-y-6">
              {/* Key Metrics */}
              <div className="bg-white rounded-lg shadow p-6">
                <h2 className="text-2xl font-bold text-gray-900 mb-4">Key Metrics</h2>
                <div className="grid grid-cols-2 gap-6">
                  <div>
                    <p className="text-sm text-gray-600">Market Cap</p>
                    <p className="text-lg font-semibold text-gray-900">
                      ${(stockInfo?.marketCap / 1e9).toFixed(2)}B
                    </p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">P/E Ratio</p>
                    <p className="text-lg font-semibold text-gray-900">
                      {stockInfo?.trailingPE?.toFixed(2) || 'N/A'}
                    </p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">52 Week High</p>
                    <p className="text-lg font-semibold text-gray-900">
                      ${stockInfo?.fiftyTwoWeekHigh?.toFixed(2) || 'N/A'}
                    </p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">52 Week Low</p>
                    <p className="text-lg font-semibold text-gray-900">
                      ${stockInfo?.fiftyTwoWeekLow?.toFixed(2) || 'N/A'}
                    </p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Volume</p>
                    <p className="text-lg font-semibold text-gray-900">
                      {(stockInfo?.volume / 1e6).toFixed(2)}M
                    </p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Avg Volume</p>
                    <p className="text-lg font-semibold text-gray-900">
                      {(stockInfo?.averageVolume / 1e6).toFixed(2)}M
                    </p>
                  </div>
                </div>
              </div>

              {/* Technical Analysis Metrics */}
              {metrics && (
                <div className="bg-white rounded-lg shadow p-6">
                  <h2 className="text-2xl font-bold text-gray-900 mb-4">
                    <FaChartLine className="inline mr-2" />
                    Technical Analysis
                  </h2>
                  <div className="grid grid-cols-2 gap-6">
                    <div>
                      <p className="text-sm text-gray-600">50-Day MA</p>
                      <p className="text-lg font-semibold text-gray-900">
                        ${metrics.ma_50?.toFixed(2) || 'N/A'}
                      </p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-600">200-Day MA</p>
                      <p className="text-lg font-semibold text-gray-900">
                        ${metrics.ma_200?.toFixed(2) || 'N/A'}
                      </p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-600">Trend</p>
                      <p className={`text-lg font-semibold ${
                        metrics.trend === 'Bullish' ? 'text-green-600' : 
                        metrics.trend === 'Bearish' ? 'text-red-600' : 'text-gray-900'
                      }`}>
                        {metrics.trend || 'N/A'}
                      </p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-600">Volatility</p>
                      <p className="text-lg font-semibold text-gray-900">
                        {metrics.volatility?.toFixed(2)}%
                      </p>
                    </div>
                  </div>
                </div>
              )}

              {/* Company Description */}
              {stockInfo?.longBusinessSummary && (
                <div className="bg-white rounded-lg shadow p-6">
                  <h2 className="text-2xl font-bold text-gray-900 mb-4">About</h2>
                  <p className="text-gray-700 leading-relaxed">
                    {stockInfo.longBusinessSummary}
                  </p>
                  {stockInfo?.website && (
                    <a
                      href={stockInfo.website}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-blue-600 hover:underline mt-4 inline-block"
                    >
                      Visit Website →
                    </a>
                  )}
                </div>
              )}
            </div>

            {/* Sidebar */}
            <div className="space-y-6">
              {/* ML Analysis */}
              {recommendation && recommendation.signal_breakdown && (
                <div className="bg-white rounded-lg shadow p-6">
                  <h2 className="text-xl font-bold text-gray-900 mb-4">
                    🤖 ML Analysis
                  </h2>
                  <div className="space-y-4">
                    {Object.entries(recommendation.signal_breakdown).map(([key, value]: [string, any]) => (
                      <div key={key} className="border-b border-gray-200 pb-3 last:border-0">
                        <div className="flex justify-between items-center">
                          <span className="text-sm font-medium text-gray-700">
                            {key.replace('_', ' ')}
                          </span>
                          <span className={`px-3 py-1 rounded-full text-xs font-semibold ${
                            value.signal === 'BUY'
                              ? 'bg-green-100 text-green-800'
                              : value.signal === 'SELL'
                              ? 'bg-red-100 text-red-800'
                              : 'bg-gray-100 text-gray-800'
                          }`}>
                            {value.signal}
                          </span>
                        </div>
                        {value.value !== undefined && (
                          <p className="text-xs text-gray-500 mt-1">
                            Value: {value.value}
                          </p>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Company Info */}
              <div className="bg-white rounded-lg shadow p-6">
                <h2 className="text-xl font-bold text-gray-900 mb-4">Company Info</h2>
                <div className="space-y-3">
                  <div>
                    <p className="text-sm text-gray-600">Sector</p>
                    <p className="font-semibold text-gray-900">{stockInfo?.sector || 'N/A'}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Industry</p>
                    <p className="font-semibold text-gray-900">{stockInfo?.industry || 'N/A'}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Country</p>
                    <p className="font-semibold text-gray-900">{stockInfo?.country || 'N/A'}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Employees</p>
                    <p className="font-semibold text-gray-900">
                      {stockInfo?.fullTimeEmployees?.toLocaleString() || 'N/A'}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </ProtectedRoute>
  );
}
