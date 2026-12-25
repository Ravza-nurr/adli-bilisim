"""
EXP4 – Manifest ve Veri Bütünlüğü Yardımcı Modülü (manifest_utils.py)

Kurallar:
- Yalnızca train+val manifestini (yeni_paket_manifest_train_val.csv) okur.
- Test manifestine (yeni_paket_split_manifest.csv) ve test görsellerine kesinlikle erişmez.
- 60x60 boyutundaki raw_id=195 ailesi (13 görsel) dahil tüm 10.608 train+val görselini korur.
- raw_id ve family_id grup bütünlüğünü doğrular.
- KNN dengeli eğitim alt kümesi oluştururken RAW–STEGO eşleşmesini ve domain/method/payload
  dağılımını deterministik biçimde korur.
"""

import csv
import hashlib
import collections
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

DEFAULT_MANIFEST_PATH = Path(
    r"c:\Users\ravza\Downloads\DATASET_SPLIT-20260302T083826Z-1-001\DATASET_SPLIT"
    r"\yeni_veri_calismasi\colab_exp1\yeni_paket_manifest_train_val.csv"
)
DEFAULT_DATA_ROOT = Path(r"C:\Users\ravza\Desktop\Mendeley_Yeni_Verı_Paketi")

EXPECTED_DOMAINS = ("SSC_android_icon", "BCC_pokemon", "Gray", "FC_full_color")
EXPECTED_METHODS = ("LSB", "PVD", "BPCS")
EXPECTED_PAYLOADS = (
    "1_Plaintext_LoremIpsum",
    "2_Structured_Binary",
    "3_Compressed_Zlib",
    "4_Encrypted_AES256",
)


def resolve_data_root(candidate_root: Path) -> Path:
    candidate_root = Path(candidate_root)
    if (candidate_root / "raw").is_dir() and (candidate_root / "stegano").is_dir():
        return candidate_root
    if candidate_root.is_dir():
        for sub in sorted(candidate_root.iterdir()):
            if sub.is_dir() and (sub / "raw").is_dir() and (sub / "stegano").is_dir():
                return sub
    raise FileNotFoundError(f"Veri seti kök dizini (raw/ ve stegano/) bulunamadı: {candidate_root}")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_train_val_records(
    manifest_path: Path = DEFAULT_MANIFEST_PATH,
    data_root: Path = DEFAULT_DATA_ROOT,
    verify_files_exist: bool = True,
) -> Tuple[List[Dict], List[Dict], Dict]:
    """
    Yalnızca yeni_paket_manifest_train_val.csv dosyasını okur.
    Test satırları veya ana split_manifest dosyası verilmesini kesinlikle engeller.
    60x60 dahil hiçbir boyuttaki train/validation görselini filtrelemez (toplam 10.608).
    """
    manifest_path = Path(manifest_path)
    data_root = resolve_data_root(Path(data_root))

    assert manifest_path.is_file(), f"Manifest bulunamadı: {manifest_path}"
    assert "split_manifest" not in manifest_path.name.lower(), (
        f"Test satırları içeren ana manifest okunamaz: {manifest_path.name}"
    )

    train_records: List[Dict] = []
    val_records: List[Dict] = []

    with manifest_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            sp = row["split"].strip()
            assert sp in ("train", "validation"), (
                f"Güvenlik ihlali: yalnızca train/validation desteklenir, bulunan split={sp!r}"
            )
            assert not row["file_path"].strip().lower().startswith("test"), (
                f"Test yolu tespit edildi: {row['file_path']}"
            )

            role = row["role"].strip()
            label = int(row["label"])
            method = row["method"].strip()
            payload = row["payload"].strip()
            if role == "raw":
                assert label == 0 and method == "RAW" and payload == "NONE", f"RAW satır hatası: {row}"
            elif role == "stego":
                assert label == 1 and method in EXPECTED_METHODS and payload in EXPECTED_PAYLOADS, (
                    f"STEGO satır hatası: {row}"
                )
            else:
                raise ValueError(f"Geçersiz role: {role}")

            full_path = data_root / row["file_path"]
            if verify_files_exist:
                assert full_path.is_file(), f"Görsel dosyası eksik: {full_path}"

            rec = {
                "file_path": row["file_path"],
                "full_path": str(full_path),
                "raw_id": int(row["raw_id"]),
                "family_id": row["family_id"].strip(),
                "role": role,
                "label": label,
                "method": method,
                "payload": payload,
                "domain": row["domain"].strip(),
                "stratum": row["stratum"].strip(),
                "width": int(row["width"]),
                "height": int(row["height"]),
                "filename": row["filename"].strip(),
                "split": sp,
            }
            if sp == "train":
                train_records.append(rec)
            else:
                val_records.append(rec)

    integrity = verify_split_integrity(train_records, val_records)
    return train_records, val_records, integrity


