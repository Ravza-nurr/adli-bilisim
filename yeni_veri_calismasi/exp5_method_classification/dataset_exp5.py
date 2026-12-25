"""
EXP5 – 4 Sınıflı Yöntem Sınıflandırması (RAW / LSB / BPCS / PVD) Veri Yükleyici.

Mevcut dataset_mil_v2.py dosyasını değiştirmeden onun yardımcıları (resolve_data_root,
get_patch_coords, collate_mil_bags) üzerinden 4 sınıflı etiketleme ve
val_select / val_eval holdout ayrımı sağlar. Test kümesine kesinlikle erişmez.
"""

import csv
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image
import torch
from torch.utils.data import Dataset

THIS_DIR = Path(__file__).resolve().parent
EXP2_DIR = THIS_DIR.parent / "exp2_mil_raw_vs_stego"
if EXP2_DIR.is_dir() and str(EXP2_DIR) not in sys.path:
    sys.path.insert(0, str(EXP2_DIR))

from dataset_mil_v2 import (  # noqa: E402
    PATCH_SIZE,
    collate_mil_bags,
    get_patch_coords,
    resolve_data_root,
)

CLASS_NAMES = ["RAW", "LSB", "BPCS", "PVD"]
METHOD_TO_LABEL = {name: idx for idx, name in enumerate(CLASS_NAMES)}
DOMAINS = ["BCC_pokemon", "FC_full_color", "Gray", "SSC_android_icon"]


def load_exp5_train_val_manifest(
    manifest_path: Path,
    data_root: Path,
    patch_mode: str = "stride64_edge",
    min_size: int = PATCH_SIZE,
):
    """
    Yalnızca train+val manifestini (ör. yeni_paket_manifest_train_val.csv) okur.
    4 sınıf: RAW=0, LSB=1, BPCS=2, PVD=3.
    Test satırı veya 'split_manifest' içeren dosya adı varsa kesinlikle reddeder.
    """
    manifest_path = Path(manifest_path)
    data_root = resolve_data_root(Path(data_root))
    assert manifest_path.is_file(), f"Manifest bulunamadı: {manifest_path}"
    assert "split_manifest" not in manifest_path.name.lower(), (
        f"Test satırları içeren ana manifest yerine train+val manifesti kullanılmalıdır: {manifest_path.name}"
    )

    train_records = []
    val_records = []
    filtered_small_rows = {"train": [], "validation": []}

    with manifest_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            sp = row["split"].strip()
            assert sp in ("train", "validation"), f"Yalnızca train/validation desteklenir, bulunan: {sp}"

            role = row["role"].strip()
            method = row["method"].strip()
            bin_label = int(row["label"])

            if role == "raw":
                assert method == "RAW" and bin_label == 0, f"RAW etiket uyuşmazlığı: {row}"
            elif role == "stego":
                assert method in ("LSB", "BPCS", "PVD") and bin_label == 1, f"Stego etiket uyuşmazlığı: {row}"
            else:
                raise ValueError(f"Geçersiz role: {role}")

            label4 = METHOD_TO_LABEL[method]
            w, h = int(row["width"]), int(row["height"])
            if w < min_size or h < min_size:
                filtered_small_rows[sp].append((int(row["raw_id"]), method, row["file_path"], w, h))
                continue

            full_path = data_root / row["file_path"]
            assert full_path.is_file(), f"Görsel dosyası bulunamadı: {full_path}"

            coords = get_patch_coords(w, h, mode=patch_mode, patch_size=min_size)
            rec = {
                "file_path": row["file_path"],
                "full_path": str(full_path),
                "raw_id": int(row["raw_id"]),
                "family_id": row["family_id"],
                "role": role,
                "label": label4,
                "binary_label": bin_label,
                "method": method,
                "payload": row["payload"],
                "domain": row["domain"],
                "stratum": row["stratum"],
                "width": w,
                "height": h,
                "split": sp,
                "patch_mode": patch_mode,
                "patch_coords": coords,
            }
            if sp == "train":
                train_records.append(rec)
            else:
                val_records.append(rec)

    # Veri bütünlüğü ve sızıntı kontrolleri
    train_raw_ids = {r["raw_id"] for r in train_records}
    val_raw_ids = {r["raw_id"] for r in val_records}
    assert train_raw_ids.isdisjoint(val_raw_ids), "HATA: train ve validation arasında raw_id sızıntısı!"

    train_fam_ids = {r["family_id"] for r in train_records}
    val_fam_ids = {r["family_id"] for r in val_records}
    assert train_fam_ids.isdisjoint(val_fam_ids), "HATA: train ve validation arasında family_id sızıntısı!"

    for name, recs in [("train", train_records), ("validation", val_records)]:
        by_id = defaultdict(list)
        for r in recs:
            by_id[r["raw_id"]].append(r)
        for rid, items in by_id.items():
            assert len(items) == 13, f"HATA: {name} içinde raw_id={rid} için {len(items)} dosya var (13 olmalı)!"
            assert len({it["split"] for it in items}) == 1
            coord_sigs = {tuple(c["box"] for c in it["patch_coords"]) for it in items}
            assert len(coord_sigs) == 1, f"HATA: raw_id={rid} içinde RAW/STEGO yama koordinatları uyuşmuyor!"

    return train_records, val_records, filtered_small_rows


