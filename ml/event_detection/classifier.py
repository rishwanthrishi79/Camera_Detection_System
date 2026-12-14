import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Dict, Any, Tuple

EVENT_CLASSES = [
    "NORMAL",
    "VIOLENCE",
    "CROWD_FORMATION",
    "INTRUSION",
    "LOITERING",
    "ABANDONED_OBJECT",
    "FALL_DETECTION",
    "TRAFFIC_INCIDENT"
]


class EventClassifier(nn.Module):
    """
    Multi-Class Safety Event Classifier
    Input: Fused Feature Tensor (B, fused_dim)
    Output: Event Class Probabilities & Predicted Label
    """
    def __init__(self, fused_dim: int = 512, num_classes: int = len(EVENT_CLASSES)):
        super(EventClassifier, self).__init__()
        self.classifier = nn.Sequential(
            nn.Linear(fused_dim, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(256, num_classes)
        )

    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Returns (logits, probabilities)
        """
        logits = self.classifier(x)
        probs = F.softmax(logits, dim=1)
        return logits, probs

    def predict(self, x: torch.Tensor) -> Dict[str, Any]:
        logits, probs = self.forward(x)
        conf, pred_idx = torch.max(probs, dim=1)
        
        idx = pred_idx.item()
        label = EVENT_CLASSES[idx]
        confidence = conf.item()

        class_probs = {EVENT_CLASSES[i]: round(probs[0, i].item(), 4) for i in range(len(EVENT_CLASSES))}

        return {
            "predicted_class": label,
            "confidence": round(confidence, 4),
            "class_probabilities": class_probs
        }
