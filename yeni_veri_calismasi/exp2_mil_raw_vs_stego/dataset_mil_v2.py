"""
Deney 2 (Aşama 2) – Genişletilmiş MIL Veri Yükleyicisi (dataset_mil_v2.py)
- Yalnızca train+val manifestini (yeni_paket_manifest_train_val.csv) okur; test manifestini ve test görsellerini okumaz.
- Üç deterministik 64x64 yama çıkarım modunu destekler (train ve validation için birebir aynı koordinat mantığı):
  1. 'det9'          : 64x64 -> 1 yama; >64x64 -> 3x3 = 9 deterministik yama
  2. 'stride64'      : sıkı stride=64 ızgara (range(0, dim - 64 + 1, 64))
  3. 'stride64_edge' : kenar hizalı stride=64 ızgara (sağ/alt kenarı kapsamak için son konumu dim - 64'e sabitler)
- Aynı raw_id ailesindeki RAW ve 12 STEGO varyantının aynı split'te ve aynı koordinatlarda olduğunu doğrular.
- İsteğe bağlı salt-okunur yama görünürlüğü denetimi (audit_patch_visibility) sunar.
"""

import csv
import collections
from pathlib import Path
import numpy as np
import torch
from torch.utils.data import Dataset
from PIL import Image

PATCH_SIZE = 64
VALID_PATCH_MODES = ("det9", "stride64", "stride64_edge")

POS_NAMES_3X3 = [
    "top_left", "top_center", "top_right",
    "mid_left", "center", "mid_right",
    "bottom_left", "bottom_center", "bottom_right",
]


