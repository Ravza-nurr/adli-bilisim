"""
Yeni Yazar Veri Paketi - Deney 1 (RAW vs STEGO) Colab Uyumlu 64x64 Yama (Patch) Veri Yükleyicisi
- Veri bölümlerini yalnızca manifest (yeni_paket_manifest_train_val.csv veya yeni_paket_split_manifest.csv) üzerinden belirler.
- Yalnızca 'train' ve 'validation' bölümlerini yükler; 'test' kayıtlarına ve görsellerine kesinlikle erişmez.
- Yeniden boyutlandırma (resize) ve padding YAPILMAZ:
  * 64x64 görseller doğrudan tek yama olarak (0, 0, 64, 64) kullanılır.
  * 64x64'ten büyük görsellerden deterministik 3x3 ızgara koordinatlarıyla 9 adet 64x64 yama çıkarılır.
  * 64 pikselden küçük görseller (ör. train içindeki 1 adet 60x60 RAW + 12 stego) sıfır-padding/resize artefaktını önlemek için dışarıda bırakılır.
  * Aynı raw_id ailesindeki RAW ve 12 STEGO görselinin tamamı birebir aynı yama koordinatlarını kullanır.
"""

import csv
import collections
from pathlib import Path
import numpy as np
import torch
from torch.utils.data import Dataset
from PIL import Image

PATCH_SIZE = 64

POS_NAMES_3X3 = [
    "top_left", "top_center", "top_right",
    "mid_left", "center", "mid_right",
    "bottom_left", "bottom_center", "bottom_right",
]


def get_deterministic_patch_coords(w: int, h: int, patch_size: int = PATCH_SIZE):
    """
    Görsel boyutuna (w, h) göre deterministik 64x64 yama koordinatlarını döndürür.
    Aynı boyuttaki RAW ve 12 STEGO varyantı için daima birebir aynı koordinatlar üretilir.
    """
    assert w >= patch_size and h >= patch_size, f"Görsel ({w}x{h}) {patch_size}x{patch_size} yamadan küçük!"
    if w == patch_size and h == patch_size:
        return [{"pos_name": "full_64", "x": 0, "y": 0, "box": (0, 0, patch_size, patch_size)}]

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


def resolve_data_root(candidate_root: Path) -> Path:
    """
    ZIP açma sonrası iç içe klasör oluşması (ör. /content/dataset_local/Mendeley_Yeni_Verı_Paketi/)
    durumlarında gerçek raw/ ve stegano/ kök dizinini bulur.
    """
    candidate_root = Path(candidate_root)
    if (candidate_root / "raw").is_dir() and (candidate_root / "stegano").is_dir():
        return candidate_root
    if candidate_root.is_dir():
        for sub in sorted(candidate_root.iterdir()):
            if sub.is_dir() and (sub / "raw").is_dir() and (sub / "stegano").is_dir():
                return sub
    raise FileNotFoundError(f"Veri seti kök dizini (raw/ ve stegano/ içeren) bulunamadı: {candidate_root}")


