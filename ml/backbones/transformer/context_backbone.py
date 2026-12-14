import torch
import torch.nn as nn


class VisionTransformerBackbone(nn.Module):
    """
    Backbone B — Vision Transformer (Swin-T / ViT Architecture)
    Purpose: Capture global spatial relationships and contextual information across regions.
    """
    def __init__(self, feature_dim: int = 512, backbone_type: str = "swin_t"):
        super(VisionTransformerBackbone, self).__init__()
        self.backbone_type = backbone_type

        try:
            import torchvision.models as models
            swin = models.swin_t(weights=None)
            self.features = swin.features
            self.norm = swin.norm
            self.permute = swin.permute
            self.avgpool = swin.avgpool
            in_features = 768
            self.use_tv = True
        except Exception:
            # Self-Attention Patch Embedding Fallback
            self.patch_embed = nn.Sequential(
                nn.Conv2d(3, 128, kernel_size=16, stride=16),
                nn.AdaptiveAvgPool2d((1, 1))
            )
            self.self_attn = nn.MultiheadAttention(embed_dim=128, num_heads=4, batch_first=True)
            in_features = 128
            self.use_tv = False

        self.projection = nn.Sequential(
            nn.Linear(in_features, feature_dim),
            nn.LayerNorm(feature_dim),
            nn.GELU()
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if self.use_tv:
            x = self.features(x)
            x = self.norm(x)
            x = self.permute(x)
            x = self.avgpool(x)
            feat = torch.flatten(x, 1)
        else:
            p = self.patch_embed(x)
            p = torch.flatten(p, 1).unsqueeze(1)  # (B, 1, 128)
            attn_out, _ = self.self_attn(p, p, p)
            feat = attn_out.squeeze(1)

        projected = self.projection(feat)
        return projected
