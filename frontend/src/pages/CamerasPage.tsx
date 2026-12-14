import React, { useState, useEffect } from 'react';
import { Camera, Plus, CheckCircle, RefreshCw } from 'lucide-react';
import { apiClient } from '../api/client';
import { Camera as CameraType } from '../types';

export const CamerasPage: React.FC = () => {
  const [cameras, setCameras] = useState<CameraType[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchCameras = async () => {
    try {
      const res = await apiClient.get<CameraType[]>('/cameras');
      setCameras(res.data);
    } catch (err) {
      console.error('Error fetching cameras:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCameras();
  }, []);

  const getPlaybackUrl = (source?: string) => {
    if (!source) return null;
    if (source.startsWith('http://') || source.startsWith('https://') || source.startsWith('/storage/')) {
      return source;
    }
    if (source.startsWith('storage/')) {
      return `/${source}`;
    }
    // Browsers cannot natively play RTSP URLs. They require conversion to an
    // HLS/WebRTC stream by the backend before they can be used in a video tag.
    return null;
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-white tracking-tight">Camera & Surveillance Feeds</h2>
          <p className="text-xs text-gray-400 font-mono mt-1">
            Manage RTSP Video Feeds, Resolutions, Sampling Rates, and Polygon Restricted Zones
          </p>
        </div>
        <button 
          onClick={fetchCameras}
          className="px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold flex items-center space-x-2 transition-all"
        >
          <RefreshCw className="w-4 h-4" />
          <span>Refresh Status</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {cameras.map((cam) => (
          <div key={cam.id} className="rounded-2xl bg-[#0F172A] border border-gray-800 p-5 space-y-4">
            {getPlaybackUrl(cam.rtsp_url) ? (
              <video
                className="w-full aspect-video rounded-xl bg-black object-cover border border-gray-800"
                src={getPlaybackUrl(cam.rtsp_url)!}
                controls
                autoPlay
                muted
                loop
                playsInline
              >
                Your browser cannot play this video format.
              </video>
            ) : (
              <div className="w-full aspect-video rounded-xl bg-black border border-gray-800 flex items-center justify-center px-4 text-center text-xs text-gray-500">
                {cam.rtsp_url ? 'RTSP streams require backend conversion to HLS or WebRTC for browser playback.' : 'No video source configured.'}
              </div>
            )}
            <div className="flex items-center justify-between">
              <div className="w-10 h-10 rounded-xl bg-blue-500/10 border border-blue-500/20 flex items-center justify-center text-blue-400">
                <Camera className="w-5 h-5" />
              </div>
              <span className={`px-2.5 py-1 rounded text-xs font-mono font-bold ${
                cam.status === 'ONLINE' ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30' : 'bg-gray-800 text-gray-400'
              }`}>
                ● {cam.status}
              </span>
            </div>

            <div>
              <h3 className="font-bold text-gray-200">{cam.name}</h3>
              <p className="text-xs text-gray-400 font-mono mt-0.5">
                {cam.rtsp_url || 'RTSP Stream URL Not Configured'}
              </p>
            </div>

            <div className="pt-3 border-t border-gray-800 grid grid-cols-2 gap-2 text-xs font-mono text-gray-400">
              <div>
                <span className="block text-[10px] text-gray-500">RESOLUTION</span>
                <span className="text-gray-200">{cam.resolution}</span>
              </div>
              <div>
                <span className="block text-[10px] text-gray-500">TARGET FPS</span>
                <span className="text-gray-200">{cam.fps} FPS</span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
