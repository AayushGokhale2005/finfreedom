'use client';

import ProtectedRoute from '@/components/ProtectedRoute';
import { useAuth } from '@/contexts/AuthContext';
import { FaChartLine, FaSearch, FaHeart } from 'react-icons/fa';

export default function DashboardPage() {
  const { user } = useAuth();

  return (
    <ProtectedRoute>
      <div className="min-h-screen bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              Welcome back, {user?.email?.split('@')[0]}!
            </h1>
            <p className="text-gray-600">
              Track your investments and discover new opportunities
            </p>
          </div>

          {/* Quick Stats */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600 mb-1">Portfolio Value</p>
                  <p className="text-2xl font-bold text-gray-900">$0.00</p>
                </div>
                <div className="bg-blue-100 p-3 rounded-full">
                  <FaChartLine className="text-blue-600 text-2xl" />
                </div>
              </div>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600 mb-1">Stocks Tracked</p>
                  <p className="text-2xl font-bold text-gray-900">0</p>
                </div>
                <div className="bg-green-100 p-3 rounded-full">
                  <FaSearch className="text-green-600 text-2xl" />
                </div>
              </div>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600 mb-1">Watchlist</p>
                  <p className="text-2xl font-bold text-gray-900">0</p>
                </div>
                <div className="bg-purple-100 p-3 rounded-full">
                  <FaHeart className="text-purple-600 text-2xl" />
                </div>
              </div>
            </div>
          </div>

          {/* Stock Search */}
          <div className="bg-white rounded-lg shadow p-6 mb-8">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Search Stocks</h2>
            <div className="flex gap-4">
              <input
                type="text"
                placeholder="Search for stocks (e.g., AAPL, TSLA)..."
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none text-black"
              />
              <button className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 transition font-medium">
                Search
              </button>
            </div>
          </div>

          {/* Recommended Stocks */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-4">
              Recommended for You
            </h2>
            <div className="text-center py-12 text-gray-500">
              <p>No recommendations yet.</p>
              <p className="text-sm mt-2">
                Start tracking stocks to get personalized recommendations!
              </p>
            </div>
          </div>
        </div>
      </div>
    </ProtectedRoute>
  );
}
