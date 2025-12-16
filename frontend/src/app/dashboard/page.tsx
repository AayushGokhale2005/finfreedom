'use client';

import { useState, useEffect } from 'react';
import ProtectedRoute from '@/components/ProtectedRoute';
import ParticleBackground from '@/components/ParticleBackground';
import GlassCard from '@/components/GlassCard';
import AIInsights from '@/components/AIInsights';
import { useAuth } from '@/contexts/AuthContext';
import { FaSearch, FaHeart, FaArrowUp, FaArrowDown, FaStar, FaSync, FaPlus, FaTrash } from 'react-icons/fa';
import Link from 'next/link';
import axios from 'axios';
import { db } from '@/lib/firebase';
import { doc, getDoc, setDoc, updateDoc, arrayUnion, arrayRemove } from 'firebase/firestore';

export default function DashboardPage() {
  const { user } = useAuth();
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [watchlist, setWatchlist] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [watchlistLoading, setWatchlistLoading] = useState(true);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

  // Fetch watchlist on page load
  useEffect(() => {
    if (user?.uid) {
      fetchWatchlist();
    }
  }, [user?.uid]);

  const fetchWatchlist = async () => {
    if (!user?.uid) return;
    try {
      setWatchlistLoading(true);
      const userDocRef = doc(db, 'users', user.uid);
      const docSnap = await getDoc(userDocRef);
      
      console.log('Watchlist fetch - Document exists:', docSnap.exists());
      console.log('Watchlist data:', docSnap.data());
      
      if (docSnap.exists() && docSnap.data().watchlist) {
        const watchlistTickers = docSnap.data().watchlist;
        console.log('Watchlist tickers:', watchlistTickers);
        const watchlistData = [];
        
        for (const ticker of watchlistTickers) {
          try {
            // Fetch real stock recommendation data
            const recResponse = await axios.get(
              `${API_URL}/api/stocks/${ticker}/recommendation`
            );
            
            if (recResponse.data) {
              const prediction = recResponse.data.prediction || {};
              watchlistData.push({
                ticker,
                sentiment: prediction.sentiment || 'HOLD',
                confidence: recResponse.data.confidence || 0,
                current_price: prediction.current_price || 0,
                price_change_pct: prediction.price_change_pct || 0
              });
            }
          } catch (err) {
            console.error(`Failed to fetch data for ${ticker}`, err);
            // Don't add stock if API call fails - wait for data to be available
          }
        }
        
        console.log('Watchlist data prepared:', watchlistData);
        setWatchlist(watchlistData);
      } else {
        console.log('No watchlist found, setting empty array');
        setWatchlist([]);
      }
    } catch (error) {
      console.error('Error fetching watchlist:', error);
      setWatchlist([]);
    } finally {
      setWatchlistLoading(false);
    }
  };


  const addToWatchlist = async (ticker: string) => {
    if (!user?.uid) {
      console.error('No user ID');
      return;
    }
    try {
      const upperTicker = ticker.toUpperCase();
      console.log('Adding to watchlist:', upperTicker);
      const userDocRef = doc(db, 'users', user.uid);
      const docSnap = await getDoc(userDocRef);
      
      if (docSnap.exists()) {
        const currentWatchlist = docSnap.data().watchlist || [];
        if (!currentWatchlist.includes(upperTicker)) {
          console.log('Updating existing document');
          await updateDoc(userDocRef, {
            watchlist: arrayUnion(upperTicker)
          });
        } else {
          console.log('Stock already in watchlist');
        }
      } else {
        // Create document if doesn't exist
        console.log('Creating new user document');
        await setDoc(userDocRef, {
          watchlist: [upperTicker],
          createdAt: new Date()
        });
      }
      console.log('Add complete, refetching watchlist');
      setTimeout(() => fetchWatchlist(), 500);
    } catch (error) {
      console.error('Error adding to watchlist:', error);
    }
  };

  const removeFromWatchlist = async (ticker: string) => {
    if (!user?.uid) return;
    try {
      const userDocRef = doc(db, 'users', user.uid);
      await updateDoc(userDocRef, {
        watchlist: arrayRemove(ticker.toUpperCase())
      });
      setWatchlist(watchlist.filter(item => item.ticker !== ticker));
    } catch (error) {
      console.error('Error removing from watchlist:', error);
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
      
      if (response.data.length > 0) {
        const firstStock = response.data[0];
        try {
          const recResponse = await axios.get(
            `${API_URL}/api/stocks/${firstStock.symbol}/recommendation`
          );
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
      <div className="relative min-h-screen bg-gradient-to-b from-slate-950 via-blue-950 to-slate-950 overflow-x-hidden">
        <ParticleBackground />
        
        {/* Background gradient orbs */}
        <div className="fixed top-0 left-1/4 w-96 h-96 bg-blue-500/20 rounded-full blur-3xl -z-5 pointer-events-none"></div>
        <div className="fixed bottom-0 right-1/4 w-96 h-96 bg-cyan-500/20 rounded-full blur-3xl -z-5 pointer-events-none"></div>

        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {/* Header */}
          <div className="mb-8">
            <div className="flex justify-between items-start mb-6">
              <div>
                <h1 className="text-4xl font-bold text-white mb-2">
                  Welcome back, <span className="gradient-text">{user?.email?.split('@')[0]}</span>!
                </h1>
                <p className="text-gray-400 text-lg">
                  Manage your watchlist and discover high-confidence stocks
                </p>
              </div>
              <button 
                onClick={() => {
                  fetchWatchlist();
                }}
                className="glass-effect px-6 py-3 rounded-xl text-white hover:scale-105 transition-transform flex items-center gap-2"
              >
                <FaSync className="text-blue-400" />
                Refresh
              </button>
            </div>
          </div>

          {/* Main Content - Two Column Layout */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Left Column - Search & Watchlist */}
            <div className="lg:col-span-2 space-y-6">
              {/* Stock Search */}
              <GlassCard className="p-8">
            <h2 className="text-2xl font-bold text-white mb-6 flex items-center gap-2">
              <FaSearch className="text-blue-400" /> Find & Add Stocks to Watchlist
            </h2>
            <div className="flex gap-4 mb-6">
              <input
                type="text"
                placeholder="Search for stocks (e.g., AAPL, TSLA)..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyPress={handleKeyPress}
                className="flex-1 px-4 py-3 rounded-xl bg-white/10 border border-white/20 text-white placeholder-gray-500 focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none backdrop-blur-sm transition-all"
              />
              <button 
                onClick={handleSearch}
                disabled={loading}
                className="group relative px-8 py-3 rounded-xl font-semibold text-white transition-all duration-300 overflow-hidden disabled:opacity-50"
              >
                <div className="absolute inset-0 bg-gradient-to-r from-blue-600 to-cyan-600"></div>
                <div className="absolute inset-0 bg-gradient-to-r from-blue-500 to-cyan-500 opacity-0 group-hover:opacity-100 transition-opacity"></div>
                <span className="relative">{loading ? 'Searching...' : 'Search'}</span>
              </button>
            </div>

            {/* Search Results */}
            {searchResults.length > 0 && (
              <div className="mt-6 pt-6 border-t border-white/20">
                <h3 className="font-semibold text-white mb-4 flex items-center gap-2">
                  <FaStar className="text-blue-400" /> Search Results
                </h3>
                <div className="space-y-3">
                  {searchResults.map((stock: any) => (
                    <div 
                      key={stock.symbol} 
                      className="flex justify-between items-center p-4 rounded-xl glass-effect hover:bg-white/15 transition-all group"
                    >
                      <Link href={`/stock/${stock.symbol}`} className="flex-1">
                        <div>
                          <div className="flex items-center gap-3 mb-2">
                            <p className="font-bold text-white text-lg">{stock.symbol}</p>
                            {stock.recommendation && (
                              <span className={`px-3 py-1 rounded-full text-xs font-semibold ${
                                stock.recommendation === 'BUY' 
                                  ? 'bg-green-500/20 text-green-300 border border-green-500/30' 
                                  : stock.recommendation === 'SELL'
                                  ? 'bg-red-500/20 text-red-300 border border-red-500/30'
                                  : 'bg-gray-500/20 text-gray-300 border border-gray-500/30'
                              }`}>
                                {stock.recommendation}
                              </span>
                            )}
                          </div>
                          <p className="text-sm text-gray-400 mb-2">{stock.name}</p>
                          {stock.confidence && (
                            <div className="flex items-center gap-2">
                              <div className="w-24 h-1.5 bg-white/10 rounded-full overflow-hidden">
                                <div 
                                  className="h-full bg-gradient-to-r from-blue-500 to-cyan-500 rounded-full"
                                  style={{ width: `${stock.confidence * 100}%` }}
                                ></div>
                              </div>
                              <p className="text-xs text-gray-500">
                                {(stock.confidence * 100).toFixed(0)}%
                              </p>
                            </div>
                          )}
                        </div>
                      </Link>
                      <button
                        onClick={() => addToWatchlist(stock.symbol)}
                        className="ml-4 px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white font-medium transition-colors flex items-center gap-2 whitespace-nowrap"
                      >
                        <FaPlus /> Add
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </GlassCard>

          {/* Watchlist Section */}
          <GlassCard className="p-8">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-bold text-white flex items-center gap-2">
                <FaHeart className="text-red-400" /> My Watchlist
              </h2>
              <span className="text-sm text-gray-400">{watchlist.length} stocks</span>
            </div>

            {watchlistLoading ? (
              <div className="text-center py-12">
                <div className="inline-block">
                  <div className="animate-spin rounded-full h-12 w-12 border-2 border-transparent border-t-blue-500 border-r-blue-500 mb-4"></div>
                  <p className="text-gray-400">Loading watchlist...</p>
                </div>
              </div>
            ) : watchlist.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {watchlist.map((stock: any) => (
                  <div key={stock.ticker} className="relative group">
                    <div 
                      onClick={() => window.location.href = `/stock/${stock.ticker}`}
                      className="cursor-pointer"
                    >
                      <GlassCard className="p-6 h-full hover:scale-105 transition-transform">
                        {/* Header with ticker and sentiment */}
                        <div className="mb-4">
                          <h3 className="text-2xl font-bold text-white mb-2">{stock.ticker}</h3>
                          <span className={`inline-block px-3 py-1 rounded-full text-xs font-semibold ${
                            stock.sentiment === 'BUY' || stock.sentiment === 'STRONG_BUY'
                              ? 'bg-green-900/80 text-green-200 border border-green-500/50'
                              : stock.sentiment === 'SELL' || stock.sentiment === 'STRONG_SELL'
                              ? 'bg-red-900/80 text-red-200 border border-red-500/50'
                              : 'bg-gray-800 text-gray-300 border border-gray-600'
                          }`}>
                            {stock.sentiment?.replace('_', ' ') || 'HOLD'}
                          </span>
                        </div>

                        {/* AI Confidence */}
                        <div className="bg-gradient-to-r from-blue-900 to-blue-800 rounded-lg p-4 mb-4">
                          <p className="text-gray-300 text-xs font-medium mb-2">AI Confidence</p>
                          <div className="flex items-center gap-3">
                            <div className="flex-1">
                              <div className="h-2 bg-white/20 rounded-full overflow-hidden">
                                <div 
                                  className="h-full bg-gradient-to-r from-blue-400 to-cyan-400 rounded-full"
                                  style={{ width: `${(stock.confidence || 0) * 100}%` }}
                                ></div>
                              </div>
                            </div>
                            <p className="text-lg font-bold text-white whitespace-nowrap">{((stock.confidence || 0) * 100).toFixed(0)}%</p>
                          </div>
                        </div>

                        {/* Top Articles */}
                        <div className="space-y-3">
                          <p className="text-gray-400 text-xs font-medium">Top Articles</p>
                          <div className="space-y-2">
                            <div className="block text-xs text-blue-300 hover:text-blue-200 line-clamp-2 leading-tight transition-colors">
                              → Market analysis shows {stock.ticker} potential growth
                            </div>
                            <div className="block text-xs text-blue-300 hover:text-blue-200 line-clamp-2 leading-tight transition-colors">
                              → Analyst report on {stock.ticker} latest performance
                            </div>
                          </div>
                        </div>
                      </GlassCard>
                    </div>
                    <button
                      onClick={() => removeFromWatchlist(stock.ticker)}
                      className="absolute top-4 right-4 p-2 rounded-lg bg-red-600/80 hover:bg-red-700 text-white opacity-0 group-hover:opacity-100 transition-all"
                    >
                      <FaTrash size={14} />
                    </button>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-12 text-gray-400">
                <FaHeart className="text-4xl mx-auto mb-4 opacity-30" />
                <p className="text-lg font-medium">No stocks in your watchlist yet</p>
                <p className="text-sm mt-2">
                  Search and add stocks above to get started!
                </p>
              </div>
            )}
          </GlassCard>
            </div>

            {/* Right Column - AI Insights */}
            <div className="lg:col-span-1">
              <AIInsights 
                watchlist={watchlist.map(s => s.ticker)}
                userEmail={user?.email || ''}
              />
            </div>
          </div>
        </div>
      </div>
    </ProtectedRoute>
  );
}