def get_patch_coords(w: int, h: int, mode: str = "det9", patch_size: int = PATCH_SIZE):
    """
    Görsel boyutuna (w, h) ve seçilen moda göre deterministik 64x64 yama koordinatlarını döndürür.
    Eğitim ve doğrulama aynı fonksiyonu kullanır; aynı boyuttaki RAW ve 12 STEGO için birebir özdeştir.
    """
    assert mode in VALID_PATCH_MODES, f"Geçersiz patch_mode: {mode}. Seçenekler: {VALID_PATCH_MODES}"
    assert w >= patch_size and h >= patch_size, f"Görsel ({w}x{h}) {patch_size}x{patch_size} yamadan küçük!"

    if w == patch_size and h == patch_size:
        return [{"pos_name": "full_64", "x": 0, "y": 0, "box": (0, 0, patch_size, patch_size)}]

    if mode == "det9":
        xs = [0, (w - patch_size) // 2, w - patch_size] if w > patch_size else [0]
        ys = [0, (h - patch_size) // 2, h - patch_size] if h > patch_size else [0]
        coords = []
        if len(xs) == 3 and len(ys) == 3:
            idx = 0
            for y in ys:
                for x in xs:
                    coords.append({
                        "pos_name": POS_NAMES_3X3[idx],
                        "x": int(x),
                        "y": int(y),
                        "box": (int(x), int(y), int(x + patch_size), int(y + patch_size)),
                    })
                    idx += 1
        else:
            for yi, y in enumerate(ys):
                for xi, x in enumerate(xs):
                    coords.append({
                        "pos_name": f"grid_{yi}_{xi}",
                        "x": int(x),
                        "y": int(y),
                        "box": (int(x), int(y), int(x + patch_size), int(y + patch_size)),
                    })
        return coords

    # stride64 veya stride64_edge
    xs = list(range(0, w - patch_size + 1, patch_size))
    ys = list(range(0, h - patch_size + 1, patch_size))
    if mode == "stride64_edge":
        if xs[-1] != w - patch_size:
            xs.append(w - patch_size)
        if ys[-1] != h - patch_size:
            ys.append(h - patch_size)

    coords = []
    for yi, y in enumerate(ys):
        for xi, x in enumerate(xs):
            coords.append({
                "pos_name": f"s64_r{yi}_c{xi}",
                "x": int(x),
                "y": int(y),
                "box": (int(x), int(y), int(x + patch_size), int(y + patch_size)),
            })
    return coords


def resolve_data_root(candidate_root: Path) -> Path:
    candidate_root = Path(candidate_root)
    if (candidate_root / "raw").is_dir() and (candidate_root / "stegano").is_dir():
        return candidate_root
    if candidate_root.is_dir():
        for sub in sorted(candidate_root.iterdir()):
            if sub.is_dir() and (sub / "raw").is_dir() and (sub / "stegano").is_dir():
                return sub
    raise FileNotFoundError(f"Veri seti kök dizini (raw/ ve stegano/ içeren) bulunamadı: {candidate_root}")


def load_train_val_manifest(
    manifest_path: Path,
    data_root: Path,
    patch_mode: str = "det9",
    min_size: int = PATCH_SIZE,
):
    """
    Yalnızca train+val manifestini (ör. yeni_paket_manifest_train_val.csv) okur.
    Manifest içinde 'test' satırı varsa güvenlik ihlali olarak reddeder; test manifestini okumaz.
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
            label = int(row["label"])
            if role == "raw":
                assert label == 0 and row["method"] == "RAW", f"RAW etiket uyuşmazlığı: {row}"
            elif role == "stego":
                assert label == 1 and row["method"] in ("LSB", "PVD", "BPCS"), f"Stego etiket uyuşmazlığı: {row}"
            else:
                raise ValueError(f"Geçersiz role: {role}")

            w, h = int(row["width"]), int(row["height"])
            if w < min_size or h < min_size:
                filtered_small_rows[sp].append((int(row["raw_id"]), row["file_path"], w, h))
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
                "label": label,
                "method": row["method"],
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
    train_raw_ids = set(r["raw_id"] for r in train_records)
    val_raw_ids = set(r["raw_id"] for r in val_records)
    assert train_raw_ids.isdisjoint(val_raw_ids), "HATA: train ve validation arasında raw_id sızıntısı!"

    train_fam_ids = set(r["family_id"] for r in train_records)
    val_fam_ids = set(r["family_id"] for r in val_records)
    assert train_fam_ids.isdisjoint(val_fam_ids), "HATA: train ve validation arasında family_id sızıntısı!"

    for name, recs in [("train", train_records), ("validation", val_records)]:
        by_id = collections.defaultdict(list)
        for r in recs:
            by_id[r["raw_id"]].append(r)
        for rid, items in by_id.items():
            assert len(items) == 13, f"HATA: {name} içinde raw_id={rid} için {len(items)} dosya var (13 olmalı)!"
            assert len(set(it["split"] for it in items)) == 1
            coord_sigs = set(tuple(c["box"] for c in it["patch_coords"]) for it in items)
            assert len(coord_sigs) == 1, f"HATA: raw_id={rid} içinde RAW/STEGO yama koordinatları uyuşmuyor!"

    return train_records, val_records, filtered_small_rows


def audit_patch_visibility(records):
    """
    Verilen kayıtlardaki (train/validation) her STEGO görselinde, seçilen yama koordinatları içinde
    karşılık gelen RAW görseline kıyasla en az 1 piksel değişikliği bulunup bulunmadığını denetler.
    Yöntem, payload ve kaynak grubu bazında özet döndürür.
    """
    raw_by_id = {}
    stego_by_id = collections.defaultdict(list)
    for r in records:
        if r["role"] == "raw":
            raw_by_id[r["raw_id"]] = r
        else:
            stego_by_id[r["raw_id"]].append(r)

    def _blank():
        return {"total": 0, "visible": 0, "invisible_zero_diff": 0}

    by_method = collections.defaultdict(_blank)
    by_method_payload = collections.defaultdict(_blank)
    by_method_domain = collections.defaultdict(_blank)

    for rid, raw_r in sorted(raw_by_id.items()):
        with Image.open(raw_r["full_path"]) as im:
            if im.mode != "RGB":
                im = im.convert("RGB")
            raw_arr = np.asarray(im, dtype=np.uint8)

        coords = raw_r["patch_coords"]
        for st in stego_by_id[rid]:
            with Image.open(st["full_path"]) as im:
                if im.mode != "RGB":
                    im = im.convert("RGB")
                st_arr = np.asarray(im, dtype=np.uint8)

            has_change = False
            for c in coords:
                x0, y0, x1, y1 = c["box"]
                if not np.array_equal(raw_arr[y0:y1, x0:x1, :], st_arr[y0:y1, x0:x1, :]):
                    has_change = True
                    break

            for d_map, key in [
                (by_method, st["method"]),
                (by_method_payload, f"{st['method']}|{st['payload']}"),
                (by_method_domain, f"{st['method']}|{st['domain']}"),
            ]:
                d_map[key]["total"] += 1
                if has_change:
                    d_map[key]["visible"] += 1
                else:
                    d_map[key]["invisible_zero_diff"] += 1

    def _finalize(d_map):
        out = {}
        for k, v in sorted(d_map.items()):
            tot = v["total"]
            out[k] = {
                **v,
                "visible_pct": round(100.0 * v["visible"] / tot, 2) if tot else 0.0,
            }
        return out

    return {
        "by_method": _finalize(by_method),
        "by_method_payload": _finalize(by_method_payload),
        "by_method_domain": _finalize(by_method_domain),
    }


class ManifestBagDataset(Dataset):
    """Her görseli seçilen patch_mode'daki 64x64 yamalardan oluşan tek bir MIL bag olarak yükler."""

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


def collate_mil_bags(batch):
    patches_list, labels_list = zip(*batch)
    all_patches = torch.cat(patches_list, dim=0)
    bag_lengths = [int(p.size(0)) for p in patches_list]
    bag_labels = torch.tensor(labels_list, dtype=torch.long)
    return all_patches, bag_lengths, bag_labels
