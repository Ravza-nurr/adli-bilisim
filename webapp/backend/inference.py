"""
EXP3-v4 Tekil Görsel Steganaliz Inference Servisi (webapp/backend/inference.py).

Mevcut SRMStegNet (groups=3, tlu_threshold=3.0), stride64_edge yama çıkarımı ve
Norm-LSE (tau=1.0) pooling mantığını birebir kullanır. Hiçbir eğitim dosyası
veya checkpoint üzerinde değişiklik yapmaz.
"""

import io
import math
import os
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Union

import numpy as np
from PIL import Image, UnidentifiedImageError
import torch

# Mevcut proje modüllerine salt okunur erişim
REPO_ROOT = Path(__file__).resolve().parents[2]
YENI_VERI_DIR = REPO_ROOT / "yeni_veri_calismasi"
EXP2_DIR = YENI_VERI_DIR / "exp2_mil_raw_vs_stego"
EXP3_DIR = YENI_VERI_DIR / "exp3_srm_mil"
EXP3_V4_DIR = YENI_VERI_DIR / "exp3_v4_full"

for _p in (EXP2_DIR, EXP3_DIR, EXP3_V4_DIR):
    if _p.is_dir() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from dataset_mil_v2 import PATCH_SIZE, get_patch_coords  # noqa: E402
from model_srm_stegnet import SRMStegNet  # noqa: E402
from train_exp3_srm_mil_v4 import pool_bag_scores  # noqa: E402

DEFAULT_CHECKPOINT_CANDIDATES = [
    Path(os.environ["EXP3_V4_CHECKPOINT"]) if os.environ.get("EXP3_V4_CHECKPOINT") else None,
    Path(__file__).resolve().parent / "weights" / "best_model.pt",
    Path.home() / "Downloads" / "best_model (1).pt",
    Path.home() / "Downloads" / "best_model.pt",
]

MODEL_NAME = "EXP3-v4 SRMStegNet (groups=3, norm_lse, epoch=19)"
DECISION_THRESHOLD = 0.5
LSE_TAU = 1.0
TLU_THRESHOLD = 3.0


class ImageValidationError(ValueError):
    """Geçersiz veya 64x64 sınırından küçük görsel hatası."""


def resolve_checkpoint_path(checkpoint_path: Optional[Union[str, Path]] = None) -> Path:
    """Kullanılabilir EXP3-v4 checkpoint dosyasını mevcut konumundan çözer (kopyalamaz)."""
    if checkpoint_path is not None:
        p = Path(checkpoint_path)
        if not p.is_file():
            raise FileNotFoundError(f"Belirtilen checkpoint bulunamadı: {p}")
        return p

    for cand in DEFAULT_CHECKPOINT_CANDIDATES:
        if cand is not None and cand.is_file():
            return cand

    checked = [str(c) for c in DEFAULT_CHECKPOINT_CANDIDATES if c is not None]
    raise FileNotFoundError(
        "EXP3-v4 checkpoint dosyası bulunamadı. Kontrol edilen yollar: " + ", ".join(checked)
    )


