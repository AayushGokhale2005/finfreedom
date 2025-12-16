import React from 'react';

interface GlassCardProps {
  children: React.ReactNode;
  className?: string;
  hover?: boolean;
}

export default function GlassCard({ 
  children, 
  className = '', 
  hover = true 
}: GlassCardProps) {
  return (
    <div
      className={`
        relative backdrop-blur-3xl bg-black/40 border border-white/10 rounded-2xl
        shadow-2xl overflow-hidden transition-all duration-300
        before:absolute before:inset-0 before:bg-gradient-to-br before:from-black/20 
        before:to-black/10 before:pointer-events-none
        ${hover ? 'hover:bg-black/50 hover:border-white/20 hover:shadow-3xl' : ''}
        ${className}
      `}
    >
      <div className="relative z-10">{children}</div>
    </div>
  );
}
