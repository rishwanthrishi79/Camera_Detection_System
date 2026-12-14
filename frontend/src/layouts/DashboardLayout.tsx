import React from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { 
  ShieldAlert, 
  Tv, 
  Camera, 
  Bell, 
  FileText, 
  BarChart3, 
  FlaskConical, 
  Eye, 
  LogOut, 
  User as UserIcon,
  Activity,
  Cpu,
  ScanFace
} from 'lucide-react';
import { useAuth } from '../hooks/useAuth';

interface DashboardLayoutProps {
  children: React.ReactNode;
}

export const DashboardLayout: React.FC<DashboardLayoutProps> = ({ children }) => {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  const navItems = [
    { label: 'Overview', path: '/dashboard', icon: Activity },
    { label: 'Live Monitoring', path: '/live-monitoring', icon: Tv },
    { label: 'Cameras & Feed', path: '/cameras', icon: Camera },
    { label: 'Alert Center', path: '/alerts', icon: Bell, badge: 'Active' },
    { label: 'Incidents', path: '/incidents', icon: FileText },
    { label: 'Business Analytics', path: '/analytics', icon: BarChart3 },
    { label: 'Research Experiments', path: '/experiments', icon: FlaskConical },
    { label: 'Explainable AI', path: '/explainability', icon: Eye },
    { label: 'Face Match', path: '/face-match', icon: ScanFace },
  ];

  return (
    <div className="min-h-screen bg-[#0B0F19] text-gray-100 flex flex-col font-sans">
      {/* Top Header Command Center Bar */}
      <header className="h-16 border-b border-gray-800 bg-[#0F172A]/90 backdrop-blur sticky top-0 z-50 flex items-center justify-between px-6">
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-3 cursor-pointer" onClick={() => navigate('/dashboard')}>
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-600 to-cyan-500 flex items-center justify-center shadow-lg shadow-blue-500/20">
              <ShieldAlert className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="font-extrabold text-lg tracking-wider text-transparent bg-clip-text bg-gradient-to-r from-white via-gray-200 to-blue-400">
                CITIZEN SAFETY SOC
              </h1>
              <p className="text-xs text-cyan-400 font-mono tracking-widest uppercase">
                Multi-Backbone AI Fusion Architecture
              </p>
            </div>
          </div>
        </div>

        {/* Center Live Status Metrics */}
        <div className="hidden lg:flex items-center space-x-6 px-4 py-1.5 rounded-lg bg-gray-900/80 border border-gray-800">
          <div className="flex items-center space-x-2 text-xs font-mono">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse"></span>
            <span className="text-gray-400">SYSTEM STATUS:</span>
            <span className="text-emerald-400 font-semibold">OPTIMAL (100%)</span>
          </div>
          <div className="h-4 w-px bg-gray-800"></div>
          <div className="flex items-center space-x-2 text-xs font-mono">
            <Cpu className="w-3.5 h-3.5 text-blue-400" />
            <span className="text-gray-400">AI INFERENCE:</span>
            <span className="text-blue-400 font-semibold">32.5 FPS</span>
          </div>
          <div className="h-4 w-px bg-gray-800"></div>
          <div className="flex items-center space-x-2 text-xs font-mono">
            <span className="text-gray-400">RISK LEVEL:</span>
            <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-500/20 text-amber-400 border border-amber-500/30">
              HIGH
            </span>
          </div>
        </div>

        {/* Right User Actions */}
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-3 pl-4 border-l border-gray-800">
            <div className="w-8 h-8 rounded-full bg-gray-800 border border-gray-700 flex items-center justify-center">
              <UserIcon className="w-4 h-4 text-gray-300" />
            </div>
            <div className="text-right text-xs hidden md:block">
              <p className="font-semibold text-gray-200">{user?.full_name || 'Security Operator'}</p>
              <p className="text-[10px] text-cyan-400 font-mono uppercase">{user?.role?.name || 'OPERATOR'}</p>
            </div>
            <button
              onClick={logout}
              title="Sign Out"
              className="p-2 rounded-lg bg-gray-800/80 hover:bg-red-500/20 hover:text-red-400 text-gray-400 transition-colors"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </header>

      {/* Main Command Center Workspace */}
      <div className="flex-1 flex overflow-hidden">
        {/* Left Navigation Sidebar */}
        <aside className="w-64 border-r border-gray-800 bg-[#0F172A]/50 flex flex-col p-4 space-y-2">
          <div className="text-[11px] font-mono font-semibold text-gray-500 uppercase tracking-wider px-3 mb-1">
            Navigation Menu
          </div>
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = location.pathname === item.path;
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`flex items-center justify-between px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all ${
                  isActive
                    ? 'bg-blue-600 text-white shadow-lg shadow-blue-600/30 font-semibold'
                    : 'text-gray-400 hover:text-gray-200 hover:bg-gray-800/60'
                }`}
              >
                <div className="flex items-center space-x-3">
                  <Icon className={`w-4 h-4 ${isActive ? 'text-white' : 'text-gray-400'}`} />
                  <span>{item.label}</span>
                </div>
                {item.badge && (
                  <span className="text-[10px] px-2 py-0.5 rounded-full bg-red-500/20 text-red-400 font-mono border border-red-500/30">
                    {item.badge}
                  </span>
                )}
              </Link>
            );
          })}

          {/* Research Prompt Footprint Box */}
          <div className="mt-auto p-3.5 rounded-xl bg-gradient-to-br from-gray-900 to-slate-900 border border-gray-800 text-xs space-y-1">
            <p className="font-semibold text-gray-300">Research Framework</p>
            <p className="text-[11px] text-gray-400 leading-snug">
              Explainable Multi-Backbone Feature Fusion (CNN + ViT + Temporal)
            </p>
          </div>
        </aside>

        {/* Center Content View Area */}
        <main className="flex-1 overflow-y-auto p-6 bg-[#0B0F19]">
          {children}
        </main>
      </div>
    </div>
  );
};
