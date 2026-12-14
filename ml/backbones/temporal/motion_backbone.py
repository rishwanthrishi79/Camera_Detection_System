import torch
import torch.nn as nn


class TemporalBackbone(nn.Module):
    """
    Backbone C — Temporal/Video Model (3D-CNN / R2Plus1D Architecture)
    Purpose: Capture motion dynamics and temporal behavior over sequence clips.
    """
    def __init__(self, feature_dim: int = 512, backbone_type: str = "r2plus1d_18"):
        super(TemporalBackbone, self).__init__()
        self.backbone_type = backbone_type

        try:
            import torchvision.models.video as video_models
            r2plus1d = video_models.r2plus1d_18(weights=None)
            self.stem = r2plus1d.stem
            self.layer1 = r2plus1d.layer1
            self.layer2 = r2plus1d.layer2
            self.layer3 = r2plus1d.layer3
            self.layer4 = r2plus1d.layer4
            self.avgpool = r2plus1d.avgpool
            in_features = 512
            self.use_tv = True
        except Exception:
            # Native PyTorch 3D-CNN Conv3D Fallback
            self.conv3d_net = nn.Sequential(
                nn.Conv3d(3, 64, kernel_size=(3, 3, 3), padding=(1, 1, 1)),
                nn.BatchNorm3d(64),
                nn.ReLU(inplace=True),
                nn.MaxPool3d(kernel_size=(2, 2, 2)),
                nn.Conv3d(64, 128, kernel_size=(3, 3, 3), padding=(1, 1, 1)),
                nn.BatchNorm3d(128),
                nn.ReLU(inplace=True),
                nn.AdaptiveAvgPool3d((1, 1, 1))
            )
            in_features = 128
            self.use_tv = False

        self.projection = nn.Sequential(
            nn.Linear(in_features, feature_dim),
            nn.BatchNorm1d(feature_dim),
            nn.ReLU(inplace=True)
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Input shape: (B, C, T, H, W)
        """
        if self.use_tv:
            x = self.stem(x)
            x = self.layer1(x)
            x = self.layer2(x)
            x = self.layer3(x)
            x = self.layer4(x)
            x = self.avgpool(x)
            feat = torch.flatten(x, 1)
        else:
            feat = self.conv3d_net(x)
            feat = torch.flatten(feat, 1)

        projected = self.projection(feat)
        return projected
