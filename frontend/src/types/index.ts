export interface Role {
  id: string;
  name: string;
  description?: string;
  permissions: string[];
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: Role;
  is_active: boolean;
  created_at: string;
}

export interface Location {
  id: string;
  name: string;
  address?: string;
  latitude?: number;
  longitude?: number;
  risk_level: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  created_at: string;
}

export interface Camera {
  id: string;
  name: string;
  location_id?: string;
  rtsp_url?: string;
  resolution: string;
  fps: number;
  status: 'ONLINE' | 'OFFLINE' | 'ERROR';
  is_active: boolean;
  latitude?: number;
  longitude?: number;
  created_at: string;
  updated_at: string;
  location?: Location;
}

export interface Event {
  id: string;
  camera_id: string;
  zone_id?: string;
  event_type: string;
  confidence: number;
  risk_score: number;
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  start_time: string;
  end_time?: string;
  evidence_frame_path?: string;
  details?: Record<string, any>;
  prediction?: Prediction;
}

export interface Alert {
  id: string;
  event_id: string;
  camera_id: string;
  location_name?: string;
  event_type: string;
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  confidence: number;
  status: 'NEW' | 'ACKNOWLEDGED' | 'INVESTIGATING' | 'RESOLVED' | 'FALSE_POSITIVE';
  evidence_image?: string;
  timestamp: string;
}

export interface Incident {
  id: string;
  event_id: string;
  assigned_user_id?: string;
  status: 'OPEN' | 'IN_PROGRESS' | 'ESCALATED' | 'RESOLVED' | 'CLOSED';
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  notes?: string;
  resolution_summary?: string;
  created_at: string;
  updated_at: string;
  event?: Event;
}

export interface Prediction {
  id: string;
  event_id: string;
  model_id: string;
  predicted_class: string;
  confidence: number;
  class_probabilities: Record<string, number>;
  inference_time_ms?: number;
  explanation?: Explanation;
}

export interface Explanation {
  id: string;
  prediction_id: string;
  method: string;
  backbone_weights: {
    cnn_weight: number;
    vit_weight: number;
    temporal_weight: number;
  };
  heatmap_file_path: string;
  important_regions?: any[];
  textual_explanation?: string;
  created_at: string;
}

export interface SafetyKPIs {
  total_cameras: number;
  online_cameras: number;
  active_alerts: number;
  critical_incidents: number;
  events_today: number;
  events_this_week: number;
  avg_response_time_minutes: number;
  false_positive_rate_percent: number;
  current_system_risk_level: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
}

export interface ModelPerformanceKPIs {
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  fps: number;
  avg_latency_ms: number;
}

export interface Experiment {
  id: string;
  name: string;
  description?: string;
  dataset_name: string;
  dataset_split: string;
  backbones_configured: string[];
  fusion_strategy: string;
  created_at: string;
  results: ExperimentResult[];
}

export interface ExperimentResult {
  id: string;
  experiment_id: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  roc_auc?: number;
  fps: number;
  inference_latency_ms: number;
  model_size_mb: number;
  param_count_millions: number;
  confusion_matrix?: any;
  created_at: string;
}
