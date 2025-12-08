'use client';

import { FaArrowUp, FaArrowDown } from 'react-icons/fa';
import Link from 'next/link';

interface StockPriceCardProps {
  ticker: string;
  price: number;
  priceChange?: number;
  priceChangePercent?: number;
  recommendation?: 'BUY' | 'SELL' | 'HOLD';
  confidence?: number;
  signalBreakdown?: Record<string, { signal: string; value?: number }>;
  compact?: boolean;
}

export default function StockPriceCard({
  ticker,
  price,
  priceChange,
  priceChangePercent = 0,
  recommendation = 'HOLD',
  confidence = 0.5,
  signalBreakdown,
  compact = false,
}: StockPriceCardProps) {
  const isPositive = priceChangePercent >= 0;
  const recommendationColors = {
    BUY: 'bg-green-100 text-green-800',
    SELL: 'bg-red-100 text-red-800',
    HOLD: 'bg-gray-100 text-gray-800',
  };

  if (compact) {
    // Compact horizontal layout for tickers/headers
    return (
      <Link href={`/stock/${ticker}`}>
        <div className="flex items-center justify-between p-3 border border-gray-200 rounded-lg hover:shadow-md transition hover:border-blue-300 cursor-pointer">
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-1">
              <h4 className="font-bold text-gray-900">{ticker}</h4>
              <span className={`px-2 py-0.5 rounded text-xs font-semibold ${recommendationColors[recommendation]}`}>
                {recommendation}
              </span>
            </div>
            <p className="text-lg font-semibold text-gray-900">${price.toFixed(2)}</p>
          </div>
          <div className={`text-right ${isPositive ? 'text-green-600' : 'text-red-600'}`}>
            <div className="flex items-center justify-end gap-1 text-sm font-bold">
              {isPositive ? <FaArrowUp /> : <FaArrowDown />}
              <span>{Math.abs(priceChangePercent).toFixed(2)}%</span>
            </div>
            <p className="text-xs text-gray-500 mt-0.5">{(confidence * 100).toFixed(0)}% conf</p>
          </div>
        </div>
      </Link>
    );
  }

  // Full card layout
  return (
    <Link href={`/stock/${ticker}`}>
      <div className="block p-6 border border-gray-200 rounded-lg hover:shadow-lg transition hover:border-blue-300 cursor-pointer h-full">
        {/* Header */}
        <div className="flex justify-between items-start mb-4">
          <div>
            <h3 className="font-bold text-2xl text-gray-900">{ticker}</h3>
            <span
              className={`inline-block mt-2 px-3 py-1 rounded-full text-sm font-semibold ${
                recommendationColors[recommendation]
              }`}
            >
              {recommendation}
            </span>
          </div>
          {priceChangePercent !== 0 && (
            <div className={`text-right ${isPositive ? 'text-green-600' : 'text-red-600'}`}>
              <div className="flex items-center justify-end gap-1 text-lg font-bold">
                {isPositive ? <FaArrowUp /> : <FaArrowDown />}
                <span>{Math.abs(priceChangePercent).toFixed(2)}%</span>
              </div>
              {priceChange !== undefined && (
                <p className="text-xs text-gray-500 mt-1">
                  {isPositive ? '+' : ''}{priceChange.toFixed(2)}
                </p>
              )}
            </div>
          )}
        </div>

        {/* Price Highlight */}
        <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg p-4 mb-4">
          <p className="text-gray-600 text-sm font-medium mb-1">Current Price</p>
          <p className="text-4xl font-bold text-gray-900">${price.toFixed(2)}</p>
          <p className="text-xs text-gray-500 mt-2">Last updated from market data</p>
        </div>

        {/* Metrics */}
        <div className="grid grid-cols-2 gap-3 mb-4">
          <div className="bg-gray-50 rounded p-3">
            <p className="text-xs text-gray-600 font-medium">Confidence</p>
            <p className="text-lg font-semibold text-gray-900 mt-1">
              {(confidence * 100).toFixed(0)}%
            </p>
          </div>
          <div className="bg-gray-50 rounded p-3">
            <p className="text-xs text-gray-600 font-medium">Signal</p>
            <div className="mt-2 w-full bg-gray-300 rounded-full h-2">
              <div
                className={`h-2 rounded-full transition-all ${
                  recommendation === 'BUY'
                    ? 'bg-green-500'
                    : recommendation === 'SELL'
                    ? 'bg-red-500'
                    : 'bg-gray-500'
                }`}
                style={{ width: `${(confidence * 100).toFixed(0)}%` }}
              />
            </div>
          </div>
        </div>

        {/* Technical Signals */}
        {signalBreakdown && Object.keys(signalBreakdown).length > 0 && (
          <div>
            <p className="text-xs font-semibold text-gray-700 mb-2">Technical Signals</p>
            <div className="flex flex-wrap gap-2">
              {Object.entries(signalBreakdown).map(([key, value]) => (
                <span
                  key={key}
                  className={`text-xs px-2 py-1 rounded font-medium ${
                    value.signal === 'BUY'
                      ? 'bg-green-100 text-green-800'
                      : value.signal === 'SELL'
                      ? 'bg-red-100 text-red-800'
                      : 'bg-gray-100 text-gray-800'
                  }`}
                >
                  {key.replace('_', ' ')}: {value.signal}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </Link>
  );
}
