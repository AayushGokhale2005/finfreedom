'use client';

import { FaArrowUp, FaArrowDown } from 'react-icons/fa';
import Link from 'next/link';

interface StockPriceCardProps {
  ticker: string;
  price: number;
  priceChange?: number;
  priceChangePercent?: number;
  recommendation?: 'BUY' | 'SELL' | 'HOLD';
  sentiment?: 'STRONG_BUY' | 'BUY' | 'HOLD' | 'SELL' | 'STRONG_SELL';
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
  sentiment = 'HOLD',
  confidence = 0.5,
  signalBreakdown,
  compact = false,
}: StockPriceCardProps) {
  const isPositive = priceChangePercent >= 0;
  const recommendationColors = {
    BUY: 'bg-green-900 text-green-300',
    SELL: 'bg-red-900 text-red-300',
    HOLD: 'bg-gray-800 text-gray-300',
  };

  const sentimentColors = {
    STRONG_BUY: 'bg-green-900/80 text-green-200 border border-green-500/50',
    BUY: 'bg-green-900/60 text-green-300 border border-green-500/30',
    HOLD: 'bg-gray-800 text-gray-300 border border-gray-600',
    SELL: 'bg-red-900/60 text-red-300 border border-red-500/30',
    STRONG_SELL: 'bg-red-900/80 text-red-200 border border-red-500/50',
  };

  if (compact) {
    // Compact horizontal layout for tickers/headers
    return (
      <Link href={`/stock/${ticker}`}>
        <div className="flex items-center justify-between p-3 border border-gray-700 rounded-lg hover:shadow-md transition hover:border-blue-500 cursor-pointer bg-gray-900">
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-1">
              <h4 className="font-bold text-white">{ticker}</h4>
              <span className={`px-2 py-0.5 rounded text-xs font-semibold ${sentimentColors[sentiment]}`}>
                {sentiment.replace('_', ' ')}
              </span>
            </div>
            <p className="text-lg font-semibold text-white">${price.toFixed(2)}</p>
          </div>
          <div className={`text-right ${isPositive ? 'text-green-400' : 'text-red-400'}`}>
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
      <div className="block p-6 border border-gray-700 rounded-lg hover:shadow-lg transition hover:border-blue-500 cursor-pointer h-full bg-gray-900">
        {/* Header */}
        <div className="flex justify-between items-start mb-4">
          <div>
            <h3 className="font-bold text-2xl text-white">{ticker}</h3>
            <div className="flex gap-2 mt-2">
              <span className={`px-3 py-1 rounded-full text-sm font-semibold ${sentimentColors[sentiment]}`}>
                {sentiment.replace('_', ' ')}
              </span>
            </div>
          </div>
          {priceChangePercent !== 0 && (
            <div className={`text-right ${isPositive ? 'text-green-400' : 'text-red-400'}`}>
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
        <div className="bg-gradient-to-r from-blue-900 to-blue-800 rounded-lg p-4 mb-4">
          <p className="text-gray-400 text-sm font-medium mb-1">Current Price</p>
          <p className="text-4xl font-bold text-white">${price.toFixed(2)}</p>
          <p className="text-xs text-gray-500 mt-2">Live market data</p>
        </div>

        {/* Metrics */}
        <div className="grid grid-cols-2 gap-3 mb-4">
          <div className="bg-gray-800 rounded p-3">
            <p className="text-xs text-gray-400 font-medium">Confidence</p>
            <p className="text-lg font-semibold text-white mt-1">
              {(confidence * 100).toFixed(0)}%
            </p>
          </div>
          <div className="bg-gray-800 rounded p-3">
            <p className="text-xs text-gray-400 font-medium">Signal</p>
            <div className="mt-2 w-full bg-gray-700 rounded-full h-2">
              <div
                className={`h-2 rounded-full transition-all ${
                  sentiment === 'BUY' || sentiment === 'STRONG_BUY'
                    ? 'bg-green-500'
                    : sentiment === 'SELL' || sentiment === 'STRONG_SELL'
                    ? 'bg-red-500'
                    : 'bg-blue-500'
                }`}
                style={{ width: `${(confidence * 100).toFixed(0)}%` }}
              />
            </div>
          </div>
        </div>

        {/* Technical Signals */}
        {signalBreakdown && Object.keys(signalBreakdown).length > 0 && (
          <div>
            <p className="text-xs font-semibold text-gray-300 mb-2">Technical Signals</p>
            <div className="flex flex-wrap gap-2">
              {Object.entries(signalBreakdown).map(([key, value]) => (
                <span
                  key={key}
                  className={`text-xs px-2 py-1 rounded font-medium ${
                    value.signal === 'BUY'
                      ? 'bg-green-900 text-green-300'
                      : value.signal === 'SELL'
                      ? 'bg-red-900 text-red-300'
                      : 'bg-gray-800 text-gray-300'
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
