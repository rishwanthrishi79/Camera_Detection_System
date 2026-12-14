import torch
import torch.nn as nn
from typing import Tuple


class CNNBackbone(nn.Module):
    """
    Backbone A — CNN (ResNet / ConvNeXt Architecture)
    Purpose: Extract spatial and appearance-based features from bounding box frames.
    Includes fallback architecture to handle PyTorch/Torchvision version mismatches seamlessly.
    """
    def __init__(self, feature_dim: int = 512, backbone_type: str = "resnet50"):
        super(CNNBackbone, self).__init__()
        self.backbone_type = backbone_type

        try:
            import torchvision.models as models
            resnet = models.resnet50(weights=None)
            self.features = nn.Sequential(*list(resnet.children())[:-1])
            in_features = 2048
        except Exception:
            # Native PyTorch CNN Fallback Block
            self.features = nn.Sequential(
                nn.Conv2d(3, 64, kernel_size=7, stride=2, padding=3, bias=False),
                nn.BatchNorm2d(64),
                nn.ReLU(inplace=True),
                nn.MaxPool2d(kernel_size=3, stride=2, padding=1),
                nn.Conv2d(64, 128, kernel_size=3, padding=1),
                nn.BatchNorm2d(128),
                nn.ReLU(inplace=True),
                nn.Conv2d(128, 256, kernel_size=3, padding=1),
                nn.BatchNorm2d(256),
                nn.ReLU(inplace=True),
                nn.AdaptiveAvgPool2d((1, 1))
            )
            in_features = 256

        self.projection = nn.Sequential(
            nn.Linear(in_features, feature_dim),
            nn.BatchNorm1d(feature_dim),
            nn.ReLU(inplace=True)
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        feat = self.features(x)
        feat = torch.flatten(feat, 1)
        projected = self.projection(feat)
        return projected