class Exp3V4InferenceService:
    """EXP3-v4 (SRMStegNet + stride64_edge + Norm-LSE) tekil görsel inference servisi."""

    def __init__(
        self,
        checkpoint_path: Optional[Union[str, Path]] = None,
        device: Optional[str] = None,
        chunk_size: int = 64,
    ):
        if chunk_size < 1:
            raise ValueError(f"chunk_size >= 1 olmalıdır, alınan: {chunk_size}")

        self.checkpoint_path = resolve_checkpoint_path(checkpoint_path)
        self.device = torch.device(device if device else ("cuda" if torch.cuda.is_available() else "cpu"))
        self.chunk_size = int(chunk_size)

        ckpt = torch.load(self.checkpoint_path, map_location="cpu", weights_only=False)
        self.checkpoint_epoch = int(ckpt.get("epoch", -1))
        self.checkpoint_pooling = str(ckpt.get("train_pooling", "norm_lse"))
        self.checkpoint_val_select_score = ckpt.get("selection_score")

        if self.checkpoint_pooling != "norm_lse":
            raise ValueError(f"Beklenen train_pooling='norm_lse', bulunan: {self.checkpoint_pooling}")

        self.model = SRMStegNet(tlu_threshold=TLU_THRESHOLD, num_classes=2)
        self.model.load_state_dict(ckpt["model_state_dict"], strict=True)
        self.model.to(self.device)
        self.model.eval()

    @staticmethod
    def _open_image(source: Union[str, Path, bytes, Image.Image]) -> Image.Image:
        if isinstance(source, Image.Image):
            return source
        if isinstance(source, (bytes, bytearray)):
            try:
                return Image.open(io.BytesIO(source))
            except UnidentifiedImageError as exc:
                raise ImageValidationError("Yüklenen dosya geçerli bir görsel olarak açılamadı.") from exc
        p = Path(source)
        if not p.is_file():
            raise FileNotFoundError(f"Görsel dosyası bulunamadı: {p}")
        try:
            return Image.open(p)
        except UnidentifiedImageError as exc:
            raise ImageValidationError(f"Dosya geçerli bir görsel değil: {p.name}") from exc

    def _extract_patches_tensor(self, im: Image.Image) -> Dict[str, Any]:
        orig_mode = im.mode
        orig_format = im.format or "UNKNOWN"
        w, h = im.size
        if w < PATCH_SIZE or h < PATCH_SIZE:
            raise ImageValidationError(
                f"Görsel boyutu en az {PATCH_SIZE}x{PATCH_SIZE} piksel olmalıdır; "
                f"yüklenen görsel: {w}x{h}."
            )

        rgb_im = im.convert("RGB") if im.mode != "RGB" else im
        arr = np.asarray(rgb_im, dtype=np.uint8)
        coords = get_patch_coords(w, h, mode="stride64_edge", patch_size=PATCH_SIZE)

        patches = []
        for c in coords:
            x0, y0, x1, y1 = c["box"]
            patch = arr[y0:y1, x0:x1, :]
            if patch.shape != (PATCH_SIZE, PATCH_SIZE, 3):
                raise RuntimeError(f"Beklenmeyen yama boyutu: {patch.shape}")
            patches.append(np.transpose(patch, (2, 0, 1)))

        patches_t = torch.from_numpy(np.stack(patches, axis=0)).float().div_(255.0)
        return {
            "patches": patches_t,
            "width": int(w),
            "height": int(h),
            "n_patches": len(patches),
            "original_mode": orig_mode,
            "image_format": orig_format,
        }

    def predict(
        self,
        source: Union[str, Path, bytes, Image.Image],
        chunk_size: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Tek bir görseli RAW / STEGO olarak sınıflandırır."""
        eff_chunk = int(chunk_size if chunk_size is not None else self.chunk_size)
        if eff_chunk < 1:
            raise ValueError(f"chunk_size >= 1 olmalıdır, alınan: {eff_chunk}")

        im = self._open_image(source)
        close_after = not isinstance(source, Image.Image)
        try:
            prep = self._extract_patches_tensor(im)
        finally:
            if close_after:
                im.close()

        patches_t = prep["patches"]
        n_patches = prep["n_patches"]

        patch_scores_chunks = []
        self.model.eval()
        with torch.inference_mode():
            for start in range(0, n_patches, eff_chunk):
                batch = patches_t[start : start + eff_chunk].to(self.device)
                logits = self.model(batch)
                scores = (logits[:, 1] - logits[:, 0]).detach().cpu()
                patch_scores_chunks.append(scores)

        cat_scores = torch.cat(patch_scores_chunks, dim=0)
        if torch.isnan(cat_scores).any() or torch.isinf(cat_scores).any():
            raise RuntimeError("Model çıktısında NaN veya Inf tespit edildi.")

        bag_score_t = pool_bag_scores(
            cat_scores,
            [n_patches],
            method="norm_lse",
            lse_tau=LSE_TAU,
        )[0]
        bag_score = float(bag_score_t.item())
        if math.isnan(bag_score) or math.isinf(bag_score):
            raise RuntimeError("Pool edilmiş bag_score içinde NaN veya Inf tespit edildi.")

        clipped = max(-40.0, min(40.0, bag_score))
        prob_stego = 1.0 / (1.0 + math.exp(-clipped))
        prob_raw = 1.0 - prob_stego
        prediction = "STEGO" if prob_stego >= DECISION_THRESHOLD else "RAW"

        return {
            "prediction": prediction,
            "prob_raw": round(prob_raw, 6),
            "prob_stego": round(prob_stego, 6),
            "bag_score": round(bag_score, 6),
            "n_patches": int(n_patches),
            "image_width": prep["width"],
            "image_height": prep["height"],
            "model_name": MODEL_NAME,
            "decision_threshold": DECISION_THRESHOLD,
            "pooling": "norm_lse",
            "lse_tau": LSE_TAU,
            "checkpoint_epoch": self.checkpoint_epoch,
            "image_mode_original": prep["original_mode"],
            "image_format": prep["image_format"],
        }


_DEFAULT_SERVICE: Optional[Exp3V4InferenceService] = None


def get_inference_service(
    checkpoint_path: Optional[Union[str, Path]] = None,
    device: Optional[str] = None,
    chunk_size: int = 64,
) -> Exp3V4InferenceService:
    global _DEFAULT_SERVICE
    if _DEFAULT_SERVICE is None or checkpoint_path is not None:
        svc = Exp3V4InferenceService(
            checkpoint_path=checkpoint_path,
            device=device,
            chunk_size=chunk_size,
        )
        if checkpoint_path is None:
            _DEFAULT_SERVICE = svc
        return svc
    return _DEFAULT_SERVICE


def predict_image(
    source: Union[str, Path, bytes, Image.Image],
    checkpoint_path: Optional[Union[str, Path]] = None,
    chunk_size: int = 64,
) -> Dict[str, Any]:
    svc = get_inference_service(checkpoint_path=checkpoint_path, chunk_size=chunk_size)
    return svc.predict(source, chunk_size=chunk_size)
