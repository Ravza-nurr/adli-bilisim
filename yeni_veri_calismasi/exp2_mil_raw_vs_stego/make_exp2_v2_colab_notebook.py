"""
exp2_mil_v2_colab.ipynb dosyasını (det9 / stride64 / stride64_edge ve max / top1 / top2 / norm_lse karşılaştırmalı) sıfır çıktıyla üretir.
"""

import json
from pathlib import Path

OUT_NB = Path(__file__).resolve().parent / "exp2_mil_v2_colab.ipynb"


def md_cell(source_lines):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in source_lines[:-1]] + [source_lines[-1]],
    }


def code_cell(source_lines):
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in source_lines[:-1]] + [source_lines[-1]],
    }


cells = [
    md_cell([
        "# YZM365 – Deney 2 (Aşama 2): Yoğun Yama & Çoklu MIL Pooling Karşılaştırması",
        "",
        "**Kapsam:**",
        "- Yama Modları: `det9`, `stride64`, `stride64_edge` (train ve validation aynı koordinat mantığını kullanır)",
        "- Aynı model çıktıları üzerinde karşılaştırılan pooling yöntemleri: `max`, `top1`, `top2`, `norm_lse`",
        "- Seçim ölçütü: `0.5 * Balanced Accuracy + 0.5 * ROC-AUC` (yalnızca Accuracy veya Macro F1 kullanılmaz)",
        "- Kaydedilen ek metrikler: `ROC-AUC`, `Balanced Accuracy`, `RAW Recall`, `STEGO Recall`, `pred_stego_rate` ve `K=1` vs `K>1` bag boyutu yanlılığı",
        "- Mimari: `MiniStegNet` (`seed=42`, henüz SRM/high-pass filtre eklenmemiştir)",
        "",
        "> **KRİTİK KURAL:** Test manifesti ve test görsellerine kesinlikle erişilmez. Yalnızca `yeni_paket_manifest_train_val.csv` kullanılır.",
    ]),
    md_cell(["## 1. GPU Kontrolü"]),
    code_cell([
        "import subprocess, torch",
        "print('PyTorch:', torch.__version__, '| CUDA:', torch.cuda.is_available())",
        "if torch.cuda.is_available():",
        "    props = torch.cuda.get_device_properties(0)",
        "    print('GPU:', torch.cuda.get_device_name(0), f'| VRAM: {props.total_memory/1e9:.2f} GB')",
        "else:",
        "    raise RuntimeError('GPU aktif değil!')",
        "print(subprocess.check_output(['nvidia-smi'], text=True))",
    ]),
    md_cell(["## 2. Google Drive Bağlantısı ve Konfigürasyon"]),
    code_cell([
        "import sys, zipfile",
        "from pathlib import Path",
        "from google.colab import drive",
        "",
        "drive.mount('/content/drive')",
        "DRIVE_DATA_DIR = Path('/content/drive/MyDrive/YZM365_YENI_VERI_EXP1')",
        "DRIVE_EXP2_DIR = Path('/content/drive/MyDrive/YZM365_YENI_VERI_EXP2')",
        "if not DRIVE_EXP2_DIR.is_dir():",
        "    DRIVE_EXP2_DIR = DRIVE_DATA_DIR",
        "if str(DRIVE_EXP2_DIR) not in sys.path:",
        "    sys.path.insert(0, str(DRIVE_EXP2_DIR))",
        "",
        "MANIFEST_PATH = next(p for p in [DRIVE_EXP2_DIR / 'yeni_paket_manifest_train_val.csv', DRIVE_DATA_DIR / 'yeni_paket_manifest_train_val.csv'] if p.is_file())",
        "LOCAL_DATA_DIR = Path('/content/dataset_local')",
        "zip_found = next((p for p in [DRIVE_DATA_DIR / 'Mendeley_Yeni_Verı_Paketi.zip', DRIVE_DATA_DIR / 'Mendeley_Yeni_Veri_Paketi.zip'] if p.is_file()), None)",
        "if zip_found is not None:",
        "    if not (LOCAL_DATA_DIR.is_dir() and any(LOCAL_DATA_DIR.iterdir())):",
        "        LOCAL_DATA_DIR.mkdir(parents=True, exist_ok=True)",
        "        with zipfile.ZipFile(zip_found, 'r') as zf:",
        "            zf.extractall(LOCAL_DATA_DIR)",
        "    DATA_ROOT_CANDIDATE = LOCAL_DATA_DIR",
        "else:",
        "    DATA_ROOT_CANDIDATE = next(p for p in [DRIVE_DATA_DIR / 'Mendeley_Yeni_Verı_Paketi', DRIVE_DATA_DIR / 'Mendeley_Yeni_Veri_Paketi'] if p.is_dir())",
        "",
        "PATCH_MODE = 'stride64_edge'   # 'det9' | 'stride64' | 'stride64_edge'",
        "TRAIN_POOLING = 'max'          # 'max' | 'top1' | 'top2' | 'norm_lse'",
        "OUT_SMOKE = DRIVE_EXP2_DIR / f'outputs_v2_smoke_{PATCH_MODE}_{TRAIN_POOLING}'",
        "OUT_FULL = DRIVE_EXP2_DIR / f'outputs_v2_full_{PATCH_MODE}_{TRAIN_POOLING}'",
        "print('PATCH_MODE:', PATCH_MODE, '| TRAIN_POOLING:', TRAIN_POOLING, '| OUT_FULL:', OUT_FULL)",
    ]),
    md_cell(["## 3. Veri Bütünlüğü ve Yama Görünürlüğü Denetimi"]),
    code_cell([
        "from dataset_mil_v2 import load_train_val_manifest, resolve_data_root, audit_patch_visibility",
        "DATA_ROOT = resolve_data_root(DATA_ROOT_CANDIDATE)",
        "train_recs, val_recs, fsmall = load_train_val_manifest(MANIFEST_PATH, DATA_ROOT, patch_mode=PATCH_MODE)",
        "print(f'Train imgs: {len(train_recs)} | Val imgs: {len(val_recs)} | Filtered <64px: {len(fsmall[\"train\"])}')",
        "vis_val = audit_patch_visibility(val_recs)",
        "print('Validation yama görünürlüğü (by_method):', vis_val['by_method'])",
    ]),
    md_cell(["## 4. Smoke Test (2 Epoch)"]),
    code_cell([
        "from train_exp2_mil_v2 import run_mil_v2_experiment",
        "smoke_m = run_mil_v2_experiment(",
        "    manifest_path=MANIFEST_PATH, data_root=DATA_ROOT, out_dir=OUT_SMOKE,",
        "    patch_mode=PATCH_MODE, train_pooling=TRAIN_POOLING, seed=42, batch_size=16,",
        "    smoke_test=True, require_gpu=True, run_visibility_audit=True,",
        ")",
        "print('Smoke test pooling karşılaştırması:')",
        "for pm, vals in smoke_m['pooling_comparison_same_outputs'].items():",
        "    print(f\"  {pm:9s}: bacc={vals['balanced_accuracy']:.4f} auc={vals['roc_auc']} f1={vals['macro_f1']:.4f} pred_stego%={100*vals['pred_stego_rate']:.1f}%\")",
    ]),
    md_cell(["## 5. Tam Eğitim Hücresi (Onay Sonrası Çalıştırılır)"]),
    code_cell([
        "RUN_FULL_TRAINING = False  # Tam eğitimi başlatmak için True yapın",
        "if RUN_FULL_TRAINING:",
        "    from train_exp2_mil_v2 import run_mil_v2_experiment",
        "    full_m = run_mil_v2_experiment(",
        "        manifest_path=MANIFEST_PATH, data_root=DATA_ROOT, out_dir=OUT_FULL,",
        "        patch_mode=PATCH_MODE, train_pooling=TRAIN_POOLING, seed=42, batch_size=16,",
        "        sampler_num_bags=4032, max_epochs=20, patience=6, lr=1e-3,",
        "        smoke_test=False, require_gpu=True, run_visibility_audit=True,",
        "    )",
        "    print('Tam eğitim tamamlandı:', full_m['total_training_seconds'], 'sn')",
        "else:",
        "    print('RUN_FULL_TRAINING=False olduğu için tam eğitim başlatılmadı.')",
    ]),
]

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.10.0"},
        "accelerator": "GPU",
    },
    "cells": cells,
}

OUT_NB.write_text(json.dumps(nb, indent=2, ensure_ascii=False), encoding="utf-8")
print("Wrote:", OUT_NB)
