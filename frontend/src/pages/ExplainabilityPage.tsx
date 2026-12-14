import React, { useState } from 'react';
import { Eye, Layers, HelpCircle, CheckCircle } from 'lucide-react';

export const ExplainabilityPage: React.FC = () => {
  const [selectedEvent, setSelectedEvent] = useState('VIOLENCE_01');

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white tracking-tight">Explainable AI (XAI) Inspector</h2>
        <p className="text-xs text-gray-400 font-mono mt-1">
          Grad-CAM++ Visual Saliency Maps, Bounding Box Overlays & Backbone Attention Distribution
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Original Frame vs Saliency Heatmap */}
        <div className="lg:col-span-2 space-y-4">
          <div className="p-6 rounded-2xl bg-[#0F172A] border border-gray-800 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-gray-200">Grad-CAM++ Heatmap Overlay</h3>
              <span className="text-xs text-cyan-400 font-mono">Prediction ID: #PRED-8829-XAI</span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-2">
                <p className="text-xs font-mono text-gray-400">1. Original Frame & Bounding Boxes</p>
                <div className="h-56 bg-slate-950 rounded-xl border border-gray-800 relative overflow-hidden flex items-center justify-center">
                  <div className="absolute border-2 border-red-500 bg-red-500/20 rounded left-[20%] top-[25%] w-[40%] h-[50%] flex items-center justify-center">
                    <span className="text-[10px] font-mono text-red-400 font-bold bg-black/80 px-1 rounded">RoI Person Interaction</span>
                  </div>
                  <span className="text-xs text-gray-600 font-mono">[ Surveillance Raw Frame ]</span>
                </div>
              </div>

              <div className="space-y-2">
                <p className="text-xs font-mono text-gray-400">2. Grad-CAM Activation Heatmap</p>
                <div className="h-56 bg-slate-950 rounded-xl border border-cyan-500/30 relative overflow-hidden flex items-center justify-center glow-blue">
                  <div className="absolute rounded-full bg-gradient-to-r from-red-600/60 via-amber-500/40 to-blue-500/10 blur-xl left-[25%] top-[30%] w-[35%] h-[40%]"></div>
                  <span className="text-xs text-cyan-300 font-mono relative z-10">[ High Activation Heatmap Region ]</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Learned Backbone Weight Explanation */}
        <div className="space-y-4">
          <div className="p-6 rounded-2xl bg-[#0F172A] border border-gray-800 space-y-4">
            <h3 className="font-bold text-gray-200 flex items-center space-x-2">
              <Layers className="w-4 h-4 text-cyan-400" />
              <span>Backbone Contribution Breakdown</span>
            </h3>

            <div className="space-y-3 font-mono text-xs">
              <div>
                <div className="flex justify-between text-gray-300 mb-1">
                  <span>Backbone A (CNN - Spatial)</span>
                  <span className="text-blue-400 font-bold">45.0%</span>
                </div>
                <div className="w-full bg-gray-800 h-2 rounded-full overflow-hidden">
                  <div className="bg-blue-500 h-full w-[45%]"></div>
                </div>
              </div>

              <div>
                <div className="flex justify-between text-gray-300 mb-1">
                  <span>Backbone B (ViT - Contextual)</span>
                  <span className="text-cyan-400 font-bold">35.0%</span>
                </div>
                <div className="w-full bg-gray-800 h-2 rounded-full overflow-hidden">
                  <div className="bg-cyan-500 h-full w-[35%]"></div>
                </div>
              </div>

              <div>
                <div className="flex justify-between text-gray-300 mb-1">
                  <span>Backbone C (Temporal Model)</span>
                  <span className="text-purple-400 font-bold">20.0%</span>
                </div>
                <div className="w-full bg-gray-800 h-2 rounded-full overflow-hidden">
                  <div className="bg-purple-500 h-full w-[20%]"></div>
                </div>
              </div>
            </div>

            <div className="p-3 rounded-xl bg-gray-900 border border-gray-800 text-xs text-gray-300 space-y-2">
              <p className="font-semibold text-cyan-400">Explanation Summary:</p>
              <p className="text-[11px] leading-relaxed text-gray-400">
                High activation was observed around the relevant human interaction regions and motion-related features. Spatial appearance features from ConvNeXt contributed 45% of total predictive confidence.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
