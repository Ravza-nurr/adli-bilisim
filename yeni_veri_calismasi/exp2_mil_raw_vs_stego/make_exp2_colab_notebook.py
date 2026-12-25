"""
exp2_mil_raw_vs_stego_colab.ipynb dosyasını (Görüntü Seviyesinde MIL + Max Pooling) sıfır çıktıyla üretir.
"""

import json
from pathlib import Path

OUT_NB = Path(__file__).resolve().parent / "exp2_mil_raw_vs_stego_colab.ipynb"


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
        "# YZM365 – Deney 2: Görüntü Seviyesinde MIL (`MiniStegNet`, `64×64` Yamalar, Max Pooling)",
        "",
        "**Amaç:** Deney 1'deki yama düzeyindeki etiket gürültüsünü (`%70,61` değişmeyen stego yama) gidermek için yalnızca eğitim/birleştirme yaklaşımını **Multiple Instance Learning (MIL)** olarak günceller (`MiniStegNet` mimarisi ve `seed=42` korunur, SRM/high-pass filtre henüz eklenmez).",
        "",
        "**MIL Akışı:**",
        "- Her görsel bir **bag**'dir (`64×64` → `1` yama; `>64×64` → `9` deterministik yama). RAW ve 12 STEGO karşılıkları aynı koordinatları kullanır.",
        "- Yamaların tamamından `MiniStegNet` ile yama logitleri (`z_0, z_1`) çıkarılır, ardından görüntü seviyesinde **MIL Max Pooling** uygulanır: $s_{\\text{bag}} = \\max_{k=1..K_i}(z_{k,1} - z_{k,0})$.",
        "- Kayıp (`BCEWithLogitsLoss`) her yamaya ayrı ayrı değil, yalnızca birleştirilmiş tek görüntü/bag skoruna uygulanır.",
        "- `WeightedRandomSampler` doğrudan görüntü/bag seviyesinde `RAW:STEGO = 1:12` dengesizliğini dengeler (`validation` dağılımı `144 / 1.728` korunur).",
        "- `1` yamalı (`64×64`) vs `9` yamalı (`>64×64`) görsellerde `max` pooling kaynaklı yanlılık ayrıca raporlanır.",
        "",
        "> **KRİTİK KURAL:** Test verisine kesinlikle erişilmez. Deney 1 ve H1–H3 çıktılarına dokunulmaz.",
    ]),
    md_cell(["## 1. GPU Kontrolü"]),
    code_cell([
        "import subprocess, torch",
        "print('PyTorch:', torch.__version__, '| CUDA:', torch.cuda.is_available())",
        "if torch.cuda.is_available():",
        "    props = torch.cuda.get_device_properties(0)",
        "    print('GPU:', torch.cuda.get_device_name(0), f'| VRAM: {props.total_memory/1e9:.2f} GB')",
        "else:",
        "    raise RuntimeError('GPU aktif değil! Runtime -> Change runtime type -> GPU seçin.')",
        "print(subprocess.check_output(['nvidia-smi'], text=True))",
    ]),
    md_cell([
        "## 2. Google Drive Bağlantısı ve Dosya Yolları",
        "Drive'da `MyDrive/YZM365_YENI_VERI_EXP1/` içindeki mevcut `Mendeley_Yeni_Verı_Paketi.zip` ve `yeni_paket_manifest_train_val.csv` aynen kullanılır; Deney 2 kodları (`dataset_mil_loader.py`, `train_exp2_mil.py`, `exp2_mil_raw_vs_stego_colab.ipynb`) ayrı `MyDrive/YZM365_YENI_VERI_EXP2/` (veya aynı klasördeki `outputs_exp2_mil_gpu/` ayrı çıktı dizini) ile çalışır.",
    ]),
    code_cell([
        "import sys, zipfile",
        "from pathlib import Path",
        "from google.colab import drive",
        "",
        "drive.mount('/content/drive')",
        "",
        "DRIVE_DATA_DIR = Path('/content/drive/MyDrive/YZM365_YENI_VERI_EXP1')",
        "DRIVE_EXP2_DIR = Path('/content/drive/MyDrive/YZM365_YENI_VERI_EXP2')",
        "if not DRIVE_EXP2_DIR.is_dir():",
        "    DRIVE_EXP2_DIR = DRIVE_DATA_DIR",
        "",
        "if str(DRIVE_EXP2_DIR) not in sys.path:",
        "    sys.path.insert(0, str(DRIVE_EXP2_DIR))",
        "",
        "MANIFEST_PATH = next(p for p in [DRIVE_EXP2_DIR / 'yeni_paket_manifest_train_val.csv', DRIVE_DATA_DIR / 'yeni_paket_manifest_train_val.csv'] if p.is_file())",
        "",
        "LOCAL_DATA_DIR = Path('/content/dataset_local')",
        "zip_found = next((p for p in [DRIVE_DATA_DIR / 'Mendeley_Yeni_Verı_Paketi.zip', DRIVE_DATA_DIR / 'Mendeley_Yeni_Veri_Paketi.zip', DRIVE_EXP2_DIR / 'Mendeley_Yeni_Verı_Paketi.zip'] if p.is_file()), None)",
        "folder_found = next((p for p in [DRIVE_DATA_DIR / 'Mendeley_Yeni_Verı_Paketi', DRIVE_DATA_DIR / 'Mendeley_Yeni_Veri_Paketi'] if p.is_dir()), None)",
        "",
        "if zip_found is not None:",
        "    if not (LOCAL_DATA_DIR.is_dir() and any(LOCAL_DATA_DIR.iterdir())):",
        "        LOCAL_DATA_DIR.mkdir(parents=True, exist_ok=True)",
        "        with zipfile.ZipFile(zip_found, 'r') as zf:",
        "            zf.extractall(LOCAL_DATA_DIR)",
        "    DATA_ROOT_CANDIDATE = LOCAL_DATA_DIR",
        "elif folder_found is not None:",
        "    DATA_ROOT_CANDIDATE = folder_found",
        "else:",
        "    raise FileNotFoundError('Mendeley_Yeni_Verı_Paketi.zip veya klasörü bulunamadı!')",
        "",
        "OUT_SMOKE = DRIVE_EXP2_DIR / 'outputs_exp2_mil_smoke'",
        "OUT_FULL = DRIVE_EXP2_DIR / 'outputs_exp2_mil_gpu'",
        "print('Code dir:', DRIVE_EXP2_DIR)",
        "print('Manifest:', MANIFEST_PATH)",
        "print('Full output dir (Exp 1 ile karışmaz):', OUT_FULL)",
    ]),
    md_cell(["## 3. MIL Bag Yapısı ve Test İzolasyonu Doğrulaması"]),
    code_cell([
        "import collections",
        "from dataset_mil_loader import load_train_val_manifest, resolve_data_root, PATCH_SIZE",
        "",
        "DATA_ROOT = resolve_data_root(DATA_ROOT_CANDIDATE)",
        "train_recs, val_recs, skipped_test, filtered_small = load_train_val_manifest(MANIFEST_PATH, DATA_ROOT, min_size=PATCH_SIZE)",
        "print(f'Atlanan test satırı: {skipped_test} | <64px filtrelenen: train={len(filtered_small[\"train\"])}, val={len(filtered_small[\"validation\"])}')",
        "for name, recs in [('train', train_recs), ('validation', val_recs)]:",
        "    lbl_c = collections.Counter(r['label'] for r in recs)",
        "    bag_c = collections.Counter(len(r['patch_coords']) for r in recs)",
        "    print(f'{name:10s}: bags={len(recs)} | bag_sizes={dict(bag_c)} | labels={dict(lbl_c)}')",
    ]),
    md_cell(["## 4. MIL Smoke Test (2 Epoch)"]),
    code_cell([
        "from train_exp2_mil import run_mil_experiment",
        "",
        "smoke_metrics = run_mil_experiment(",
        "    manifest_path=MANIFEST_PATH,",
        "    data_root=DATA_ROOT,",
        "    out_dir=OUT_SMOKE,",
        "    seed=42,",
        "    patch_size=64,",
        "    batch_size=32,",
        "    max_epochs=2,",
        "    smoke_test=True,",
        "    require_gpu=True,",
        ")",
        "print('Smoke test Macro F1:', round(smoke_metrics['best_validation']['macro_f1'], 4))",
    ]),
    md_cell(["## 5. Tam Eğitim – Deney 2 (Görüntü Seviyesinde MIL Max-Pooling, `seed=42`)"]),
    code_cell([
        "from train_exp2_mil import run_mil_experiment",
        "",
        "full_metrics = run_mil_experiment(",
        "    manifest_path=MANIFEST_PATH,",
        "    data_root=DATA_ROOT,",
        "    out_dir=OUT_FULL,",
        "    seed=42,",
        "    patch_size=64,",
        "    batch_size=32,",
        "    sampler_num_bags=4032,",
        "    max_epochs=20,",
        "    patience=6,",
        "    lr=1e-3,",
        "    smoke_test=False,",
        "    require_gpu=True,",
        ")",
        "print('Tam eğitim süresi (sn):', full_metrics['total_training_seconds'], '| En iyi epoch:', full_metrics['best_epoch'])",
    ]),
    md_cell(["## 6. Sonuçlar, `1 vs 9` Yama Yanlılığı ve Grafikler"]),
    code_cell([
        "import json",
        "from IPython.display import display, Image as IPyImage",
        "",
        "m = json.loads((OUT_FULL / 'metrics.json').read_text(encoding='utf-8'))",
        "bv = m['best_validation']",
        "print(f\"Accuracy: {bv['accuracy']:.4f} | Macro P/R/F1: {bv['macro_precision']:.4f} / {bv['macro_recall']:.4f} / {bv['macro_f1']:.4f}\")",
        "print('Sınıf bazında:', bv['per_class'])",
        "print('Confusion Matrix:', bv['confusion_matrix'])",
        "print('1 vs 9 yama yanlılık kontrolü:', m['validation_by_bag_size_bias_check'])",
        "print('Tahmin dağılımı:', m['prediction_distribution'])",
        "print('Domain kırılımı:', m['validation_by_domain'])",
        "print('Method kırılımı:', m['validation_by_method'])",
        "display(IPyImage(filename=str(OUT_FULL / 'loss_accuracy_curves.png')))",
        "display(IPyImage(filename=str(OUT_FULL / 'confusion_matrix.png')))",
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
print("Wrote MIL Colab notebook:", OUT_NB)
