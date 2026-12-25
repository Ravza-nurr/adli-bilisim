"""
EXP3 – 30 Adet Sabit 5x5 SRM Yüksek Geçirgen Kalıntı Filtresi
Kaynak: Fridrich & Kodovsky (2012), IEEE TIFS; Ye et al. (2017), IEEE TIFS.
- Tüm 30 çekirdek (K01..K30) EXP3_SRM_SON_DOGRULAMA.md'de doğrulandığı biçimde birebir tanımlanır.
- Her aile kendi ölçek bölenine (1, 2, 3, 4, 12) bölünerek merkez piksel yanıtı |center| = 1.0 yapılır.
- RGB kanallarına ayrı uygulanan groups=3, 90 kanallı sabit Conv2d katmanı sağlanır.
"""

import numpy as np
import torch
import torch.nn as nn


def build_srm_30_kernels() -> np.ndarray:
    """
    30 adet normalize edilmiş 5x5 SRM çekirdeğini (30, 5, 5) float32 dizisi olarak döndürür.
    """
    kernels = []

    # 1. Aile: 1st-order (8 yön, bölen = 1) -> K01..K08
    dirs_8 = [
        (0, 1), (1, 1), (1, 0), (1, -1),
        (0, -1), (-1, -1), (-1, 0), (-1, 1),
    ]
    for dr, dc in dirs_8:
        k = np.zeros((5, 5), dtype=np.float32)
        k[2, 2] = -1.0
        k[2 + dr, 2 + dc] = 1.0
        kernels.append(k / 1.0)

    # 2. Aile: 2nd-order (4 eksen, bölen = 2) -> K09..K12
    axes_4 = [(0, 1), (1, 0), (1, 1), (1, -1)]
    for dr, dc in axes_4:
        k = np.zeros((5, 5), dtype=np.float32)
        k[2 - dr, 2 - dc] = -1.0
        k[2, 2] = 2.0
        k[2 + dr, 2 + dc] = -1.0
        kernels.append(k / 2.0)

    # 3. Aile: 3rd-order (8 yön, bölen = 3) -> K13..K20
    for dr, dc in dirs_8:
        k = np.zeros((5, 5), dtype=np.float32)
        k[2 - dr, 2 - dc] = 1.0
        k[2, 2] = -3.0
        k[2 + dr, 2 + dc] = 3.0
        k[2 + 2 * dr, 2 + 2 * dc] = -1.0
        kernels.append(k / 3.0)

    # 4. Aile: EDGE 3x3 (4 döndürme, bölen = 4) -> K21..K24
    edge3 = np.zeros((5, 5), dtype=np.float32)
    edge3[1:4, 1:4] = np.array([
        [-1,  2, -1],
        [ 2, -4,  2],
        [ 0,  0,  0],
    ], dtype=np.float32)
    for r_idx in range(4):
        kernels.append(np.rot90(edge3, k=r_idx).copy() / 4.0)

    # 5. Aile: SQUARE 3x3 (1 çekirdek, bölen = 4) -> K25
    sq3 = np.zeros((5, 5), dtype=np.float32)
    sq3[1:4, 1:4] = np.array([
        [-1,  2, -1],
        [ 2, -4,  2],
        [-1,  2, -1],
    ], dtype=np.float32)
    kernels.append(sq3 / 4.0)

    # 6. Aile: EDGE 5x5 (4 döndürme, bölen = 12) -> K26..K29
    edge5 = np.array([
        [-1,  2, -2,  2, -1],
        [ 2, -6,  8, -6,  2],
        [-2,  8, -12, 8, -2],
        [ 0,  0,  0,  0,  0],
        [ 0,  0,  0,  0,  0],
    ], dtype=np.float32)
    for r_idx in range(4):
        kernels.append(np.rot90(edge5, k=r_idx).copy() / 12.0)

    # 7. Aile: SQUARE 5x5 / KV (1 çekirdek, bölen = 12) -> K30
    kv5 = np.array([
        [-1,  2, -2,  2, -1],
        [ 2, -6,  8, -6,  2],
        [-2,  8, -12, 8, -2],
        [ 2, -6,  8, -6,  2],
        [-1,  2, -2,  2, -1],
    ], dtype=np.float32)
    kernels.append(kv5 / 12.0)

    arr = np.stack(kernels, axis=0).astype(np.float32)
    assert arr.shape == (30, 5, 5), f"Beklenen şekil (30, 5, 5), alınan: {arr.shape}"
    assert len(set(tuple(k.flatten().tolist()) for k in arr)) == 30, "Tekrarlayan SRM çekirdeği!"
    for idx, k in enumerate(arr):
        assert abs(float(k.sum())) < 1e-5, f"K{idx+1:02d} toplamı sıfır değil: {k.sum()}"
        assert abs(abs(float(k[2, 2])) - 1.0) < 1e-6, f"K{idx+1:02d} merkez yanıtı != 1.0: {k[2, 2]}"
    return arr


class SRMFilterBank(nn.Module):
    """
    RGB kanallarının yüksek frekanslı kalıntılarını ilk katmanda ayrı korumak için
    groups=3 (depthwise: 3 -> 90 kanal) sabit SRM konvolüsyon katmanı.
    Girdi [0, 255] ölçeğinde olmalıdır.
    """

    def __init__(self):
        super().__init__()
        w30 = torch.from_numpy(build_srm_30_kernels()).unsqueeze(1)  # (30, 1, 5, 5)
        w90 = w30.repeat(3, 1, 1, 1)  # (90, 1, 5, 5): R[0:30], G[30:60], B[60:90]
        self.conv = nn.Conv2d(
            in_channels=3,
            out_channels=90,
            kernel_size=5,
            padding=2,
            padding_mode="reflect",
            groups=3,
            bias=False,
        )
        with torch.no_grad():
            self.conv.weight.copy_(w90)
        for p in self.conv.parameters():
            p.requires_grad = False

    def forward(self, x_255: torch.Tensor) -> torch.Tensor:
        return self.conv(x_255)