def load_train_val_manifest(manifest_path: Path, data_root: Path, min_size: int = PATCH_SIZE):
    """
    Manifestten yalnızca 'train' ve 'validation' kayıtlarını yükler;
    'test' satırları varsa elenir ve diskte kesinlikle açılmaz.
    min_size (64) pikselden küçük görseller resize/padding yapılmaması için filtrelenir.
    """
    manifest_path = Path(manifest_path)
    data_root = resolve_data_root(Path(data_root))
    assert manifest_path.is_file(), f"Manifest bulunamadı: {manifest_path}"

    train_records = []
    val_records = []
    skipped_test_rows = 0
    filtered_small_rows = {"train": [], "validation": []}

    with manifest_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            sp = row["split"].strip()
            if sp == "test":
                skipped_test_rows += 1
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

            w, h = int(row["width"]), int(row["height"])
            if w < min_size or h < min_size:
                filtered_small_rows[sp].append((int(row["raw_id"]), row["file_path"], w, h))
                continue

            full_path = data_root / row["file_path"]
            assert full_path.is_file(), f"Görsel dosyası bulunamadı: {full_path}"

            coords = get_deterministic_patch_coords(w, h, patch_size=min_size)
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
                "patch_coords": coords,
            }
            if sp == "train":
                train_records.append(rec)
            else:
                val_records.append(rec)

    train_raw_ids = set(r["raw_id"] for r in train_records)
    val_raw_ids = set(r["raw_id"] for r in val_records)
    assert train_raw_ids.isdisjoint(val_raw_ids), "HATA: train ve validation arasında raw_id sızıntısı!"

    train_fam_ids = set(r["family_id"] for r in train_records)
    val_fam_ids = set(r["family_id"] for r in val_records)
    assert train_fam_ids.isdisjoint(val_fam_ids), "HATA: train ve validation arasında family_id sızıntısı!"

    # Aynı raw_id ailesindeki RAW ve 12 STEGO için 13 dosya ve birebir aynı yama koordinatlarını doğrula
    for name, recs in [("train", train_records), ("validation", val_records)]:
        by_id = collections.defaultdict(list)
        for r in recs:
            by_id[r["raw_id"]].append(r)
        for rid, items in by_id.items():
            assert len(items) == 13, f"HATA: {name} içinde raw_id={rid} için {len(items)} dosya var (13 olmalı)!"
            coord_sigs = set(tuple(c["box"] for c in it["patch_coords"]) for it in items)
            assert len(coord_sigs) == 1, f"HATA: raw_id={rid} içinde RAW/STEGO yama koordinatları uyuşmuyor!"

    return train_records, val_records, skipped_test_rows, filtered_small_rows


class ManifestPatchDataset(Dataset):
    """
    train veya validation görsellerinden yeniden boyutlandırma olmadan deterministik 64x64 yamalar çıkarır.
    - 64x64 görseller -> doğrudan 1 yama (0, 0, 64, 64)
    - >64x64 görseller -> deterministik 9 yama
    Tüm yamalar bellekte uint8 (N_patches, 3, 64, 64) tensörü olarak saklanır.
    """

    def __init__(self, image_records, patch_size: int = PATCH_SIZE, split_name: str = ""):
        assert split_name in ("train", "validation"), f"Geçersiz split_name: {split_name}"
        assert all(r["split"] == split_name for r in image_records), "Karışık split kaydı tespit edildi!"

        self.image_records = image_records
        self.patch_size = patch_size
        self.patch_meta = []

        total_patches = sum(len(r["patch_coords"]) for r in image_records)
        buf = np.empty((total_patches, 3, patch_size, patch_size), dtype=np.uint8)

        p_idx = 0
        for img_idx, r in enumerate(image_records):
            with Image.open(r["full_path"]) as im:
                if im.mode != "RGB":
                    im = im.convert("RGB")
                w, h = im.size
                assert (w, h) == (r["width"], r["height"]), (
                    f"Boyut uyuşmazlığı {r['file_path']}: disk={w}x{h}, manifest={r['width']}x{r['height']}"
                )
                arr = np.asarray(im, dtype=np.uint8)

            n_p = len(r["patch_coords"])
            for c in r["patch_coords"]:
                x0, y0, x1, y1 = c["box"]
                patch = arr[y0:y1, x0:x1, :]
                assert patch.shape == (patch_size, patch_size, 3), f"Beklenmeyen yama şekli: {patch.shape}"
                buf[p_idx] = np.transpose(patch, (2, 0, 1))
                self.patch_meta.append({
                    "patch_idx": p_idx,
                    "image_idx": img_idx,
                    "raw_id": r["raw_id"],
                    "family_id": r["family_id"],
                    "label": r["label"],
                    "method": r["method"],
                    "payload": r["payload"],
                    "domain": r["domain"],
                    "pos_name": c["pos_name"],
                    "x": c["x"],
                    "y": c["y"],
                    "n_patches_in_image": n_p,
                })
                p_idx += 1

        self.patches = torch.from_numpy(buf)
        self.labels = np.array([m["label"] for m in self.patch_meta], dtype=np.int64)

    def __len__(self):
        return len(self.patch_meta)

    def __getitem__(self, idx):
        x = self.patches[idx].float().div_(255.0)
        y = int(self.labels[idx])
        return x, y
