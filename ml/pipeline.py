import os
import cv2
import torch
import numpy as np
from typing import Dict, Any, List, Optional
from ml.backbones.cnn.spatial_backbone import CNNBackbone
from ml.backbones.transformer.context_backbone import VisionTransformerBackbone
from ml.backbones.temporal.motion_backbone import TemporalBackbone
from ml.feature_fusion.fusion_engine import FeatureFusionModule
from ml.event_detection.classifier import EventClassifier
from ml.risk_scoring.risk_engine import risk_engine
from ml.explainability.grad_cam import grad_cam_explainer


class SafetySurveillancePipeline:
    """
    Complete Multi-Backbone Deep Feature Fusion AI Pipeline
    """
    def __init__(self, fusion_strategy: str = "ATTENTION", device: str = "cpu"):
        self.device = torch.device(device if torch.cuda.is_available() else "cpu")
        self.fusion_strategy = fusion_strategy

        # Instantiate 3 Backbones
        self.cnn_backbone = CNNBackbone(feature_dim=512).to(self.device)
        self.vit_backbone = VisionTransformerBackbone(feature_dim=512).to(self.device)
        self.temporal_backbone = TemporalBackbone(feature_dim=512).to(self.device)

        # Instantiate Fusion Module & Classifier
        self.fusion_module = FeatureFusionModule(
            cnn_dim=512, vit_dim=512, temporal_dim=512, fused_dim=512, fusion_strategy=fusion_strategy
        ).to(self.device)
        self.classifier = EventClassifier(fused_dim=512).to(self.device)

        # Set evaluation mode
        self.eval()

    def eval(self):
        self.cnn_backbone.eval()
        self.vit_backbone.eval()
        self.temporal_backbone.eval()
        self.fusion_module.eval()
        self.classifier.eval()

    def process_frame_sequence(
        self,
        frame: np.ndarray,
        sequence_clip: Optional[List[np.ndarray]] = None,
        event_id_str: str = "sample_001"
    ) -> Dict[str, Any]:
        """
        Process a surveillance frame & sequence clip through the full AI pipeline.
        """
        h, w, _ = frame.shape
        # Target dummy region of interest
        target_bbox = (int(w * 0.25), int(h * 0.25), int(w * 0.65), int(h * 0.75))

        # Preprocess single frame for CNN & ViT (B=1, C=3, H=224, W=224)
        resized_frame = cv2.resize(frame, (224, 224))
        frame_tensor = torch.tensor(resized_frame, dtype=torch.float32).permute(2, 0, 1).unsqueeze(0) / 255.0
        frame_tensor = frame_tensor.to(self.device)

        # Preprocess 16-frame sequence clip for 3D-CNN (B=1, C=3, T=16, H=112, W=112)
        if sequence_clip is None or len(sequence_clip) == 0:
            sequence_clip = [frame] * 16
        elif len(sequence_clip) < 16:
            sequence_clip += [sequence_clip[-1]] * (16 - len(sequence_clip))
        
        clip_frames = [cv2.resize(f, (112, 112)) for f in sequence_clip[:16]]
        clip_np = np.stack(clip_frames, axis=0)  # (16, 112, 112, 3)
        clip_tensor = torch.tensor(clip_np, dtype=torch.float32).permute(3, 0, 1, 2).unsqueeze(0) / 255.0
        clip_tensor = clip_tensor.to(self.device)

        with torch.no_grad():
            # 1. Extract Backbone Features Parallelly
            f_cnn = self.cnn_backbone(frame_tensor)
            f_vit = self.vit_backbone(frame_tensor)
            f_temp = self.temporal_backbone(clip_tensor)

            # 2. Fuse Features via Attention Mechanism
            fused, backbone_weights = self.fusion_module(f_cnn, f_vit, f_temp)

            # 3. Classify Event
            prediction = self.classifier.predict(fused)

        # 4. Dynamic Risk Score Calculation
        risk_score, severity = risk_engine.calculate_risk_score(
            event_type=prediction["predicted_class"],
            confidence=prediction["confidence"],
            duration_seconds=15.0,
            person_count=4
        )

        # 5. Generate Grad-CAM Heatmap Overlay
        heatmap_path = grad_cam_explainer.generate_heatmap_overlay(
            frame=frame,
            target_bbox=target_bbox,
            backbone_weights=backbone_weights,
            event_id=event_id_str
        )

        return {
            "predicted_class": prediction["predicted_class"],
            "confidence": prediction["confidence"],
            "class_probabilities": prediction["class_probabilities"],
            "risk_score": risk_score,
            "severity": severity,
            "backbone_weights": backbone_weights,
            "heatmap_path": heatmap_path,
            "fusion_strategy": self.fusion_strategy
        }


pipeline_instance = SafetySurveillancePipeline()
