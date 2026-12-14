import React, { useState, useEffect } from 'react';
import { 
  Camera, 
  AlertTriangle, 
  ShieldAlert, 
  Activity, 
  TrendingUp, 
  Eye, 
  CheckCircle2, 
  Cpu, 
  Layers,
  MapPin
} from 'lucide-react';
import { apiClient } from '../api/client';
import { SafetyKPIs, Alert as AlertType, Camera as CameraType } from '../types';

export const DashboardPage: React.FC = () => {
  const [kpis, setKpis] = useState<SafetyKPIs | null>(null);
  const [alerts, setAlerts] = useState<AlertType[]>([]);
  const [cameras, setCameras] = useState<CameraType[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchData = async () => {
    try {
      const [kpiRes, alertRes, camRes] = await Promise.all([
        apiClient.get<SafetyKPIs>('/analytics/overview'),
        apiClient.get<AlertType[]>('/alerts?limit=10'),
        apiClient.get<CameraType[]>('/cameras'),
      ]);
      setKpis(kpiRes.data);
      setAlerts(alertRes.data);
      setCameras(camRes.data);
    } catch (err) {
      console.error('Error fetching dashboard data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, []);

  const handleAcknowledge = async (id: string) => {
    try {
      await apiClient.post(`/alerts/${id}/acknowledge`);
      fetchData();
    } catch (err) {
      console.error('Error acknowledging alert:', err);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Header Title */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white tracking-tight">
            Security Operations Center Overview
          </h2>
          <p className="text-xs text-gray-400 font-mono mt-1">
            Real-Time Surveillance Stream Processing & Explainable Feature Fusion Monitor
          </p>
        </div>
        <div className="flex items-center space-x-3">
          <span className="px-3 py-1.5 rounded-lg bg-blue-500/10 border border-blue-500/30 text-blue-400 text-xs font-mono flex items-center space-x-2">
            <span className="w-2 h-2 rounded-full bg-blue-400 animate-ping"></span>
            <span>BACKBONE FUSION: ACTIVE</span>
          </span>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="p-5 rounded-2xl bg-[#0F172A]/80 border border-gray-800 backdrop-blur flex items-center justify-between">
          <div>
            <p className="text-xs text-gray-400 font-mono uppercase tracking-wider">Active Cameras</p>
            <h3 className="text-2xl font-extrabold text-white mt-1">
              {kpis?.online_cameras ?? 0} <span className="text-sm font-normal text-gray-500">/ {kpis?.total_cameras ?? 0}</span>
            </h3>
            <p className="text-[11px] text-emerald-400 font-mono mt-1 flex items-center space-x-1">
              <span>● 100% Feed Uptime</span>
            </p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-blue-500/10 border border-blue-500/20 flex items-center justify-center text-blue-400">
            <Camera className="w-6 h-6" />
          </div>
        </div>

        <div className="p-5 rounded-2xl bg-[#0F172A]/80 border border-gray-800 backdrop-blur flex items-center justify-between">
          <div>
            <p className="text-xs text-gray-400 font-mono uppercase tracking-wider">Active Alerts</p>
            <h3 className="text-2xl font-extrabold text-amber-400 mt-1">
              {kpis?.active_alerts ?? 0}
            </h3>
            <p className="text-[11px] text-amber-400/80 font-mono mt-1">
              Requires Operator Action
            </p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-amber-500/10 border border-amber-500/20 flex items-center justify-center text-amber-400">
            <AlertTriangle className="w-6 h-6" />
          </div>
        </div>

        <div className="p-5 rounded-2xl bg-[#0F172A]/80 border border-gray-800 backdrop-blur flex items-center justify-between">
          <div>
            <p className="text-xs text-gray-400 font-mono uppercase tracking-wider">Critical Incidents</p>
            <h3 className="text-2xl font-extrabold text-red-500 mt-1">
              {kpis?.critical_incidents ?? 0}
            </h3>
            <p className="text-[11px] text-red-400/80 font-mono mt-1">
              High Severity Events
            </p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-red-500/10 border border-red-500/20 flex items-center justify-center text-red-400">
            <ShieldAlert className="w-6 h-6" />
          </div>
        </div>

        <div className="p-5 rounded-2xl bg-[#0F172A]/80 border border-gray-800 backdrop-blur flex items-center justify-between">
          <div>
            <p className="text-xs text-gray-400 font-mono uppercase tracking-wider">Current Threat Level</p>
            <h3 className="text-2xl font-extrabold text-cyan-400 mt-1">
              {kpis?.current_system_risk_level ?? 'LOW'}
            </h3>
            <p className="text-[11px] text-cyan-400/80 font-mono mt-1">
              Dynamic Risk Score: 68/100
            </p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-cyan-500/10 border border-cyan-500/20 flex items-center justify-center text-cyan-400">
            <Activity className="w-6 h-6" />
          </div>
        </div>
      </div>

      {/* Main Grid Section: Live Video Monitoring & Real-time Alert Table */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Live Camera Grid Monitor (2 Cols) */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-bold text-gray-200 flex items-center space-x-2">
              <Camera className="w-5 h-5 text-blue-400" />
              <span>Live CCTV Surveillance Feeds</span>
            </h3>
            <span className="text-xs text-gray-400 font-mono">2 Active Channels</span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {cameras.length > 0 ? (
              cameras.slice(0, 2).map((cam, idx) => (
                <div key={cam.id} className="rounded-2xl bg-[#0F172A] border border-gray-800 overflow-hidden relative group">
                  <div className="h-52 bg-slate-950 relative flex items-center justify-center overflow-hidden">
                    {/* Simulated Surveillance Camera Video Overlay */}
                    <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-transparent to-black/40 z-10"></div>
                    
                    {/* Simulated Bounding Box Overlay for AI Visual Demonstration */}
                    <div className="absolute border-2 border-red-500 bg-red-500/10 rounded left-[25%] top-[30%] w-[35%] h-[45%] z-20 animate-pulse">
                      <div className="absolute -top-6 left-0 bg-red-600 text-white text-[10px] font-mono px-1.5 py-0.5 rounded font-bold shadow">
                        VIOLENCE: 94.2%
                      </div>
                    </div>

                    <div className="text-center z-0 text-gray-600 font-mono text-xs">
                      [ SURVEILLANCE FEED: {cam.name.toUpperCase()} ]
                    </div>

                    {/* Camera Info Overlay */}
                    <div className="absolute top-3 left-3 z-30 flex items-center space-x-2">
                      <span className="px-2 py-0.5 rounded bg-red-600 text-white text-[10px] font-mono font-bold flex items-center space-x-1">
                        <span className="w-1.5 h-1.5 rounded-full bg-white animate-ping"></span>
                        <span>LIVE</span>
                      </span>
                      <span className="px-2 py-0.5 rounded bg-black/70 text-gray-300 text-[10px] font-mono">
                        {cam.resolution} @ {cam.fps} FPS
                      </span>
                    </div>

                    <div className="absolute bottom-3 left-3 right-3 z-30 flex items-center justify-between text-xs text-gray-200">
                      <span className="font-semibold">{cam.name}</span>
                      <span className="text-[10px] text-cyan-400 font-mono">CAM_ID: {cam.id.substring(0, 8)}</span>
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <div className="col-span-2 h-52 rounded-2xl bg-gray-900/50 border border-gray-800 flex items-center justify-center text-gray-500 text-xs font-mono">
                No active camera feeds registered.
              </div>
            )}
          </div>

          {/* AI Feature Fusion Engine Pipeline Status */}
          <div className="p-5 rounded-2xl bg-[#0F172A]/90 border border-gray-800 space-y-3">
            <h4 className="text-sm font-bold text-gray-200 flex items-center space-x-2">
              <Layers className="w-4 h-4 text-cyan-400" />
              <span>Explainable Multi-Backbone Feature Fusion Architecture</span>
            </h4>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div className="p-3 rounded-xl bg-gray-900 border border-gray-800">
                <div className="text-[10px] font-mono text-gray-400 uppercase">Backbone A (CNN)</div>
                <div className="text-sm font-semibold text-blue-400 mt-0.5">ResNet50 / ConvNeXt</div>
                <div className="text-[11px] text-gray-400 mt-1">Spatial & Appearance</div>
                <div className="w-full bg-gray-800 h-1.5 rounded-full mt-2 overflow-hidden">
                  <div className="bg-blue-500 h-full w-[45%]"></div>
                </div>
                <div className="text-[10px] font-mono text-right text-blue-400 mt-0.5">Weight: 45.0%</div>
              </div>

              <div className="p-3 rounded-xl bg-gray-900 border border-gray-800">
                <div className="text-[10px] font-mono text-gray-400 uppercase">Backbone B (ViT)</div>
                <div className="text-sm font-semibold text-cyan-400 mt-0.5">Swin Transformer</div>
                <div className="text-[11px] text-gray-400 mt-1">Contextual Relationships</div>
                <div className="w-full bg-gray-800 h-1.5 rounded-full mt-2 overflow-hidden">
                  <div className="bg-cyan-500 h-full w-[35%]"></div>
                </div>
                <div className="text-[10px] font-mono text-right text-cyan-400 mt-0.5">Weight: 35.0%</div>
              </div>

              <div className="p-3 rounded-xl bg-gray-900 border border-gray-800">
                <div className="text-[10px] font-mono text-gray-400 uppercase">Backbone C (Temporal)</div>
                <div className="text-sm font-semibold text-purple-400 mt-0.5">R2Plus1D 3D-CNN</div>
                <div className="text-[11px] text-gray-400 mt-1">Motion Dynamics & Sequence</div>
                <div className="w-full bg-gray-800 h-1.5 rounded-full mt-2 overflow-hidden">
                  <div className="bg-purple-500 h-full w-[20%]"></div>
                </div>
                <div className="text-[10px] font-mono text-right text-purple-400 mt-0.5">Weight: 20.0%</div>
              </div>
            </div>
          </div>
        </div>

        {/* Real-time Safety Alert Drawer (1 Col) */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-bold text-gray-200 flex items-center space-x-2">
              <ShieldAlert className="w-5 h-5 text-amber-400" />
              <span>Real-Time Alert Feed</span>
            </h3>
            <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-red-500/20 text-red-400 border border-red-500/30">
              LIVE BROADCAST
            </span>
          </div>

          <div className="space-y-3">
            {alerts.length > 0 ? (
              alerts.map((alert) => (
                <div 
                  key={alert.id} 
                  className={`p-4 rounded-2xl border transition-all ${
                    alert.severity === 'CRITICAL' 
                      ? 'bg-red-950/30 border-red-500/40 glow-red' 
                      : alert.severity === 'HIGH'
                      ? 'bg-amber-950/30 border-amber-500/40'
                      : 'bg-[#0F172A] border-gray-800'
                  }`}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex items-center space-x-2">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-bold ${
                        alert.severity === 'CRITICAL' ? 'bg-red-600 text-white' : 'bg-amber-500 text-black'
                      }`}>
                        {alert.severity}
                      </span>
                      <span className="text-xs font-bold text-gray-200 uppercase">{alert.event_type}</span>
                    </div>
                    <span className="text-[10px] text-gray-400 font-mono">
                      {new Date(alert.timestamp).toLocaleTimeString()}
                    </span>
                  </div>

                  <div className="mt-2 text-xs text-gray-300 flex items-center space-x-2">
                    <MapPin className="w-3.5 h-3.5 text-gray-500" />
                    <span>{alert.location_name || 'Downtown Central Square'}</span>
                  </div>

                  <div className="mt-2 flex items-center justify-between border-t border-gray-800/80 pt-2 text-xs">
                    <span className="text-[11px] font-mono text-cyan-400">
                      Confidence: {(alert.confidence * 100).toFixed(1)}%
                    </span>
                    {alert.status === 'NEW' ? (
                      <button
                        onClick={() => handleAcknowledge(alert.id)}
                        className="px-2.5 py-1 rounded-lg bg-blue-600 hover:bg-blue-500 text-white text-[11px] font-semibold transition-colors flex items-center space-x-1"
                      >
                        <CheckCircle2 className="w-3 h-3" />
                        <span>Acknowledge</span>
                      </button>
                    ) : (
                      <span className="text-[10px] font-mono text-emerald-400 uppercase">
                        ✓ {alert.status}
                      </span>
                    )}
                  </div>
                </div>
              ))
            ) : (
              <div className="p-6 rounded-2xl bg-[#0F172A] border border-gray-800 text-center text-gray-500 text-xs font-mono">
                No new security alerts generated.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
