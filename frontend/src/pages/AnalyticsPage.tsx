import React, { useState, useEffect } from 'react';
import { BarChart3, TrendingUp, Clock, CheckCircle } from 'lucide-react';
import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid, BarChart, Bar } from 'recharts';
import { apiClient } from '../api/client';
import { ModelPerformanceKPIs } from '../types';

const timeSeriesData = [
  { time: '00:00', violence: 1, crowd: 2, loitering: 4 },
  { time: '04:00', violence: 0, crowd: 1, loitering: 2 },
  { time: '08:00', violence: 2, crowd: 8, loitering: 5 },
  { time: '12:00', violence: 5, crowd: 14, loitering: 9 },
  { time: '16:00', violence: 8, crowd: 18, loitering: 12 },
  { time: '20:00', violence: 4, crowd: 10, loitering: 7 },
];

export const AnalyticsPage: React.FC = () => {
  const [perf, setPerf] = useState<ModelPerformanceKPIs | null>(null);

  useEffect(() => {
    apiClient.get<ModelPerformanceKPIs>('/analytics/model-performance')
      .then(res => setPerf(res.data))
      .catch(console.error);
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white tracking-tight">Business Safety & AI Analytics</h2>
        <p className="text-xs text-gray-400 font-mono mt-1">
          Historical Incident Trends, Model Precision Metrics, Response Latencies, and Operational KPIs
        </p>
      </div>

      {/* Model Performance Top Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-3 lg:grid-cols-6 gap-4">
        <div className="p-4 rounded-xl bg-[#0F172A] border border-gray-800 text-center">
          <p className="text-[10px] text-gray-400 font-mono">MODEL ACCURACY</p>
          <p className="text-xl font-bold text-emerald-400 mt-1">{((perf?.accuracy ?? 0.942) * 100).toFixed(1)}%</p>
        </div>
        <div className="p-4 rounded-xl bg-[#0F172A] border border-gray-800 text-center">
          <p className="text-[10px] text-gray-400 font-mono">PRECISION</p>
          <p className="text-xl font-bold text-blue-400 mt-1">{((perf?.precision ?? 0.935) * 100).toFixed(1)}%</p>
        </div>
        <div className="p-4 rounded-xl bg-[#0F172A] border border-gray-800 text-center">
          <p className="text-[10px] text-gray-400 font-mono">RECALL</p>
          <p className="text-xl font-bold text-cyan-400 mt-1">{((perf?.recall ?? 0.928) * 100).toFixed(1)}%</p>
        </div>
        <div className="p-4 rounded-xl bg-[#0F172A] border border-gray-800 text-center">
          <p className="text-[10px] text-gray-400 font-mono">F1-SCORE</p>
          <p className="text-xl font-bold text-purple-400 mt-1">{((perf?.f1_score ?? 0.931) * 100).toFixed(1)}%</p>
        </div>
        <div className="p-4 rounded-xl bg-[#0F172A] border border-gray-800 text-center">
          <p className="text-[10px] text-gray-400 font-mono">INFERENCE FPS</p>
          <p className="text-xl font-bold text-amber-400 mt-1">{perf?.fps ?? 32.5}</p>
        </div>
        <div className="p-4 rounded-xl bg-[#0F172A] border border-gray-800 text-center">
          <p className="text-[10px] text-gray-400 font-mono">AVG LATENCY</p>
          <p className="text-xl font-bold text-red-400 mt-1">{perf?.avg_latency_ms ?? 30.7} ms</p>
        </div>
      </div>

      {/* Chart Visualization Area */}
      <div className="p-6 rounded-2xl bg-[#0F172A] border border-gray-800 space-y-4">
        <h3 className="text-sm font-bold text-gray-200 flex items-center space-x-2">
          <TrendingUp className="w-4 h-4 text-blue-400" />
          <span>Incident Distribution Over Time (24h Window)</span>
        </h3>
        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={timeSeriesData}>
              <defs>
                <linearGradient id="colorViolence" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#EF4444" stopOpacity={0.4}/>
                  <stop offset="95%" stopColor="#EF4444" stopOpacity={0}/>
                </linearGradient>
                <linearGradient id="colorCrowd" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.4}/>
                  <stop offset="95%" stopColor="#3B82F6" stopOpacity={0}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#1F2937" />
              <XAxis dataKey="time" stroke="#6B7280" />
              <YAxis stroke="#6B7280" />
              <Tooltip contentStyle={{ backgroundColor: '#111827', borderColor: '#374151' }} />
              <Area type="monotone" dataKey="violence" stroke="#EF4444" fillOpacity={1} fill="url(#colorViolence)" name="Violence" />
              <Area type="monotone" dataKey="crowd" stroke="#3B82F6" fillOpacity={1} fill="url(#colorCrowd)" name="Crowd Formation" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};
