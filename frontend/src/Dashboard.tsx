import { useState, useEffect } from 'react';
import FilterBar from './components/FilterBar';
import KPI from './components/KPI'
import { Reading} from './types/Reading';
import { TopConsumer } from './types/TopConsumer';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  BarChart,
  Bar,
  Label,
} from 'recharts';

export default function EnergyDashboard() {
  // Global State
  const [theme, setTheme] = useState('default');
  const [filters, setFilters] = useState({
    building: 'all',
    range: 'day',
    meterType: 'Electricity',
    selectedDate: new Date().toISOString().split('T')[0] ,
  });
  //holds the data being queried
  const [readings, setReadings] = useState<Reading[]>([]);
  const [topConsumers, setTopConsumers] = useState<TopConsumer[]>([]);
  //makes it so that when the data hasnt been loaded yet there is a message saying loading
  const [loadingReadings, setLoadingReadings] = useState(false);
  const [loadingTopConsumers, setLoadingTopConsumers] = useState(false);

  //Formats the readings from the database into x,y coordinate pairs of time and value
  const chartData = readings.map((reading) => ({
  time: reading.timestamp, 
  value: reading.value
  }));

  //Formats the readings from the database
  const topConsumersData = topConsumers.map((reading) => ({
  building_name: reading.building_name, 
  heat_consumption: reading.heat_consumption,
  electricity_consumption: reading.electricity_consumption
  }));


  // Triggered every time 'filters' object changes
  useEffect(() => {
    const fetchData = async () => {
      setLoadingReadings(true);
      try {
        // Construct URL with query parameters in correct order for the api in main
        const params = new URLSearchParams({
            selected_date: filters.selectedDate,
            range_type: filters.range,
            building_id: filters.building,
            meter_type: filters.meterType
      });

       // const query = new URLSearchParams(filters).toString();
       //getting data fro readings depending on the filters applied
        const response = await fetch(`http://localhost:8000/api/readings?${params.toString()}`);
        if (!response.ok) throw new Error("Network response was not ok");

        const result = await response.json();
        console.log("API returned", result.length, "readings");

        setReadings(result);
        console.log("Data loaded for:", filters);
        
      } catch (error) {
        console.error("Error fetching energy data:", error);
        
      } finally {
        setLoadingReadings(false);
      }
    };

    fetchData();
  }, [filters]);//this array is the trigger

    //   Another API request, this time to get the top ten consumers
    useEffect(() => {
    const fetchTopConsumers = async () => {
        setLoadingTopConsumers(true);
        try {
        const params = new URLSearchParams({
            selected_date: filters.selectedDate,
            range_type: filters.range,
            building_id: filters.building,
            meter_type: filters.meterType,
            limit: "10",
        });

        const res = await fetch(
            `http://localhost:8000/api/top-consumers?${params.toString()}`
        );
        if (!res.ok) throw new Error("Failed to fetch top consumers");

        const data = await res.json();
        setTopConsumers(data);
        } catch (err) {
        console.error(err);
        } finally {
        setLoadingTopConsumers(false);
        }
    };

    fetchTopConsumers();
    }, [filters]);

    const totalConsumption = readings.reduce((sum, item: any) => sum + item.value, 0).toFixed(2);

    const peakDemand = readings.length > 0 
        ? Math.max(...readings.map((item: any) => item.value)).toFixed(2) 
        : 0;



    // selects correct unit depending on current filter
    const currentUnit = filters.meterType === 'Electric' ? 'kW' : 'MJ/h';
    // selects correct bar data key depending on filter
    const barDataKey =
    filters.meterType === "Electric"
        ? "electricity_consumption"
        : "heat_consumption";

    const barLabel =
    filters.meterType === "Electric"
        ? "Electricity Consumption"
        : "Heat Consumption";


    const formatXAxis = (tickItem: any) => {
        const date = new Date(tickItem);

        switch (filters.range) {
            case 'day':
            return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', hour12: false });
            case 'month':
            return date.toLocaleDateString([], { month: 'short', day: 'numeric' });
            case 'year':
            return date.toLocaleDateString([], { month: 'short' });
            default:
            return date.toLocaleDateString();
        }
    };



    return (
        <div data-theme={theme} className="min-h-screen transition-colors duration-300 bg-[var(--bg-page)] text-[var(--text-main)]">
        <div className="p-4 space-y-0">
            
        {/* Theme Switcher */}
            <div className="flex justify-end gap-2">
            {['default', 'modern', 'dark'].map((t) => (
                <button 
                key={t}
                onClick={() => setTheme(t)}
                className={`px-3 py-1 rounded-full text-xs border ${theme === t ? 'bg-[var(--accent)] text-white' : 'bg-[var(--bg-card)] text-[var(--text-main)]'}`}
                >
                {t.replace('-', ' ')}
                </button>
            ))}
            </div>

            {/* Header & Main Toggles */}
            <header className="space-y-4">
            <div>
                <h1 className="text-4xl font-bold ">Energy Metrics Dashboard</h1>
                <p className="text-m">Real-time campus utility monitoring</p>
            </div>
            
            <FilterBar filters={filters} setFilters={setFilters} />
            </header>

        {/* KPI Row (MetricCards) */}
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 pt-6 gap-6">
        
        {/* Total Consumption Card */}
        <KPI 
            title={`Total ${filters.meterType}`} 
            value={totalConsumption} 
            unit={currentUnit}
            loading={loadingReadings}
        />

        {/* Peak Demand Card */}
        <KPI 
            title="Peak Demand" 
            value={peakDemand} 
            unit={currentUnit}
            loading={loadingReadings}
        />

        {/* Selection Card */}
        <KPI 
            title="Active Building" 
            value={filters.building === 'all' ? 'Campus' : filters.building} 
            unit=""
            loading={loadingReadings}
        />
        
        </div>

        {/* Main Charts Segment none yet*/}
        <section className="grid grid-cols-1 lg:grid-cols-3 py-6 gap-6">
            <div className="lg:col-span-2 bg-[var(--bg-card)] p-6 rounded-2xl shadow-lg border border-[var(--text-main)]/10 h-[450px] relative">
            <div className="flex justify-between items-center mb-4">
                <h3 className="font-bold italic">Consumption Trend ({filters.range})</h3>
                {loadingReadings && <span className="text-xs animate-pulse text-[var(--accent)]">Loading...</span>}
            </div>
            
            {/* Chart display, with await message if data not present */}
            <div className="w-full h-80 rounded-xl flex items-center justify-center">
                {readings.length > 0 ? (
                    <ResponsiveContainer width="100%" height="100%">
                        <LineChart data={chartData} margin={{ top: 20, right: 30, left: 5, bottom: 5 }}>
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis 
                                dataKey="time" 
                                tickFormatter={formatXAxis}
                                type="category" 
                                interval="preserveStartEnd"
                                minTickGap={30} 
                                tick={{ fill: 'var(--text-main)', opacity: 0.6, fontSize: 11 }}
                                />
                            
                            <YAxis 
                                stroke="var(--text-main)" 
                                tick={{ fontSize: 12, fill: 'var(--text-main)' }}
                            >
                                <Label 
                                value={currentUnit} 
                                angle={-90} 
                                position="insideLeft" 
                                offset={20}
                                style={{ textAnchor: 'middle', fill: 'var(--text-main)', fontWeight: 'bold' }} 
                                />
                            </YAxis>
                            <Tooltip contentStyle={{
                                backgroundColor:'var(--bg-card)',
                                border:'1px solid var(--accent)',
                                borderRadius:'8px',
                                padding:'10px',
                            }}
                            itemStyle={{ 
                                color: 'var(--text-main)',
                                fontSize: '12px' 
                            }}
                            labelStyle={{
                                color: 'var(--text-main)',
                                fontWeight: 'bold',
                                marginBottom: '4px'
                            }}
                            labelFormatter={(ts) => new Date(ts).toLocaleString()} 
                            formatter={(value) => [`${value} ${currentUnit}`, filters.meterType]}
                            />
                            
                            <Legend />
                
                            <Line type="monotone" dataKey="value" name={filters.meterType} stroke="var(--accent)" dot={false} />
                        </LineChart>
                    </ResponsiveContainer>
                ) : (
                    <p className="opacity-50">
                    Awaiting database connection or no data to display
                    </p>
                )}
                </div>
            </div>

        {/* Top 10 Leaders none yet*/}
        <div className="bg-[var(--bg-card)] p-6 rounded-2xl shadow-lg border border-[var(--text-main)]/10 h-[450px]">
            <h3 className="font-bold mb-2 text-[var(--accent)]">Top 10 consumers</h3>
            <div className="space-y-4">
                <p className="text-sm opacity-70 italic">Data segmented by: {filters.meterType}</p>
            </div>
            <div className="w-full h-85 flex items-center justify-center">
            {readings.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%" >
                    <BarChart
                        data={topConsumersData}
                        layout="vertical" 
                        
                        >
                        <XAxis type="number"/>
                        <YAxis
                            type="category"
                            dataKey="building_name"
                            interval={0}
                            tick={{ fontSize: 11}}
                        />
                        <Tooltip contentStyle={{
                                backgroundColor:'var(--bg-card)',
                                border:'1px solid var(--accent)',
                                borderRadius:'8px',
                                padding:'10px',
                            }}
                            itemStyle={{ 
                                color: 'var(--text-main)',
                                fontSize: '12px' 
                            }}
                            labelStyle={{
                                color: 'var(--text-main)',
                                fontWeight: 'bold',
                                marginBottom: '4px'
                            }}
                            formatter={(value) => [`${value} ${currentUnit}`, barLabel]} 
                        />
                        
                        <Bar dataKey={barDataKey} fill="var(--accent)" activeBar={{ 
                                    fill:'var(--accent)', 
                                    fillOpacity: 0.8, 
                                    stroke:'var(--text-main)', 
                                    strokeWidth: 1 
                                }} radius={[0, 5, 5, 0]}>
                            
                        </Bar>
                    </BarChart>
                </ResponsiveContainer>
            ): (
                <p className="text-slate-400 text-sm text-center">
                Awaiting database connection or no data to display
                </p>            
            )}

            </div>
        </div>
        </section>

        {/* logs of data over range chosen none yet */}
        <footer className="bg-[var(--bg-card)] rounded-2xl shadow-lg border border-[var(--text-main)]/10 overflow-hidden">
            <div className="p-6 border-b border-[var(--text-main)]/10">
                <h3 className="font-bold text-sm">Raw Meter Logs</h3>
            </div>
            <div className="max-h-[400px] overflow-y-auto scrollbar-thin scrollbar-thumb-[var(--accent)]">
                <table className="w-full text-left">
                    <thead className="sticky top-0 bg-[var(--bg-card)] z-10 shadow-sm">
                        <tr className="border-b border-[var(--text-main)]/10">
                        <th className="p-2">Timestamp</th>
                        <th className="p-2">Value</th>
                        </tr>
                    </thead>
                    <tbody>
                        {readings.map((d) => (
                        <tr key={d.id} className="odd:bg-[var(--text-main)]/[0.02] hover:bg-[var(--accent)]/10">
                            <td className="p-2">
                            {new Date(d.timestamp).toLocaleString()}
                            </td>
                            <td className="p-2 font-mono">{d.value}</td>
                        </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </footer>
    </div>
    </div>
    )
}