import React from 'react';

interface MetricCardProps {
  title: string;
  value: string | number;
  unit: string;
  loading: boolean;
}

export default function MetricCard({ title, value, unit, loading }: MetricCardProps) {
  return (
    <div className="p-6 rounded-2xl shadow-sm border transition-all duration-300
      /* Using Variables */
      bg-[var(--bg-card)] 
      border-[var(--text-main)]/10 
      text-[var(--text-main)]">
      <p className="text-sm font-medium opacity-70">{title}</p>
      <div className="mt-2 flex items-baseline gap-1">
        {loading ? (
          <div className="h-8 w-24 animate-pulse rounded bg-[var(--text-main)]/10"></div>
        ) : (
          <>
            <span className="text-3xl font-bold tracking-tight">{value}</span>
            <span className="text-sm font-semibold text-[var(--accent)]">{unit}</span>
          </>
        )}
      </div>
    </div>
  );
}