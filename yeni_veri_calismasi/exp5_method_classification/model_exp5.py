"""
EXP5 – Modüler 4 Sınıflı SRMStegNet Mimarisi (model_exp5.py).

- Varsayılan `srm_mode="groups3"`: EXP3-v4 ile birebir aynı sabit 30x3 SRM ön filtre,
  TLU(T=3.0), BatchNorm2d(90), Conv1x1(90->32) ve 4 artıklı (residual) blok; çıkış 4 sınıf.
- İlerideki cross-channel kestirme ablasyonu için `srm_mode="channel_shared"` ön ucu
  modüler olarak ayrılmıştır (omurga ve sınıflandırıcı arayüzü aynıdır).
"""

import sys
from pathlib import Path

import torch
import torch.nn as nn

THIS_DIR = Path(__file__).resolve().parent
EXP3_DIR = THIS_DIR.parent / "exp3_srm_mil"
if EXP3_DIR.is_dir() and str(EXP3_DIR) not in sys.path:
    sys.path.insert(0, str(EXP3_DIR))

from srm_filters import SRMFilterBank, build_srm_30_kernels  # noqa: E402


class ResidualStegBlock(nn.Module):
    """Erken aşamada MaxPool içermeyen artıklı (residual) konvolüsyon bloğu."""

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


class Groups3SRMFrontend(nn.Module):
    """EXP3-v4 ile birebir aynı groups=3 (3 -> 90 -> 32) SRM ön ucu."""

    def __init__(self, tlu_threshold: float = 3.0):
        super().__init__()
        self.tlu_threshold = float(tlu_threshold)
        self.srm = SRMFilterBank()
        self.srm_bn = nn.BatchNorm2d(90)
        self.channel_reduce = nn.Sequential(
            nn.Conv2d(90, 32, kernel_size=1, bias=False),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
        )

    def forward(self, x_255: torch.Tensor) -> torch.Tensor:
        r = self.srm(x_255)
        r_tlu = torch.clamp(r, -self.tlu_threshold, self.tlu_threshold)
        r_bn = self.srm_bn(r_tlu)
        return self.channel_reduce(r_bn)


class ChannelSharedSRMFrontend(nn.Module):
    """
    Sonraki cross-channel kestirme ablasyonu için kanal-paylaşımlı SRM ön ucu:
    Her RGB kanalına aynı 30 SRM filtresi + ortak BN(30) + ortak Conv1x1(30->32)
    uygulanır ve kanal ortalamasıyla 32 kanala indirgenir (R-G/G-B farkı engellenir).
    """

    def __init__(self, tlu_threshold: float = 3.0):
        super().__init__()
        self.tlu_threshold = float(tlu_threshold)
        w30 = torch.from_numpy(build_srm_30_kernels()).unsqueeze(1)  # (30, 1, 5, 5)
        self.srm = nn.Conv2d(
            in_channels=1,
            out_channels=30,
            kernel_size=5,
            padding=2,
            padding_mode="reflect",
            bias=False,
        )
        with torch.no_grad():
            self.srm.weight.copy_(w30)
        for p in self.srm.parameters():
            p.requires_grad = False

        self.srm_bn = nn.BatchNorm2d(30)
        self.channel_reduce = nn.Sequential(
            nn.Conv2d(30, 32, kernel_size=1, bias=False),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
        )

    def forward(self, x_255: torch.Tensor) -> torch.Tensor:
        b, c, h, w = x_255.shape
        x_flat = x_255.reshape(b * c, 1, h, w)
        r = self.srm(x_flat)
        r_tlu = torch.clamp(r, -self.tlu_threshold, self.tlu_threshold)
        r_bn = self.srm_bn(r_tlu)
        feat = self.channel_reduce(r_bn)
        return feat.reshape(b, c, 32, h, w).mean(dim=1)


def build_srm_frontend(srm_mode: str = "groups3", tlu_threshold: float = 3.0) -> nn.Module:
    if srm_mode == "groups3":
        return Groups3SRMFrontend(tlu_threshold=tlu_threshold)
    if srm_mode == "channel_shared":
        return ChannelSharedSRMFrontend(tlu_threshold=tlu_threshold)
    raise ValueError(f"Desteklenmeyen srm_mode: {srm_mode}. Seçenekler: 'groups3', 'channel_shared'")


class Exp5SRMStegNet(nn.Module):
    """EXP5 4 sınıflı (RAW, LSB, BPCS, PVD) MIL uyumlu steganaliz ağı."""

    def __init__(
        self,
        tlu_threshold: float = 3.0,
        num_classes: int = 4,
        srm_mode: str = "groups3",
    ):
        super().__init__()
        self.tlu_threshold = float(tlu_threshold)
        self.num_classes = int(num_classes)
        self.srm_mode = str(srm_mode)

        self.frontend = build_srm_frontend(srm_mode=self.srm_mode, tlu_threshold=self.tlu_threshold)

        self.block1 = ResidualStegBlock(32, 32, downsample=False)
        self.block2 = ResidualStegBlock(32, 32, downsample=False)
        self.block3 = ResidualStegBlock(32, 64, downsample=True)
        self.block4 = ResidualStegBlock(64, 128, downsample=True)

        self.gap = nn.AdaptiveAvgPool2d((1, 1))
        self.classifier = nn.Sequential(
            nn.Linear(128, 64),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(64, self.num_classes),
        )

    def forward(self, x: torch.Tensor, return_shapes: bool = False):
        x_255 = torch.round(x * 255.0)
        feat_32 = self.frontend(x_255)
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
                "frontend_32": tuple(feat_32.shape),
                "block1": tuple(b1.shape),
                "block2": tuple(b2.shape),
                "block3": tuple(b3.shape),
                "block4": tuple(b4.shape),
                "gap": tuple(pooled.shape),
                "logits": tuple(logits.shape),
            }
            return logits, shapes
        return logits