def verify_split_integrity(train_records: List[Dict], val_records: List[Dict]) -> Dict:
    """
    Grup bütünlüğünü ve beklenen sayıları (8.736 train + 1.872 val = 10.608) doğrular.
    """
    assert len(train_records) == 8736, f"Beklenen train=8736, bulunan={len(train_records)}"
    assert len(val_records) == 1872, f"Beklenen validation=1872, bulunan={len(val_records)}"

    tr_raw_ids = {r["raw_id"] for r in train_records}
    va_raw_ids = {r["raw_id"] for r in val_records}
    tr_fams = {r["family_id"] for r in train_records}
    va_fams = {r["family_id"] for r in val_records}

    assert len(tr_raw_ids & va_raw_ids) == 0, "Train ve validation arasında raw_id sızıntısı!"
    assert len(tr_fams & va_fams) == 0, "Train ve validation arasında family_id sızıntısı!"

    summary = {}
    for sp_name, recs in (("train", train_records), ("validation", val_records)):
        by_raw = collections.defaultdict(list)
        for r in recs:
            by_raw[r["raw_id"]].append(r)

        for rid, group in by_raw.items():
            assert len(group) == 13, f"{sp_name} raw_id={rid} için 13 dosya bekleniyordu, {len(group)} bulundu."
            n_raw = sum(1 for x in group if x["label"] == 0)
            n_stego = sum(1 for x in group if x["label"] == 1)
            assert n_raw == 1 and n_stego == 12, f"raw_id={rid} sınıf sayıları bozuk: RAW={n_raw}, STEGO={n_stego}"
            assert len({x["family_id"] for x in group}) == 1, f"raw_id={rid} tek family_id taşımalı."
            assert len({(x["width"], x["height"]) for x in group}) == 1, f"raw_id={rid} boyutları tutarsız."

        small_195 = [r for r in recs if r["width"] < 64 or r["height"] < 64]
        summary[sp_name] = {
            "total_images": len(recs),
            "unique_raw_ids": len(by_raw),
            "unique_family_ids": len({r["family_id"] for r in recs}),
            "raw_count": sum(1 for r in recs if r["label"] == 0),
            "stego_count": sum(1 for r in recs if r["label"] == 1),
            "domains": dict(collections.Counter(r["domain"] for r in recs)),
            "methods": dict(collections.Counter(r["method"] for r in recs)),
            "payloads": dict(collections.Counter(r["payload"] for r in recs)),
            "lt_64px_count": len(small_195),
            "lt_64px_raw_ids": sorted({r["raw_id"] for r in small_195}),
        }

    summary["raw_id_overlap"] = 0
    summary["family_id_overlap"] = 0
    summary["test_accessed"] = False
    return summary


def build_balanced_knn_train_indices(
    train_records: List[Dict],
    seed: int = 42,
) -> Tuple[np.ndarray, Dict]:
    """
    KNN-Dengeli eğitim alt kümesini (1:1 = 672 RAW : 672 STEGO = 1.344 örnek) oluşturur:
    - Tüm 672 RAW görüntüsü korunur.
    - Her raw_id için eşleşmiş 12 STEGO varyantı arasından tam 1 adet STEGO seçilir;
      böylece her aile/raw_id 1 RAW + 1 STEGO eşleşmesini korur.
    - Her domain (168 raw_id) içinde 12 (method, payload) kombinasyonu tam 14'er kez
      seçilerek method, payload ve domain dağılımları %100 korunur.
    """
    rng = np.random.default_rng(seed)
    by_raw = collections.defaultdict(list)
    for idx, rec in enumerate(train_records):
        by_raw[rec["raw_id"]].append((idx, rec))

    combos = [(m, p) for m in EXPECTED_METHODS for p in EXPECTED_PAYLOADS]  # 12 kombinasyon

    selected_indices: List[int] = []
    by_domain_raw_ids = collections.defaultdict(list)
    for rid, items in sorted(by_raw.items()):
        raw_items = [it for it in items if it[1]["label"] == 0]
        assert len(raw_items) == 1
        dom = raw_items[0][1]["domain"]
        by_domain_raw_ids[dom].append(rid)

    for dom in EXPECTED_DOMAINS:
        rids = list(by_domain_raw_ids[dom])
        assert len(rids) % len(combos) == 0, (
            f"Domain={dom} raw_id sayısı ({len(rids)}) 12'nin katı olmalıdır."
        )
        repeats = len(rids) // len(combos)
        assigned_combos = combos * repeats
        perm_order = rng.permutation(len(rids))

        for pos, rids_idx in enumerate(perm_order):
            rid = rids[int(rids_idx)]
            target_method, target_payload = assigned_combos[pos]
            items = by_raw[rid]
            raw_idx = next(idx for idx, rec in items if rec["label"] == 0)
            stego_idx = next(
                idx
                for idx, rec in items
                if rec["label"] == 1
                and rec["method"] == target_method
                and rec["payload"] == target_payload
            )
            selected_indices.append(raw_idx)
            selected_indices.append(stego_idx)

    sel_arr = np.sort(np.array(selected_indices, dtype=np.int64))
    sel_recs = [train_records[int(i)] for i in sel_arr]

    raw_sel = [r for r in sel_recs if r["label"] == 0]
    stego_sel = [r for r in sel_recs if r["label"] == 1]
    assert len(raw_sel) == len(stego_sel) == len(by_raw)
    assert {r["raw_id"] for r in raw_sel} == {r["raw_id"] for r in stego_sel}

    audit = {
        "total_selected": int(len(sel_arr)),
        "raw_count": len(raw_sel),
        "stego_count": len(stego_sel),
        "unique_raw_ids": len({r["raw_id"] for r in sel_recs}),
        "unique_family_ids": len({r["family_id"] for r in sel_recs}),
        "domains_raw": dict(collections.Counter(r["domain"] for r in raw_sel)),
        "domains_stego": dict(collections.Counter(r["domain"] for r in stego_sel)),
        "stego_methods": dict(collections.Counter(r["method"] for r in stego_sel)),
        "stego_payloads": dict(collections.Counter(r["payload"] for r in stego_sel)),
        "stego_method_x_payload": {
            f"{m}__{p}": sum(1 for r in stego_sel if r["method"] == m and r["payload"] == p)
            for m, p in combos
        },
        "paired_1_raw_1_stego_per_raw_id": True,
    }
    return sel_arr, audit