def split_validation_select_holdout(
    val_records,
    select_per_domain: int = 12,
    seed: int = 42,
):
    """Validation kümesini family_id ve domain bazında atomik val_select / val_eval olarak böler."""
    rng = random.Random(seed + 1000)

    by_domain_family = defaultdict(lambda: defaultdict(list))
    for r in val_records:
        by_domain_family[r["domain"]][r["family_id"]].append(r)

    select_raw_ids = set()
    eval_raw_ids = set()
    select_family_ids = set()
    eval_family_ids = set()
    domain_split_summary = {}

    for dom in DOMAINS:
        fam_items = list(by_domain_family[dom].items())
        fam_items.sort(key=lambda x: x[0])
        rng.shuffle(fam_items)

        sel_fams = []
        sel_raw_count = 0
        eval_fams = []
        for fam_id, recs in fam_items:
            raw_cnt = len({r["raw_id"] for r in recs})
            if sel_raw_count + raw_cnt <= select_per_domain:
                sel_fams.append((fam_id, recs))
                sel_raw_count += raw_cnt
            else:
                eval_fams.append((fam_id, recs))

        for fam_id, recs in sel_fams:
            select_family_ids.add(fam_id)
            for r in recs:
                select_raw_ids.add(r["raw_id"])

        for fam_id, recs in eval_fams:
            eval_family_ids.add(fam_id)
            for r in recs:
                eval_raw_ids.add(r["raw_id"])

        domain_split_summary[dom] = {
            "val_select_raw_ids": len({r["raw_id"] for _, recs in sel_fams for r in recs}),
            "val_eval_raw_ids": len({r["raw_id"] for _, recs in eval_fams for r in recs}),
            "val_select_images": sum(len(recs) for _, recs in sel_fams),
            "val_eval_images": sum(len(recs) for _, recs in eval_fams),
        }

    assert len(select_raw_ids & eval_raw_ids) == 0, "raw_id leakage between val_select and val_eval!"
    assert len(select_family_ids & eval_family_ids) == 0, "family_id leakage between val_select and val_eval!"

    val_select_recs = [r for r in val_records if r["raw_id"] in select_raw_ids]
    val_eval_recs = [r for r in val_records if r["raw_id"] in eval_raw_ids]
    return val_select_recs, val_eval_recs, domain_split_summary


def summarize_exp5_records(records):
    raw_ids = sorted({r["raw_id"] for r in records})
    family_ids = sorted({r["family_id"] for r in records})
    by_class = {
        cname: sum(1 for r in records if r["label"] == idx)
        for idx, cname in enumerate(CLASS_NAMES)
    }
    return {
        "n_images": len(records),
        "n_raw_ids": len(raw_ids),
        "n_family_ids": len(family_ids),
        "by_class": by_class,
        "by_domain": dict(sorted(Counter(r["domain"] for r in records).items())),
        "by_payload": dict(sorted(Counter(r["payload"] for r in records).items())),
    }


class Exp5BagDataset(Dataset):
    """4 sınıflı (RAW=0, LSB=1, BPCS=2, PVD=3) MIL bag veri seti."""

    def __init__(self, image_records, patch_size: int = PATCH_SIZE, split_name: str = ""):
        assert split_name in ("train", "validation"), f"Geçersiz split_name: {split_name}"
        assert all(r["split"] == split_name for r in image_records), "Karışık split kaydı tespit edildi!"

        self.records = image_records
        self.patch_size = patch_size
        self.labels = np.array([r["label"] for r in image_records], dtype=np.int64)
        self.bag_lengths = np.array([len(r["patch_coords"]) for r in image_records], dtype=np.int64)

        total_patches = int(self.bag_lengths.sum())
        buf = np.empty((total_patches, 3, patch_size, patch_size), dtype=np.uint8)
        self.bag_slices = []

        p_idx = 0
        for r in image_records:
            with Image.open(r["full_path"]) as im:
                if im.mode != "RGB":
                    im = im.convert("RGB")
                w, h = im.size
                assert (w, h) == (r["width"], r["height"]), (
                    f"Boyut uyuşmazlığı {r['file_path']}: disk={w}x{h}, manifest={r['width']}x{r['height']}"
                )
                arr = np.asarray(im, dtype=np.uint8)

            start = p_idx
            for c in r["patch_coords"]:
                x0, y0, x1, y1 = c["box"]
                patch = arr[y0:y1, x0:x1, :]
                assert patch.shape == (patch_size, patch_size, 3), f"Beklenmeyen yama şekli: {patch.shape}"
                buf[p_idx] = np.transpose(patch, (2, 0, 1))
                p_idx += 1
            self.bag_slices.append((start, p_idx))

        assert p_idx == total_patches
        self.patches = torch.from_numpy(buf)

    def __len__(self):
        return len(self.records)

    def __getitem__(self, idx):
        start, end = self.bag_slices[idx]
        bag_patches = self.patches[start:end].float().div_(255.0)
        label = int(self.labels[idx])
        return bag_patches, label
