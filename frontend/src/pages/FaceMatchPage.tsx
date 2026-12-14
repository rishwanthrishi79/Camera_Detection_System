import React, { useState } from 'react';
import { Upload, Video, UserCheck, AlertTriangle, CheckCircle2, ScanFace, Loader2 } from 'lucide-react';
import { apiClient } from '../api/client';

interface FaceMatchResult {
  photo_face_detected: boolean;
  match_found: boolean;
  match_percentage: number;
  best_timestamp_sec: number;
  frames_analyzed: number;
  faces_detected_in_video: number;
  message: string;
}

export const FaceMatchPage: React.FC = () => {
  const [photoFile, setPhotoFile] = useState<File | null>(null);
  const [photoPreview, setPhotoPreview] = useState<string | null>(null);
  const [videoFile, setVideoFile] = useState<File | null>(null);
  const [videoPreview, setVideoPreview] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<FaceMatchResult | null>(null);

  const handlePhotoChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0] ?? null;
    setPhotoFile(file);
    setResult(null);
    setError(null);
    if (file) {
      setPhotoPreview(URL.createObjectURL(file));
    } else {
      setPhotoPreview(null);
    }
  };

  const handleVideoChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0] ?? null;
    setVideoFile(file);
    setResult(null);
    setError(null);
    if (file) {
      setVideoPreview(URL.createObjectURL(file));
    } else {
      setVideoPreview(null);
    }
  };

  const handleAnalyze = async () => {
    if (!photoFile || !videoFile) {
      setError('Please upload both a person photo and a video.');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const formData = new FormData();
      formData.append('photo', photoFile);
      formData.append('video', videoFile);

      const response = await apiClient.post<FaceMatchResult>('/face-match/analyze', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 60000,
      });
      setResult(response.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to analyze face match. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white flex items-center gap-2">
            <ScanFace className="w-6 h-6 text-cyan-400" />
            Face Detection &amp; Video Matching
          </h2>
          <p className="text-sm text-gray-400 mt-1">
            Upload a person&apos;s photo and a surveillance video to detect and verify face matches.
          </p>
        </div>

        <button
          onClick={handleAnalyze}
          disabled={loading || !photoFile || !videoFile}
          className="inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-lg bg-gradient-to-r from-blue-600 to-cyan-500 text-white font-semibold text-sm shadow-lg shadow-blue-500/20 hover:from-blue-500 hover:to-cyan-400 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
        >
          {loading ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              Analyzing Video...
            </>
          ) : (
            <>
              <UserCheck className="w-4 h-4" />
              Detect &amp; Match Face
            </>
          )}
        </button>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300 text-sm flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Upload Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Person Photo Upload */}
        <div className="bg-[#0F172A] border border-gray-800 rounded-xl p-5 flex flex-col">
          <h3 className="text-sm font-semibold text-gray-200 mb-3 flex items-center gap-2">
            <Upload className="w-4 h-4 text-cyan-400" />
            1. Upload Person Photo
          </h3>
          <label className="flex-1 min-h-[220px] border-2 border-dashed border-gray-700 hover:border-cyan-500/60 rounded-xl flex flex-col items-center justify-center p-4 cursor-pointer transition-colors bg-gray-900/40 overflow-hidden">
            {photoPreview ? (
              <img
                src={photoPreview}
                alt="Uploaded person"
                className="max-h-56 w-auto rounded-lg object-contain"
              />
            ) : (
              <div className="text-center space-y-2">
                <Upload className="w-8 h-8 text-gray-500 mx-auto" />
                <p className="text-sm text-gray-300 font-medium">Click to upload photo</p>
                <p className="text-xs text-gray-500">JPG, PNG (clear front-facing face)</p>
              </div>
            )}
            <input
              type="file"
              accept="image/*"
              onChange={handlePhotoChange}
              className="hidden"
            />
          </label>
          {photoFile && (
            <p className="text-xs text-gray-400 mt-2 truncate">Selected: {photoFile.name}</p>
          )}
        </div>

        {/* Video Upload & Player */}
        <div className="lg:col-span-2 bg-[#0F172A] border border-gray-800 rounded-xl p-5 flex flex-col">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-gray-200 flex items-center gap-2">
              <Video className="w-4 h-4 text-blue-400" />
              2. Upload Video
            </h3>
            <label className="text-xs text-cyan-400 hover:text-cyan-300 cursor-pointer font-medium">
              {videoFile ? 'Change Video' : 'Select Video'}
              <input
                type="file"
                accept="video/*"
                onChange={handleVideoChange}
                className="hidden"
              />
            </label>
          </div>

          {videoPreview ? (
            <video
              src={videoPreview}
              controls
              className="w-full max-h-[360px] rounded-xl bg-black border border-gray-800"
            />
          ) : (
            <label className="flex-1 min-h-[220px] border-2 border-dashed border-gray-700 hover:border-blue-500/60 rounded-xl flex flex-col items-center justify-center p-6 cursor-pointer transition-colors bg-gray-900/40">
              <Video className="w-10 h-10 text-gray-500 mb-2" />
              <p className="text-sm text-gray-300 font-medium">Click to upload video</p>
              <p className="text-xs text-gray-500 mt-1">MP4, AVI, MOV, WebM</p>
              <input
                type="file"
                accept="video/*"
                onChange={handleVideoChange}
                className="hidden"
              />
            </label>
          )}

          {/* Face Matching Percentage & Indicator Below Video */}
          {result && (
            <div className="mt-5 space-y-4 border-t border-gray-800 pt-5">
              {/* Match Indicator */}
              {result.match_found ? (
                <div className="p-4 rounded-xl bg-emerald-500/15 border border-emerald-500/40 flex items-center justify-between gap-4">
                  <div className="flex items-center gap-3">
                    <CheckCircle2 className="w-6 h-6 text-emerald-400 shrink-0" />
                    <div>
                      <p className="text-base font-bold text-emerald-300">
                        Matching Photo Found!
                      </p>
                      <p className="text-xs text-emerald-200/80 mt-0.5">
                        {result.message}
                      </p>
                    </div>
                  </div>
                  <span className="px-3 py-1 rounded-full text-xs font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 shrink-0">
                    MATCH DETECTED
                  </span>
                </div>
              ) : (
                <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/30 flex items-center justify-between gap-4">
                  <div className="flex items-center gap-3">
                    <AlertTriangle className="w-6 h-6 text-amber-400 shrink-0" />
                    <div>
                      <p className="text-base font-bold text-amber-300">
                        No Matching Photo Found
                      </p>
                      <p className="text-xs text-amber-200/80 mt-0.5">
                        {result.message}
                      </p>
                    </div>
                  </div>
                  <span className="px-3 py-1 rounded-full text-xs font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30 shrink-0">
                    NO MATCH
                  </span>
                </div>
              )}

              {/* Face Matching Percentage Bar */}
              <div className="bg-gray-900/70 border border-gray-800 rounded-xl p-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium text-gray-300">
                    Face Matching Percentage
                  </span>
                  <span
                    className={`text-2xl font-bold font-mono ${
                      result.match_found ? 'text-emerald-400' : 'text-amber-400'
                    }`}
                  >
                    {result.match_percentage.toFixed(1)}%
                  </span>
                </div>
                <div className="w-full h-3 bg-gray-800 rounded-full overflow-hidden">
                  <div
                    className={`h-full transition-all duration-500 ${
                      result.match_found
                        ? 'bg-gradient-to-r from-emerald-500 to-cyan-400'
                        : 'bg-gradient-to-r from-amber-500 to-orange-400'
                    }`}
                    style={{ width: `${Math.min(100, Math.max(0, result.match_percentage))}%` }}
                  />
                </div>
                <div className="flex flex-wrap items-center justify-between text-xs text-gray-400 mt-3 gap-2">
                  <span>Frames Analyzed: {result.frames_analyzed}</span>
                  <span>Faces Detected in Video: {result.faces_detected_in_video}</span>
                  <span>Best Match Timestamp: {result.best_timestamp_sec}s</span>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
