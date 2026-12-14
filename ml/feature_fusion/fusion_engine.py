import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Tuple, Dict


class FeatureFusionModule(nn.Module):
    """
    Explainable Multi-Backbone Feature Fusion Engine
    Supports 4 Fusion Strategies:
    1. Early Fusion (Concatenation)
    2. Intermediate Fusion (Linear Projection + MLP)
    3. Attention-Based Fusion (Learnable Attention Weights α_cnn, α_vit, α_temp)
    4. Late Fusion (Ensemble Logits)
    """
    def __init__(
        self,
        cnn_dim: int = 512,
        vit_dim: int = 512,
        temporal_dim: int = 512,
        fused_dim: int = 512,
        fusion_strategy: str = "ATTENTION"
    ):
        super(FeatureFusionModule, self).__init__()
        self.fusion_strategy = fusion_strategy.upper()
        self.fused_dim = fused_dim

        # 1. Projections to common vector space
        self.proj_cnn = nn.Linear(cnn_dim, fused_dim)
        self.proj_vit = nn.Linear(vit_dim, fused_dim)
        self.proj_temp = nn.Linear(temporal_dim, fused_dim)

        # 2. Attention-Based Fusion Network
        self.attention_mlp = nn.Sequential(
            nn.Linear(fused_dim, 128),
            nn.Tanh(),
            nn.Linear(128, 1)
        )

        # 3. Early Fusion MLP
        self.early_mlp = nn.Sequential(
            nn.Linear(cnn_dim + vit_dim + temporal_dim, fused_dim),
            nn.BatchNorm1d(fused_dim),
            nn.ReLU()
        )

        # 4. Intermediate Fusion MLP
        self.intermediate_mlp = nn.Sequential(
            nn.Linear(fused_dim * 3, fused_dim),
            nn.BatchNorm1d(fused_dim),
            nn.ReLU()
        )

    def forward(
        self,
        f_cnn: torch.Tensor,
        f_vit: torch.Tensor,
        f_temp: torch.Tensor
    ) -> Tuple[torch.Tensor, Dict[str, float]]:
        """
        Inputs:
            f_cnn: (B, cnn_dim)
            f_vit: (B, vit_dim)
            f_temp: (B, temporal_dim)
        Returns:
            fused_tensor: (B, fused_dim)
            attention_weights: Dict with average weights per backbone for XAI
        """
        # Feature Normalization (L2)
        f_cnn_norm = F.normalize(f_cnn, p=2, dim=1)
        f_vit_norm = F.normalize(f_vit, p=2, dim=1)
        f_temp_norm = F.normalize(f_temp, p=2, dim=1)

        # Linear projections
        z_cnn = self.proj_cnn(f_cnn_norm)
        z_vit = self.proj_vit(f_vit_norm)
        z_temp = self.proj_temp(f_temp_norm)

        if self.fusion_strategy == "EARLY":
            concatenated = torch.cat([f_cnn_norm, f_vit_norm, f_temp_norm], dim=1)
            fused = self.early_mlp(concatenated)
            weights = {"cnn_weight": 0.333, "vit_weight": 0.333, "temporal_weight": 0.333}

        elif self.fusion_strategy == "INTERMEDIATE":
            stacked = torch.cat([z_cnn, z_vit, z_temp], dim=1)
            fused = self.intermediate_mlp(stacked)
            weights = {"cnn_weight": 0.333, "vit_weight": 0.333, "temporal_weight": 0.333}

        elif self.fusion_strategy == "ATTENTION":
            # Compute score for each backbone
            score_cnn = self.attention_mlp(z_cnn)  # (B, 1)
            score_vit = self.attention_mlp(z_vit)  # (B, 1)
            score_temp = self.attention_mlp(z_temp)  # (B, 1)

            # Stack & Softmax
            scores = torch.cat([score_cnn, score_vit, score_temp], dim=1)  # (B, 3)
            attn_weights = F.softmax(scores, dim=1)  # (B, 3)

            a_cnn = attn_weights[:, 0:1]
            a_vit = attn_weights[:, 1:2]
            a_temp = attn_weights[:, 2:3]

            # Weighted combination
            fused = a_cnn * z_cnn + a_vit * z_vit + a_temp * z_temp

            avg_a_cnn = a_cnn.mean().item()
            avg_a_vit = a_vit.mean().item()
            avg_a_temp = a_temp.mean().item()
            weights = {
                "cnn_weight": round(avg_a_cnn, 4),
                "vit_weight": round(avg_a_vit, 4),
                "temporal_weight": round(avg_a_temp, 4)
            }

        else:  # LATE
            fused = (z_cnn + z_vit + z_temp) / 3.0
            weights = {"cnn_weight": 0.333, "vit_weight": 0.333, "temporal_weight": 0.333}

        return fused, weights
