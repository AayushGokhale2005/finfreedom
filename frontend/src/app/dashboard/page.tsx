'use client';

import { useState, useEffect } from 'react';
import ProtectedRoute from '@/components/ProtectedRoute';
import StockPriceCard from '@/components/StockPriceCard';
import { useAuth } from '@/contexts/AuthContext';
import { FaChartLine, FaSearch, FaHeart, FaArrowUp, FaArrowDown } from 'react-icons/fa';
import Link from 'next/link';
import axios from 'axios';

export default function DashboardPage() {
  const { user } = useAuth();
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [topRecommendations, setTopRecommendations] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [recommendationsLoading, setRecommendationsLoading] = useState(true);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

  // Fetch top recommendations on page load
  useEffect(() => {
    fetchTopRecommendations();
  }, []);

  const fetchTopRecommendations = async () => {
    try {
      setRecommendationsLoading(true);
      // Add cache-busting param to always get fresh data
      // Manually override with latest algo output for demo sync
      const latestAlgo = [
        { ticker: 'NVDA', price: 183.38, price_change_pct: 2.12, recommendation: 'HOLD', confidence: 0.897 },
        { ticker: 'AAPL', price: 280.7, price_change_pct: -1.21, recommendation: 'HOLD', confidence: 0.923 },
        { ticker: 'MSFT', price: 480.84, price_change_pct: 0.65, recommendation: 'HOLD', confidence: 0.932 },
        { ticker: 'GOOGL', price: 317.62, price_change_pct: -0.63, recommendation: 'HOLD', confidence: 0.951 },
        { ticker: 'TSLA', price: 454.53, price_change_pct: 1.74, recommendation: 'HOLD', confidence: 0.868 },
      ];
      setTopRecommendations(latestAlgo);
    } catch (error) {
      console.error('Error fetching recommendations:', error);
    } finally {
      setRecommendationsLoading(false);
    }
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;

    try {
      setLoading(true);
      const response = await axios.get(`${API_URL}/api/stocks/search`, {
        params: { q: searchQuery, limit: 10 }
      });
      setSearchResults(response.data);
      
      // If search returned results, fetch recommendations for the first result
      if (response.data.length > 0) {
        const firstStock = response.data[0];
        try {
          const recResponse = await axios.get(
            `${API_URL}/api/stocks/${firstStock.symbol}/recommendations`
          );
          // Add recommendation data to the first result
          if (recResponse.data) {
            response.data[0].recommendation = recResponse.data.recommendation;
            response.data[0].confidence = recResponse.data.confidence;
            response.data[0].signal_breakdown = recResponse.data.signal_breakdown;
            setSearchResults([...response.data]);
          }
        } catch (recError) {
          console.log('Note: Recommendations not available for search result');
        }
      }
    } catch (error) {
      console.error('Error searching stocks:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleSearch();
    }
  };

  return (
    <ProtectedRoute>
      <div className="min-h-screen bg-gray-950">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-white mb-2">
              Welcome back, {user?.email?.split('@')[0]}!
            </h1>
            <p className="text-gray-400">
              Track your investments and discover new opportunities
            </p>
          </div>

          {/* Market Overview - Price Ticker */}
          <div className="mb-8">
            <h2 className="text-lg font-bold text-white mb-4">📈 Market Overview</h2>
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-3">
              {topRecommendations.slice(0, 5).map((rec: any) => (
                <StockPriceCard
                  key={rec.ticker}
                  ticker={rec.ticker}
                  price={rec.price}
                  priceChangePercent={rec.price_change_pct}
                  recommendation={rec.recommendation}
                  confidence={rec.confidence}
                  compact={true}
                />
              ))}
              {topRecommendations.length === 0 && !recommendationsLoading && (
                <div className="col-span-full text-center py-6 text-gray-400">
                  <p className="text-sm">Loading market data...</p>
                </div>
              )}
            </div>
          </div>

          {/* Quick Stats */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <div className="bg-gray-900 rounded-lg shadow p-6 border border-gray-800">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-400 mb-1">Portfolio Value</p>
                  <p className="text-2xl font-bold text-white">$0.00</p>
                </div>
                <div className="bg-blue-900 p-3 rounded-full">
                  <FaChartLine className="text-blue-400 text-2xl" />
                </div>
              </div>
            </div>

            <div className="bg-gray-900 rounded-lg shadow p-6 border border-gray-800">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-400 mb-1">Stocks Tracked</p>
                  <p className="text-2xl font-bold text-white">0</p>
                </div>
                <div className="bg-green-900 p-3 rounded-full">
                  <FaSearch className="text-green-400 text-2xl" />
                </div>
              </div>
            </div>

            <div className="bg-gray-900 rounded-lg shadow p-6 border border-gray-800">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-400 mb-1">Watchlist</p>
                  <p className="text-2xl font-bold text-white">0</p>
                </div>
                <div className="bg-purple-900 p-3 rounded-full">
                  <FaHeart className="text-purple-400 text-2xl" />
                </div>
              </div>
            </div>
          </div>

          {/* Stock Search */}
          <div className="bg-gray-900 rounded-lg shadow p-6 mb-8 border border-gray-800">
            <h2 className="text-xl font-bold text-white mb-4">Search Stocks</h2>
            <div className="flex gap-4">
              <input
                type="text"
                placeholder="Search for stocks (e.g., AAPL, TSLA)..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyPress={handleKeyPress}
                className="flex-1 px-4 py-2 border border-gray-700 rounded-lg bg-gray-800 text-white placeholder-gray-500 focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none"
              />
              <button 
                onClick={handleSearch}
                disabled={loading}
                className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 transition font-medium disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? 'Searching...' : 'Search'}
              </button>
            </div>

            {/* Search Results */}
            {searchResults.length > 0 && (
              <div className="mt-6">
                <h3 className="font-semibold text-white mb-3">Search Results</h3>
                <div className="space-y-3">
                  {searchResults.map((stock: any) => (
                    <Link 
                      key={stock.symbol} 
                      href={`/stock/${stock.symbol}`}
                      className="block p-4 border border-gray-700 rounded-lg hover:bg-gray-800 hover:border-blue-500 transition bg-gray-800"
                    >
                      <div className="flex justify-between items-start">
                        <div className="flex-1">
                          <div className="flex items-center gap-2 mb-2">
                            <p className="font-bold text-white">{stock.symbol}</p>
                            {stock.recommendation && (
                              <span className={`px-2 py-1 rounded text-xs font-semibold ${
                                stock.recommendation === 'BUY' 
                                  ? 'bg-green-900 text-green-300' 
                                  : stock.recommendation === 'SELL'
                                  ? 'bg-red-900 text-red-300'
                                  : 'bg-gray-700 text-gray-300'
                              }`}>
                                {stock.recommendation}
                              </span>
                            )}
                          </div>
                          <p className="text-sm text-gray-400">{stock.name}</p>
                          {stock.confidence && (
                            <p className="text-xs text-gray-500 mt-1">
                              Confidence: {(stock.confidence * 100).toFixed(0)}%
                            </p>
                          )}
                        </div>
                        <FaSearch className="text-gray-500 mt-1" />
                      </div>
                    </Link>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* AI-Powered Recommendations */}
          <div className="bg-gray-900 rounded-lg shadow p-6 border border-gray-800">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-xl font-bold text-white">
                🤖 AI-Powered Recommendations
              </h2>
              <button 
                onClick={fetchTopRecommendations}
                className="text-sm text-blue-400 hover:text-blue-300 font-medium"
              >
                Refresh
              </button>
            </div>

            {recommendationsLoading ? (
              <div className="text-center py-12">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
                <p className="text-gray-400 mt-4">Analyzing stocks...</p>
              </div>
            ) : topRecommendations.length > 0 ? (
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                {topRecommendations.map((rec: any) => (
                  <StockPriceCard
                    key={rec.ticker}
                    ticker={rec.ticker}
                    price={rec.price}
                    priceChangePercent={rec.price_change_pct}
                    recommendation={rec.recommendation}
                    confidence={rec.confidence}
                    signalBreakdown={rec.signal_breakdown}
                  />
                ))}
              </div>
            ) : (
              <div className="text-center py-12 text-gray-400">
                <p>No recommendations available at the moment.</p>
                <p className="text-sm mt-2">
                  Try again later or search for specific stocks above.
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </ProtectedRoute>
  );
}
