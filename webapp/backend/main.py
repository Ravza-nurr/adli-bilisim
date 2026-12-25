"""
EXP3-v4 Adli Bilişim Steganaliz FastAPI Sunucusu (webapp/backend/main.py).

Endpoint'ler:
- GET /               : Uygulama adı ve API durumu
- GET /health         : API, EXP3-v4 ve EXP5 model yüklenme durumları
- POST /api/analyze   : Tek görsel (PNG/JPG/JPEG) üzerinde EXP3-v4 RAW/STEGO tahmini
- POST /api/analyze/exp5 : Tek görsel üzerinde EXP5 4 sınıflı (RAW/LSB/BPCS/PVD) tahmini
"""

from contextlib import asynccontextmanager
import io
import os
from pathlib import Path
import sys
import threading
from typing import Optional

import anyio
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, UnidentifiedImageError

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from inference import (  # noqa: E402
    MODEL_NAME,
    ImageValidationError,
    get_inference_service,
    predict_image,
)
from inference_exp5 import (  # noqa: E402
    Exp5ImageValidationError,
    get_exp5_inference_service,
    predict_exp5_image,
)

APP_NAME = "Adli Bilişim Steganaliz API (EXP3-v4 & EXP5)"
APP_VERSION = "1.1.0"
MAX_FILE_SIZE_BYTES = 20 * 1024 * 1024  # 20 MB
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg"}
ALLOWED_PIL_FORMATS = {"PNG", "JPEG"}

_INFERENCE_LOCK = threading.Lock()
_EXP5_INFERENCE_LOCK = threading.Lock()


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.service = None
    app.state.model_error = None
    app.state.exp5_service = None
    app.state.exp5_model_error = None

    try:
        ckpt_override = os.environ.get("EXP3_V4_CHECKPOINT") or None
        app.state.service = get_inference_service(checkpoint_path=ckpt_override)
    except Exception as exc:  # pragma: no cover - test edilen hata yolu
        app.state.model_error = str(exc)

    try:
        exp5_ckpt_override = os.environ.get("EXP5_CHECKPOINT") or None
        app.state.exp5_service = get_exp5_inference_service(checkpoint_path=exp5_ckpt_override)
    except Exception as exc:  # pragma: no cover - bağımsız EXP5 hata yolu
        app.state.exp5_model_error = str(exc)

    yield
    app.state.service = None
    app.state.exp5_service = None


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:5175",
        "http://127.0.0.1:5175",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


def _run_predict_locked(image_bytes: bytes) -> dict:
    with _INFERENCE_LOCK:
        return predict_image(image_bytes)


def _run_exp5_predict_locked(image_bytes: bytes) -> dict:
    with _EXP5_INFERENCE_LOCK:
        return predict_exp5_image(image_bytes)


async def _read_and_validate_upload(file: UploadFile) -> tuple[str, int, bytes]:
    filename = (file.filename or "").strip()
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        await file.close()
        raise HTTPException(
            status_code=415,
            detail="Desteklenmeyen dosya uzantısı. Yalnızca PNG, JPG ve JPEG desteklenir.",
        )

    chunks = []
    total_bytes = 0
    try:
        while True:
            chunk = await file.read(1024 * 1024)
            if not chunk:
                break
            total_bytes += len(chunk)
            if total_bytes > MAX_FILE_SIZE_BYTES:
                raise HTTPException(
                    status_code=413,
                    detail=f"Dosya boyutu sınırı ({MAX_FILE_SIZE_BYTES // (1024 * 1024)} MB) aşıldı.",
                )
            chunks.append(chunk)
    finally:
        await file.close()

    if total_bytes == 0:
        raise HTTPException(status_code=400, detail="Boş dosya yüklenemez.")

    raw_bytes = b"".join(chunks)
    del chunks

    try:
        with Image.open(io.BytesIO(raw_bytes)) as im:
            im_format = (im.format or "").upper()
            im.verify()
        if im_format not in ALLOWED_PIL_FORMATS:
            raise HTTPException(
                status_code=415,
                detail=f"Desteklenmeyen görsel formatı ({im_format or 'bilinmiyor'}). Yalnızca PNG ve JPEG desteklenir.",
            )
    except HTTPException:
        raise
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise HTTPException(
            status_code=400,
            detail="Bozuk veya okunamayan görsel dosyası.",
        ) from exc

    return filename, total_bytes, raw_bytes


@app.get("/")
def root():
    return {
        "app": APP_NAME,
        "version": APP_VERSION,
        "status": "running",
    }


@app.get("/health")
def health(request: Request):
    svc = getattr(request.app.state, "service", None)
    err: Optional[str] = getattr(request.app.state, "model_error", None)
    exp5_svc = getattr(request.app.state, "exp5_service", None)
    exp5_err: Optional[str] = getattr(request.app.state, "exp5_model_error", None)

    exp5_info = (
        {
            "model_loaded": False,
            "model_name": "EXP5 Exp5SRMStegNet (groups3, norm_lse)",
            "checkpoint_epoch": None,
            "checkpoint_path": None,
            "device": None,
            "error": exp5_err or "EXP5 modeli henüz yüklenmedi.",
        }
        if exp5_svc is None
        else {
            "model_loaded": True,
            "model_name": exp5_svc.model_name,
            "checkpoint_epoch": exp5_svc.checkpoint_epoch,
            "checkpoint_path": str(exp5_svc.checkpoint_path),
            "device": str(exp5_svc.device),
            "error": None,
        }
    )

    if svc is None:
        return {
            "status": "degraded",
            "model_loaded": False,
            "model_name": MODEL_NAME,
            "checkpoint_epoch": None,
            "checkpoint_path": None,
            "device": None,
            "error": err or "Model henüz yüklenmedi.",
            "exp5": exp5_info,
        }
    return {
        "status": "ok",
        "model_loaded": True,
        "model_name": MODEL_NAME,
        "checkpoint_epoch": svc.checkpoint_epoch,
        "checkpoint_path": str(svc.checkpoint_path),
        "device": str(svc.device),
        "error": None,
        "exp5": exp5_info,
    }


@app.post("/api/analyze")
async def analyze_image(request: Request, file: UploadFile = File(...)):
    svc = getattr(request.app.state, "service", None)
    if svc is None:
        err = getattr(request.app.state, "model_error", None) or "Model yüklenemedi."
        raise HTTPException(status_code=503, detail=f"Model hazır değil: {err}")

    filename, total_bytes, raw_bytes = await _read_and_validate_upload(file)

    try:
        result = await anyio.to_thread.run_sync(_run_predict_locked, raw_bytes)
    except ImageValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Inference hatası: {exc}") from exc
    finally:
        del raw_bytes

    result["filename"] = filename
    result["file_size_bytes"] = total_bytes
    return result


@app.post("/api/analyze/exp5")
async def analyze_image_exp5(request: Request, file: UploadFile = File(...)):
    exp5_svc = getattr(request.app.state, "exp5_service", None)
    if exp5_svc is None:
        err = getattr(request.app.state, "exp5_model_error", None) or "EXP5 modeli yüklenemedi."
        raise HTTPException(status_code=503, detail=f"EXP5 modeli hazır değil: {err}")

    filename, total_bytes, raw_bytes = await _read_and_validate_upload(file)

    try:
        result = await anyio.to_thread.run_sync(_run_exp5_predict_locked, raw_bytes)
    except Exp5ImageValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"EXP5 inference hatası: {exc}") from exc
    finally:
        del raw_bytes

    result["filename"] = filename
    result["file_size_bytes"] = total_bytes
    return result
