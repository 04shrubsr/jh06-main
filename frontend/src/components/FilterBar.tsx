import React, { useState, useEffect } from 'react';

// Define what a Building looks like from API
interface BuildingOption {
  id: string;
  name: string;
}

interface FilterProps {
  filters: {
    building: string;
    range: string;
    meterType: string;
    selectedDate: string;
  };
  setFilters: React.Dispatch<React.SetStateAction<any>>;
}

export default function FilterBar({ filters, setFilters }: FilterProps) {
  const [dbBuildings, setDbBuildings] = useState<BuildingOption[]>([]);

  // Fetch the real building list from database
  useEffect(() => {
    const fetchBuildings = async () => {
      try {
        const response = await fetch("http://localhost:8000/api/buildings");
        if (!response.ok) throw new Error("Failed to fetch buildings");
        const data = await response.json();
        // Sort alphabetically by name
        const sortedBuildings = data.sort((a:any, b:any) => 
          a.name.localeCompare(b.name)
        );
        setDbBuildings(data);
      } catch (error) {
        console.error("Error loading buildings into filter:", error);
      }
    };

    fetchBuildings();
  }, []);

  // Handles dropdown changes (Building and Timeframe)
  const handleChange = (e: React.ChangeEvent<HTMLSelectElement | HTMLInputElement>) => {
    setFilters({ 
      ...filters, 
      [e.target.name]: e.target.value 
    });
  };

  const selectStyle = `
    bg-[var(--bg-card)] 
    text-[var(--text-main)] 
    border-[var(--text-main)]/20 
    rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-[var(--accent)] outline-none
  `;

  return (
    <div className="flex flex-wrap gap-4 p-4 rounded-xl bg-[var(--text-main)]/5 border border-[var(--text-main)]/10">
      
      {/* Dynamic Building Selector */}
      <div className="flex flex-col gap-1">
        <label className="text-xs font-bold uppercase opacity-60">Campus / Building</label>
        <select 
          name="building" 
          value={filters.building}
          onChange={handleChange}
          className={selectStyle}
        >
          <option value="all">All Buildings</option>
          {/* Map through the dynamic list from your Database */}
          {dbBuildings.map((b) => (
            <option key={b.id} value={b.id}>
              {b.name} ({b.id})
            </option>
          ))}
        </select>
      </div>

        {/* The Anchor Date (Calendar) */}
      <div className="flex flex-col gap-1">
        <label className="text-xs font-bold text-slate-500 uppercase">Target Date</label>
        <input 
        type="date"
        name="selectedDate"
        value={filters.selectedDate}
        onChange={handleChange}
        className={selectStyle}
        />
      </div>
      {/*  Date Range Selector */}
      <div className="flex flex-col gap-1">
        <label className="text-xs font-bold text-slate-500 uppercase tracking-wider">Time Profile</label>
        <select 
          name="range" 
          value={filters.range}
          onChange={handleChange}
          className={selectStyle}
        >
          <option value="day">Daily (24h)</option>
          <option value="month">Monthly Trend</option>
          <option value="year">Annual Profile</option>
        </select>
      </div>

      {/* Meter Type(Buttons) */}
      <div className="flex flex-col gap-1">
        <label className="text-xs font-bold text-slate-500 uppercase tracking-wider">Meter Type</label>
        <div className="flex gap-2">
          {['Electric', 'Heat'].map((type) => (
            <button
              key={type}
              type="button"
              onClick={() => setFilters({ ...filters, meterType: type })}
              className={`px-4 py-2 rounded-lg text-sm font-semibold transition-all ${
                filters.meterType === type 
                ? ' bg-[var(--accent)] shadow-md' 
                : 'bg-[var(--bg-card)] text-slate-600 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-[var(--accent)] outline-none/20'
              }`}
            >
              {type}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}