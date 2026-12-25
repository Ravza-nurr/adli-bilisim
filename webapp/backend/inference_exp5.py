"""
EXP5 4 Sınıflı Tekil Görsel Steganaliz Inference Servisi (webapp/backend/inference_exp5.py).

Eğitimde kullanılan Exp5SRMStegNet (srm_mode="groups3", tlu_threshold=3.0, num_classes=4),
stride64_edge 64x64 yama çıkarımı ve sınıf bazlı Norm-LSE (tau=1.0) pooling mantığını
birebir uygular. Mevcut EXP3-v4 servisinden (inference.py) tamamen bağımsızdır.
"""

import io
import os
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Union

import numpy as np
from PIL import Image, UnidentifiedImageError
import torch

REPO_ROOT = Path(__file__).resolve().parents[2]
YENI_VERI_DIR = REPO_ROOT / "yeni_veri_calismasi"
EXP2_DIR = YENI_VERI_DIR / "exp2_mil_raw_vs_stego"
EXP3_DIR = YENI_VERI_DIR / "exp3_srm_mil"
EXP5_DIR = YENI_VERI_DIR / "exp5_method_classification"

for _p in (EXP2_DIR, EXP3_DIR, EXP5_DIR):
    if _p.is_dir() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from dataset_mil_v2 import PATCH_SIZE, get_patch_coords  # noqa: E402
from dataset_exp5 import CLASS_NAMES  # noqa: E402
from model_exp5 import Exp5SRMStegNet  # noqa: E402
from train_exp5 import pool_bag_logits_4class  # noqa: E402

DEFAULT_EXP5_CHECKPOINT_CANDIDATES = [
    Path(os.environ["EXP5_CHECKPOINT"]) if os.environ.get("EXP5_CHECKPOINT") else None,
    Path(__file__).resolve().parent / "weights" / "best_model_exp5.pt",
]

LSE_TAU = 1.0
TLU_THRESHOLD = 3.0
EXPECTED_SRM_MODE = "groups3"
EXPECTED_POOLING = "norm_lse"


class Exp5ImageValidationError(ValueError):
    """Geçersiz veya 64x64 sınırından küçük görsel hatası (EXP5)."""


def resolve_exp5_checkpoint_path(checkpoint_path: Optional[Union[str, Path]] = None) -> Path:
    """Kullanılabilir EXP5 checkpoint dosyasını mevcut konumundan çözer."""
    if checkpoint_path is not None:
        p = Path(checkpoint_path)
        if not p.is_file():
            raise FileNotFoundError(f"Belirtilen EXP5 checkpoint bulunamadı: {p}")
        return p

    for cand in DEFAULT_EXP5_CHECKPOINT_CANDIDATES:
        if cand is not None and cand.is_file():
            return cand

    checked = [str(c) for c in DEFAULT_EXP5_CHECKPOINT_CANDIDATES if c is not None]
    raise FileNotFoundError(
        "EXP5 checkpoint dosyası bulunamadı. Kontrol edilen yollar: " + ", ".join(checked)
    )


