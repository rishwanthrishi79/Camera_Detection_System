import React, { useState, useEffect } from 'react';
import { FileText, Plus, UserCheck } from 'lucide-react';
import { apiClient } from '../api/client';
import { Incident as IncidentType } from '../types';

export const IncidentsPage: React.FC = () => {
  const [incidents, setIncidents] = useState<IncidentType[]>([]);

  useEffect(() => {
    apiClient.get<IncidentType[]>('/incidents')
      .then(res => setIncidents(res.data))
      .catch(console.error);
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white tracking-tight">Incident Management Workflow</h2>
        <p className="text-xs text-gray-400 font-mono mt-1">
          Track Assigned Incidents, Operator Notes, Escalations, and Audit Logs
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {incidents.map((inc) => (
          <div key={inc.id} className="p-5 rounded-2xl bg-[#0F172A] border border-gray-800 space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-mono text-cyan-400">INCIDENT ID: #{inc.id.substring(0, 8)}</span>
              <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-red-500/20 text-red-400 border border-red-500/30 font-bold">
                {inc.severity}
              </span>
            </div>
            <h3 className="font-bold text-gray-200">Safety Incident #{inc.id.substring(0, 5)}</h3>
            <p className="text-xs text-gray-400">{inc.notes || 'No detailed operator notes attached yet.'}</p>
            <div className="pt-3 border-t border-gray-800 flex items-center justify-between text-xs text-gray-500 font-mono">
              <span>Status: {inc.status}</span>
              <span>Updated: {new Date(inc.updated_at).toLocaleTimeString()}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
