"""
EXP3 – SRMStegNet Mimarisi (model_srm_stegnet.py)
İşlem sırası:
  x ([0, 1]) -> torch.round(x * 255.0) -> SRMFilterBank (3 -> 90, groups=3, sabit)
  -> TLU (clamp(-T, +T), T=3.0) -> BatchNorm2d(90) -> Conv1x1(90 -> 32)
  -> Blok 1 (32->32, stride=1, MaxPool yok, residual)
  -> Blok 2 (32->32, stride=1, MaxPool yok, residual)
  -> Blok 3 (32->64, AvgPool2d(2))
  -> Blok 4 (64->128, AvgPool2d(2))
  -> AdaptiveAvgPool2d(1) -> Linear(128->64) -> ReLU -> Dropout(0.3) -> Linear(64->2)
"""

import torch
import torch.nn as nn

from srm_filters import SRMFilterBank


class ResidualStegBlock(nn.Module):
    """Steganaliz için erken aşamada MaxPool içermeyen artıklı (residual) konvolüsyon bloğu."""

    def __init__(self, in_ch: int, out_ch: int, downsample: bool = False):
        super().__init__()
        self.conv1 = nn.Conv2d(in_ch, out_ch, kernel_size=3, padding=1, bias=False)
        self.bn1 = nn.BatchNorm2d(out_ch)
        self.relu = nn.ReLU(inplace=True)
        self.conv2 = nn.Conv2d(out_ch, out_ch, kernel_size=3, padding=1, bias=False)
        self.bn2 = nn.BatchNorm2d(out_ch)

        if in_ch != out_ch:
            self.shortcut = nn.Sequential(
                nn.Conv2d(in_ch, out_ch, kernel_size=1, bias=False),
                nn.BatchNorm2d(out_ch),
            )
        else:
            self.shortcut = nn.Identity()

        self.pool = nn.AvgPool2d(kernel_size=2, stride=2) if downsample else nn.Identity()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        identity = self.shortcut(x)
        out = self.relu(self.bn1(self.conv1(x)))
        out = self.bn2(self.conv2(out))
        out = self.relu(out + identity)
        return self.pool(out)


class SRMStegNet(nn.Module):
    """
    Sabit 30 SRM yüksek geçirgen ön filtreli MIL uyumlu steganaliz ağı.
    """

    def __init__(self, tlu_threshold: float = 3.0, num_classes: int = 2):
        super().__init__()
        self.tlu_threshold = float(tlu_threshold)
        self.srm = SRMFilterBank()
        self.srm_bn = nn.BatchNorm2d(90)
        self.channel_reduce = nn.Sequential(
            nn.Conv2d(90, 32, kernel_size=1, bias=False),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
        )

        # İlk 2 blokta MaxPool/AvgPool yok (64x64 çözünürlükte uzamsal faz korunur)
        self.block1 = ResidualStegBlock(32, 32, downsample=False)
        self.block2 = ResidualStegBlock(32, 32, downsample=False)
        # 3. ve 4. bloklarda AvgPool2d ile boyut indirgeme (64->32->16)
        self.block3 = ResidualStegBlock(32, 64, downsample=True)
        self.block4 = ResidualStegBlock(64, 128, downsample=True)

        self.gap = nn.AdaptiveAvgPool2d((1, 1))
        self.classifier = nn.Sequential(
            nn.Linear(128, 64),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(64, num_classes),
        )

    def forward(self, x: torch.Tensor, return_shapes: bool = False):
        # Mevcut dataset_mil_v2 [0,1] çıktısını kayıpsız [0,255] ölçeğine geri döndür
        x_255 = torch.round(x * 255.0)
        r = self.srm(x_255)
        r_tlu = torch.clamp(r, -self.tlu_threshold, self.tlu_threshold)
        r_bn = self.srm_bn(r_tlu)
        feat_32 = self.channel_reduce(r_bn)

        b1 = self.block1(feat_32)
        b2 = self.block2(b1)
        b3 = self.block3(b2)
        b4 = self.block4(b3)
        pooled = self.gap(b4).flatten(1)
        logits = self.classifier(pooled)

        if return_shapes:
            shapes = {
                "input_01": tuple(x.shape),
                "x_255": tuple(x_255.shape),
                "srm_90": tuple(r.shape),
                "tlu_90": tuple(r_tlu.shape),
                "bn_90": tuple(r_bn.shape),
                "reduce_32": tuple(feat_32.shape),
                "block1_stride1": tuple(b1.shape),
                "block2_stride1": tuple(b2.shape),
                "block3_avgpool": tuple(b3.shape),
                "block4_avgpool": tuple(b4.shape),
                "gap": tuple(pooled.shape),
                "logits": tuple(logits.shape),
            }
            return logits, shapes
        return logits