class Exp5InferenceService:
    """EXP5 (Exp5SRMStegNet + stride64_edge + 4-sınıf Norm-LSE) tekil görsel inference servisi."""

    def __init__(
        self,
        checkpoint_path: Optional[Union[str, Path]] = None,
        device: Optional[str] = None,
        chunk_size: int = 64,
    ):
        if chunk_size < 1:
            raise ValueError(f"chunk_size >= 1 olmalıdır, alınan: {chunk_size}")

        self.checkpoint_path = resolve_exp5_checkpoint_path(checkpoint_path)
        self.device = torch.device(device if device else ("cuda" if torch.cuda.is_available() else "cpu"))
        self.chunk_size = int(chunk_size)

        ckpt = torch.load(self.checkpoint_path, map_location="cpu", weights_only=False)
        self.checkpoint_epoch = int(ckpt.get("epoch", -1))
        self.srm_mode = str(ckpt.get("srm_mode", EXPECTED_SRM_MODE))
        self.checkpoint_pooling = str(ckpt.get("train_pooling", EXPECTED_POOLING))
        self.checkpoint_val_select_score = ckpt.get("selection_score")

        if self.srm_mode != EXPECTED_SRM_MODE:
            raise ValueError(f"Beklenen srm_mode='{EXPECTED_SRM_MODE}', bulunan: {self.srm_mode}")
        if self.checkpoint_pooling != EXPECTED_POOLING:
            raise ValueError(f"Beklenen train_pooling='{EXPECTED_POOLING}', bulunan: {self.checkpoint_pooling}")

        self.model = Exp5SRMStegNet(
            tlu_threshold=TLU_THRESHOLD,
            num_classes=len(CLASS_NAMES),
            srm_mode=self.srm_mode,
        )
        self.model.load_state_dict(ckpt["model_state_dict"], strict=True)
        self.model.to(self.device)
        self.model.eval()

        self.model_name = (
            f"EXP5 Exp5SRMStegNet ({self.srm_mode}, {self.checkpoint_pooling}, epoch={self.checkpoint_epoch})"
        )

    @staticmethod
    def _open_image(source: Union[str, Path, bytes, Image.Image]) -> Image.Image:
        if isinstance(source, Image.Image):
            return source
        if isinstance(source, (bytes, bytearray)):
            try:
                return Image.open(io.BytesIO(source))
            except UnidentifiedImageError as exc:
                raise Exp5ImageValidationError("Yüklenen dosya geçerli bir görsel olarak açılamadı.") from exc
        p = Path(source)
        if not p.is_file():
            raise FileNotFoundError(f"Görsel dosyası bulunamadı: {p}")
        try:
            return Image.open(p)
        except UnidentifiedImageError as exc:
            raise Exp5ImageValidationError(f"Dosya geçerli bir görsel değil: {p.name}") from exc

    def _extract_patches_tensor(self, im: Image.Image) -> Dict[str, Any]:
        orig_mode = im.mode
        orig_format = im.format or "UNKNOWN"
        w, h = im.size
        if w < PATCH_SIZE or h < PATCH_SIZE:
            raise Exp5ImageValidationError(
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
        """Tek bir görseli RAW / LSB / BPCS / PVD sınıflarından biri olarak sınıflandırır."""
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

        patch_logits_chunks = []
        self.model.eval()
        with torch.inference_mode():
            for start in range(0, n_patches, eff_chunk):
                batch = patches_t[start : start + eff_chunk].to(self.device)
                logits = self.model(batch).detach().cpu()
                patch_logits_chunks.append(logits)

        cat_logits = torch.cat(patch_logits_chunks, dim=0)
        if torch.isnan(cat_logits).any() or torch.isinf(cat_logits).any():
            raise RuntimeError("EXP5 model çıktısında NaN veya Inf tespit edildi.")

        bag_logits = pool_bag_logits_4class(
            cat_logits,
            [n_patches],
            method=EXPECTED_POOLING,
            lse_tau=LSE_TAU,
        )[0]
        if torch.isnan(bag_logits).any() or torch.isinf(bag_logits).any():
            raise RuntimeError("EXP5 pool edilmiş bag_logits içinde NaN veya Inf tespit edildi.")

        probs_t = torch.softmax(bag_logits, dim=0)
        pred_idx = int(torch.argmax(probs_t).item())
        prediction = CLASS_NAMES[pred_idx]
        confidence = float(probs_t[pred_idx].item())

        probs_dict = {
            cname: round(float(probs_t[i].item()), 6)
            for i, cname in enumerate(CLASS_NAMES)
        }

        return {
            "prediction": prediction,
            "confidence": round(confidence, 6),
            "probs": probs_dict,
            "prob_raw": probs_dict["RAW"],
            "prob_lsb": probs_dict["LSB"],
            "prob_bpcs": probs_dict["BPCS"],
            "prob_pvd": probs_dict["PVD"],
            "bag_logits": [round(float(v), 6) for v in bag_logits.tolist()],
            "n_patches": int(n_patches),
            "image_width": prep["width"],
            "image_height": prep["height"],
            "model_name": self.model_name,
            "srm_mode": self.srm_mode,
            "pooling": EXPECTED_POOLING,
            "lse_tau": LSE_TAU,
            "checkpoint_epoch": self.checkpoint_epoch,
            "image_mode_original": prep["original_mode"],
            "image_format": prep["image_format"],
            "class_names": list(CLASS_NAMES),
        }


_DEFAULT_EXP5_SERVICE: Optional[Exp5InferenceService] = None


def get_exp5_inference_service(
    checkpoint_path: Optional[Union[str, Path]] = None,
    device: Optional[str] = None,
    chunk_size: int = 64,
) -> Exp5InferenceService:
    global _DEFAULT_EXP5_SERVICE
    if _DEFAULT_EXP5_SERVICE is None or checkpoint_path is not None:
        svc = Exp5InferenceService(
            checkpoint_path=checkpoint_path,
            device=device,
            chunk_size=chunk_size,
        )
        if checkpoint_path is None:
            _DEFAULT_EXP5_SERVICE = svc
        return svc
    return _DEFAULT_EXP5_SERVICE


def predict_exp5_image(
    source: Union[str, Path, bytes, Image.Image],
    checkpoint_path: Optional[Union[str, Path]] = None,
    chunk_size: int = 64,
) -> Dict[str, Any]:
    svc = get_exp5_inference_service(checkpoint_path=checkpoint_path, chunk_size=chunk_size)
    return svc.predict(source, chunk_size=chunk_size)
