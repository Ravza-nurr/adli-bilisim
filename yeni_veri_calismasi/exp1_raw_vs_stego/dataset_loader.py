"""
Yeni Yazar Veri Paketi - Deney 1 (RAW vs STEGO) Veri Yükleyicisi
- Veri bölümlerini yalnızca yeni_paket_split_manifest.csv üzerinden okur.
- Yalnızca 'train' ve 'validation' bölümlerini yükler; 'test' satırlarına ve dosyalarına kesinlikle erişmez.
- En-boy oranını koruyarak yeniden boyutlandırma ve gerekirse sıfır padding (letterbox) uygular.
"""

import csv
import collections
from pathlib import Path
import numpy as np
import torch
from torch.utils.data import Dataset
from PIL import Image

DATA_ROOT = Path(r"C:\Users\ravza\Desktop\Mendeley_Yeni_Verı_Paketi")
MANIFEST_PATH = Path(r"c:\Users\ravza\Downloads\DATASET_SPLIT-20260302T083826Z-1-001\DATASET_SPLIT\yeni_paket_split_manifest.csv")


def letterbox_resize_rgb(img: Image.Image, target_size: int = 128) -> Image.Image:
    """En-boy oranını koruyarak görseli target_size x target_size boyutuna getirir (gerektiğinde padding ekler)."""
    assert img.mode == "RGB", f"Beklenen renk modu RGB, alınan: {img.mode}"
    w, h = img.size
    if w == target_size and h == target_size:
        return img
    scale = min(target_size / w, target_size / h)
    new_w = max(1, int(round(w * scale)))
    new_h = max(1, int(round(h * scale)))
    resized = img.resize((new_w, new_h), Image.Resampling.BILINEAR)
    if new_w == target_size and new_h == target_size:
        return resized
    canvas = Image.new("RGB", (target_size, target_size), (0, 0, 0))
    pad_x = (target_size - new_w) // 2
    pad_y = (target_size - new_h) // 2
    canvas.paste(resized, (pad_x, pad_y))
    return canvas


def load_train_val_manifest(
    manifest_path: Path = MANIFEST_PATH,
    data_root: Path = DATA_ROOT,
):
    """
    Manifestten yalnızca train ve validation kayıtlarını yükler ve sızıntı/bütünlük kontrollerini çalıştırır.
    test kayıtları okunur okunmaz elenir ve dosya sistemine kesinlikle dokunulmaz.
    """
    assert manifest_path.is_file(), f"Manifest bulunamadı: {manifest_path}"
    assert data_root.is_dir(), f"Veri klasörü bulunamadı: {data_root}"

    train_records = []
    val_records = []

    with manifest_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            sp = row["split"].strip()
            if sp == "test":
                # Test verisine kesinlikle erişilmez
                continue
            assert sp in ("train", "validation"), f"Beklenmeyen split değeri: {sp}"

            role = row["role"].strip()
            label = int(row["label"])
            if role == "raw":
                assert label == 0 and row["method"] == "RAW", f"RAW etiket uyuşmazlığı: {row}"
            elif role == "stego":
                assert label == 1 and row["method"] in ("LSB", "PVD", "BPCS"), f"Stego etiket uyuşmazlığı: {row}"
            else:
                raise ValueError(f"Geçersiz role: {role}")

            full_path = data_root / row["file_path"]
            assert full_path.is_file(), f"Görsel dosyası bulunamadı: {full_path}"

            rec = {
                "file_path": row["file_path"],
                "full_path": str(full_path),
                "raw_id": int(row["raw_id"]),
                "family_id": row["family_id"],
                "role": role,
                "label": label,
                "method": row["method"],
                "payload": row["payload"],
                "domain": row["domain"],
                "stratum": row["stratum"],
                "width": int(row["width"]),
                "height": int(row["height"]),
                "split": sp,
            }
            if sp == "train":
                train_records.append(rec)
            else:
                val_records.append(rec)

    # Sızıntı ve grup bütünlüğü doğrulamaları
    train_raw_ids = set(r["raw_id"] for r in train_records)
    val_raw_ids = set(r["raw_id"] for r in val_records)
    assert train_raw_ids.isdisjoint(val_raw_ids), "HATA: train ve validation arasında raw_id sızıntısı!"

    train_fam_ids = set(r["family_id"] for r in train_records)
    val_fam_ids = set(r["family_id"] for r in val_records)
    assert train_fam_ids.isdisjoint(val_fam_ids), "HATA: train ve validation arasında family_id sızıntısı!"

    for name, recs in [("train", train_records), ("validation", val_records)]:
        by_id = collections.Counter(r["raw_id"] for r in recs)
        assert all(cnt == 13 for cnt in by_id.values()), f"HATA: {name} içinde 13 dosyası tam olmayan raw_id var!"

    return train_records, val_records


class ManifestStegoDataset(Dataset):
    """
    train veya validation kayıtlarını bellekte letterbox (en-boy korumalı + padding) uint8 tensör olarak tutar.
    Yalnızca belirtilen split kayıtlarını açar.
    """

    def __init__(self, records, target_size: int = 128, split_name: str = ""):
        assert split_name in ("train", "validation"), f"Geçersiz split_name: {split_name}"
        assert all(r["split"] == split_name for r in records), "Karışık split kaydı tespit edildi!"
        self.records = records
        self.target_size = target_size
        self.labels = np.array([r["label"] for r in records], dtype=np.int64)

        n = len(records)
        buf = np.empty((n, 3, target_size, target_size), dtype=np.uint8)
        for i, r in enumerate(records):
            with Image.open(r["full_path"]) as im:
                lb = letterbox_resize_rgb(im, target_size=target_size)
                arr = np.asarray(lb, dtype=np.uint8)  # (H, W, 3)
            buf[i] = np.transpose(arr, (2, 0, 1))
        self.images = torch.from_numpy(buf)

    def __len__(self):
        return len(self.records)

    def __getitem__(self, idx):
        x = self.images[idx].float().div_(255.0)
        y = int(self.labels[idx])
        return x, y


if __name__ == "__main__":
    train_recs, val_recs = load_train_val_manifest()
    print("=== VERI YOLU VE ETIKET KONTROLU ===")
    for name, recs in [("train", train_recs), ("validation", val_recs)]:
        c_lbl = collections.Counter(r["label"] for r in recs)
        c_dom = collections.Counter(r["domain"] for r in recs)
        c_mth = collections.Counter(r["method"] for r in recs)
        print(f"{name:10s}: total={len(recs)} | labels(0=RAW,1=STEGO)={dict(c_lbl)} | domains={dict(c_dom)} | methods={dict(c_mth)}")
    print("Test verisine erisim: YOK (0 test dosyasi islendi).")
