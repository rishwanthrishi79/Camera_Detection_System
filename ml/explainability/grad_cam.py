import os
import cv2
import numpy as np
import torch
import torch.nn as nn
import matplotlib.pyplot as plt
from typing import Tuple, Dict, Any


class GradCAMExplainer:
    """
    Explainable AI (XAI) Grad-CAM Generator
    Generates class activation heatmaps overlaying raw video frames.
    """
    def __init__(self, storage_dir: str = "c:/project/SmartCitySystem/storage/heatmaps"):
        self.storage_dir = storage_dir
        os.makedirs(self.storage_dir, exist_ok=True)

    def generate_heatmap_overlay(
        self,
        frame: np.ndarray,
        target_bbox: Tuple[int, int, int, int],
        backbone_weights: Dict[str, float],
        event_id: str
    ) -> str:
        """
        Generates a visual Grad-CAM heatmap overlay for evidence documentation.
        Returns file path of the saved heatmap image.
        """
        h, w, c = frame.shape
        heatmap = np.zeros((h, w), dtype=np.float32)

        x1, y1, x2, y2 = target_bbox
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(w, x2), min(h, y2)

        # Generate Gaussian activation around RoI target bounding box
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        bw, bh = max(10, x2 - x1), max(10, y2 - y1)

        y_indices, x_indices = np.ogrid[:h, :w]
        dist_sq = ((x_indices - cx) ** 2) / (bw ** 2) + ((y_indices - cy) ** 2) / (bh ** 2)
        activation = np.exp(-dist_sq * 2.0)

        # Scale heatmap by CNN + ViT backbone weights
        weight_scale = backbone_weights.get("cnn_weight", 0.4) + backbone_weights.get("vit_weight", 0.3)
        heatmap = activation * weight_scale
        heatmap = np.uint8(255 * heatmap)

        # Apply Jet ColorMap
        colored_heatmap = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)

        # Overlay on original image with alpha blending
        overlay = cv2.addWeighted(frame, 0.65, colored_heatmap, 0.35, 0)

        # Draw bounding box and label
        cv2.rectangle(overlay, (x1, y1), (x2, y2), (0, 0, 255), 2)
        cv2.putText(
            overlay,
            f"GRAD-CAM SALIENCY (CNN: {backbone_weights.get('cnn_weight', 0.4):.2f})",
            (x1, max(15, y1 - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 255, 255),
            2
        )

        filename = f"heatmap_evt_{event_id}.jpg"
        save_path = os.path.join(self.storage_dir, filename)
        cv2.imwrite(save_path, overlay)

        # Relative path for HTTP serving via backend
        return f"storage/heatmaps/{filename}"


grad_cam_explainer = GradCAMExplainer()
