import React, { useState, useEffect } from 'react';
import { Bell, CheckCircle2, ShieldAlert, Filter } from 'lucide-react';
import { apiClient } from '../api/client';
import { Alert as AlertType } from '../types';

export const AlertsPage: React.FC = () => {
  const [alerts, setAlerts] = useState<AlertType[]>([]);
  const [filter, setFilter] = useState<string>('ALL');

  const fetchAlerts = async () => {
    try {
      const url = filter === 'ALL' ? '/alerts?limit=50' : `/alerts?status=${filter}&limit=50`;
      const res = await apiClient.get<AlertType[]>(url);
      setAlerts(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchAlerts();
  }, [filter]);

  const handleAcknowledge = async (id: string) => {
    try {
      await apiClient.post(`/alerts/${id}/acknowledge`);
      fetchAlerts();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white tracking-tight">System Safety Alert Center</h2>
          <p className="text-xs text-gray-400 font-mono mt-1">
            Real-Time Alert Stream & Operator Lifecycle Verification
          </p>
        </div>
        <div className="flex items-center space-x-2">
          {['ALL', 'NEW', 'ACKNOWLEDGED', 'INVESTIGATING', 'RESOLVED'].map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`px-3 py-1.5 rounded-lg text-xs font-mono transition-all ${
                filter === f ? 'bg-blue-600 text-white font-bold' : 'bg-gray-800 text-gray-400 hover:text-white'
              }`}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      <div className="rounded-2xl bg-[#0F172A] border border-gray-800 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-sans">
            <thead className="bg-gray-900/80 text-gray-400 uppercase font-mono border-b border-gray-800">
              <tr>
                <th className="p-4">Timestamp</th>
                <th className="p-4">Event Type</th>
                <th className="p-4">Severity</th>
                <th className="p-4">Confidence</th>
                <th className="p-4">Location</th>
                <th className="p-4">Status</th>
                <th className="p-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-800/60 text-gray-300">
              {alerts.map((a) => (
                <tr key={a.id} className="hover:bg-gray-800/40">
                  <td className="p-4 font-mono text-gray-400">
                    {new Date(a.timestamp).toLocaleString()}
                  </td>
                  <td className="p-4 font-bold text-white">{a.event_type}</td>
                  <td className="p-4">
                    <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-bold ${
                      a.severity === 'CRITICAL' ? 'bg-red-600 text-white' : 'bg-amber-500 text-black'
                    }`}>
                      {a.severity}
                    </span>
                  </td>
                  <td className="p-4 font-mono text-cyan-400">{(a.confidence * 100).toFixed(1)}%</td>
                  <td className="p-4 text-gray-400">{a.location_name || 'Downtown Central Square'}</td>
                  <td className="p-4 font-mono text-xs">{a.status}</td>
                  <td className="p-4 text-right">
                    {a.status === 'NEW' && (
                      <button
                        onClick={() => handleAcknowledge(a.id)}
                        className="px-3 py-1 rounded bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold"
                      >
                        Acknowledge
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
