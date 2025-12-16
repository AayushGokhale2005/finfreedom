'use client';

import { useEffect, useRef } from 'react';

interface StockChartProps {
  ticker: string;
  height?: number;
  compact?: boolean;
}

export default function StockChart({ ticker, height = 300, compact = false }: StockChartProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Generate mock price data
    const generatePriceData = () => {
      const data = [];
      let price = 280 + Math.random() * 50;
      for (let i = 0; i < 30; i++) {
        price += (Math.random() - 0.48) * 5;
        data.push(price);
      }
      return data;
    };

    const priceData = generatePriceData();
    const minPrice = Math.min(...priceData);
    const maxPrice = Math.max(...priceData);
    const priceRange = maxPrice - minPrice || 1;

    // Set canvas size
    canvas.width = canvas.offsetWidth;
    canvas.height = height;

    const width = canvas.width;
    const chartHeight = height - 40;
    const padding = 40;

    // Draw grid
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.05)';
    ctx.lineWidth = 1;
    for (let i = 0; i <= 5; i++) {
      const y = padding + (chartHeight / 5) * i;
      ctx.beginPath();
      ctx.moveTo(padding, y);
      ctx.lineTo(width - 20, y);
      ctx.stroke();
    }

    // Draw price line
    ctx.strokeStyle = 'rgba(59, 130, 246, 0.8)';
    ctx.lineWidth = 2;
    ctx.beginPath();

    priceData.forEach((price, index) => {
      const x = padding + (index / (priceData.length - 1)) * (width - padding - 20);
      const normalizedPrice = (price - minPrice) / priceRange;
      const y = padding + (chartHeight - normalizedPrice * chartHeight);

      if (index === 0) {
        ctx.moveTo(x, y);
      } else {
        ctx.lineTo(x, y);
      }
    });
    ctx.stroke();

    // Draw gradient fill
    const gradient = ctx.createLinearGradient(0, padding, 0, padding + chartHeight);
    gradient.addColorStop(0, 'rgba(59, 130, 246, 0.3)');
    gradient.addColorStop(1, 'rgba(59, 130, 246, 0)');

    ctx.lineTo(width - 20, padding + chartHeight);
    ctx.lineTo(padding, padding + chartHeight);
    ctx.closePath();
    ctx.fillStyle = gradient;
    ctx.fill();

    // Draw min/max labels
    ctx.fillStyle = 'rgba(255, 255, 255, 0.6)';
    ctx.font = '12px Arial';
    ctx.textAlign = 'right';

    ctx.fillText(`$${maxPrice.toFixed(2)}`, width - 25, padding + 12);
    ctx.fillText(`$${minPrice.toFixed(2)}`, width - 25, padding + chartHeight - 5);

    // Draw time labels (days)
    ctx.textAlign = 'center';
    ctx.fillStyle = 'rgba(255, 255, 255, 0.4)';
    ctx.fillText('30d', padding + 10, height - 5);
    ctx.fillText('Today', width - 30, height - 5);
  }, [ticker, height]);

  return (
    <div className="w-full">
      <canvas
        ref={canvasRef}
        className="w-full border border-gray-700 rounded-lg bg-gray-800/50 backdrop-blur"
        style={{ height: `${height}px` }}
      />
    </div>
  );
}
