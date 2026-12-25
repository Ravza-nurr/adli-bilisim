"""
EXP4 – Tekrar Kullanılabilir Özellik Çıkarımı ve Veri Bütünlüğü Doğrulaması (extract_features.py)

Kurallar:
- Yalnızca yeni_paket_manifest_train_val.csv manifestini kullanır (test kapalıdır).
- 60x60 raw_id=195 ailesi (13 görsel) dahil tüm 10.608 train+validation görselini işler.
- Özellik matrislerini (cached_features/features_train.npz, features_val.npz),
  hizalı metadata CSV dosyalarını ve doğrulama şemasını (feature_schema.json) kaydeder.
- RF/KNN eğitimi başlatmaz.
"""

import argparse
import csv
import json
import time
from pathlib import Path
from typing import Dict, List

import numpy as np

from features_steganalysis import (
    ABLATION_INDICES,
    FEATURE_NAMES,
    extract_features_from_image_path,
    get_feature_schema,
    select_feature_matrix,
)
from manifest_utils import (
    DEFAULT_DATA_ROOT,
    DEFAULT_MANIFEST_PATH,
    build_balanced_knn_train_indices,
    load_train_val_records,
    sha256_file,
)

EXP4_DIR = Path(__file__).resolve().parent
DEFAULT_CACHE_DIR = EXP4_DIR / "cached_features"

METADATA_FIELDS = [
    "row_idx",
    "file_path",
    "raw_id",
    "family_id",
    "role",
    "label",
    "method",
    "payload",
    "domain",
    "stratum",
    "width",
    "height",
    "filename",
    "split",
]


def _save_metadata_csv(records: List[Dict], out_path: Path):
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=METADATA_FIELDS)
        writer.writeheader()
        for idx, rec in enumerate(records):
            row = {k: rec[k] for k in METADATA_FIELDS if k != "row_idx"}
            row["row_idx"] = idx
            writer.writerow(row)


def _extract_split(records: List[Dict], split_label: str) -> Dict:
    n = len(records)
    d = len(FEATURE_NAMES)
    X = np.empty((n, d), dtype=np.float32)
    y = np.empty((n,), dtype=np.int64)
    raw_ids = np.empty((n,), dtype=np.int64)

    t0 = time.time()
    for i, rec in enumerate(records):
        X[i] = extract_features_from_image_path(Path(rec["full_path"]))
        y[i] = rec["label"]
        raw_ids[i] = rec["raw_id"]
        if (i + 1) % 1500 == 0 or (i + 1) == n:
            dt = time.time() - t0
            print(f"  [{split_label}] {i + 1}/{n} görsel işlendi ({dt:.1f} sn)", flush=True)

    assert np.all(np.isfinite(X)), f"{split_label} matrisinde NaN/Inf tespit edildi!"
    return {
        "X": X,
        "y": y,
        "raw_id": raw_ids,
        "elapsed_seconds": round(time.time() - t0, 2),
    }


def run_extraction_and_checks(
    manifest_path: Path = DEFAULT_MANIFEST_PATH,
    data_root: Path = DEFAULT_DATA_ROOT,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    seed: int = 42,
) -> Dict:
    t_start = time.time()
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)

    print("[1/4] Train+Validation manifesti ve dosya bütünlüğü yükleniyor...", flush=True)
    train_records, val_records, split_integrity = load_train_val_records(
        manifest_path=manifest_path,
        data_root=data_root,
        verify_files_exist=True,
    )
    print(
        f"  Doğrulandı: train={len(train_records)}, validation={len(val_records)}, "
        f"toplam={len(train_records) + len(val_records)} | <64px (train)={split_integrity['train']['lt_64px_count']} "
        f"(raw_id={split_integrity['train']['lt_64px_raw_ids']})",
        flush=True,
    )

    print("[2/4] Görüntü düzeyinde özellik çıkarımı başlatılıyor (yeniden boyutlandırma yok)...", flush=True)
    tr_out = _extract_split(train_records, "train")
    va_out = _extract_split(val_records, "validation")

    X_train, y_train = tr_out["X"], tr_out["y"]
    X_val, y_val = va_out["X"], va_out["y"]

    # Tam ve ablasyon ozellik seti boyut dogrulamasi
    X_tr_full, full_names = select_feature_matrix(X_train, "full")
    X_va_full, _ = select_feature_matrix(X_val, "full")
    X_tr_abl, abl_names = select_feature_matrix(X_train, "ablation_no_cross_channel")
    X_va_abl, _ = select_feature_matrix(X_val, "ablation_no_cross_channel")
    assert X_tr_full.shape == (len(train_records), len(FEATURE_NAMES))
    assert X_va_full.shape == (len(val_records), len(FEATURE_NAMES))
    assert X_tr_abl.shape == (len(train_records), len(ABLATION_INDICES))
    assert X_va_abl.shape == (len(val_records), len(ABLATION_INDICES))
    assert len(full_names) - len(abl_names) == 9

    # Train uzerinde sifir/yakin-sifir varyansli ozellikleri denetle (yalnizca train'den)
    tr_stds = np.std(X_train, axis=0)
    zero_var_features = [FEATURE_NAMES[i] for i, s in enumerate(tr_stds) if float(s) == 0.0]
    near_zero_var_features = [FEATURE_NAMES[i] for i, s in enumerate(tr_stds) if 0.0 < float(s) < 1e-8]

    # KNN dengeli alt kume kontrolu (model egitimi yok, yalnizca indeks ve dagilim denetimi)
    knn_bal_idx, knn_bal_audit = build_balanced_knn_train_indices(train_records, seed=seed)

    print("[3/4] Özellik matrisleri, metadata CSV ve şema diske kaydediliyor...", flush=True)
    np.savez_compressed(
        cache_dir / "features_train.npz",
        X=X_train,
        y=y_train,
        raw_id=tr_out["raw_id"],
        knn_balanced_indices=knn_bal_idx,
    )
    np.savez_compressed(
        cache_dir / "features_val.npz",
        X=X_val,
        y=y_val,
        raw_id=va_out["raw_id"],
    )
    _save_metadata_csv(train_records, cache_dir / "metadata_train.csv")
    _save_metadata_csv(val_records, cache_dir / "metadata_val.csv")

    schema = get_feature_schema(
        extra_meta={
            "generated_at_epoch": round(time.time(), 2),
            "manifest_path": str(Path(manifest_path).resolve()),
            "manifest_sha256": sha256_file(manifest_path),
            "seed": seed,
            "train_shape": list(X_train.shape),
            "val_shape": list(X_val.shape),
            "extraction_seconds": {
                "train": tr_out["elapsed_seconds"],
                "validation": va_out["elapsed_seconds"],
                "total": round(time.time() - t_start, 2),
            },
            "integrity_checks": {
                "nan_count_train": int(np.isnan(X_train).sum()),
                "inf_count_train": int(np.isinf(X_train).sum()),
                "nan_count_val": int(np.isnan(X_val).sum()),
                "inf_count_val": int(np.isinf(X_val).sum()),
                "zero_variance_train_features": zero_var_features,
                "near_zero_variance_train_features": near_zero_var_features,
                "split_integrity": split_integrity,
                "knn_balanced_train_audit": knn_bal_audit,
            },
            "test_accessed": False,
        }
    )
    (cache_dir / "feature_schema.json").write_text(
        json.dumps(schema, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print("[4/4] Doğrulama Özeti:", flush=True)
    print(
        f"  Özellik sayısı -> Tam Set: {schema['total_features_full']} | "
        f"Ablasyon (kanal-arası hariç): {schema['total_features_ablation_no_cross_channel']} | "
        f"Çıkarılan kanal-arası: {schema['cross_channel_feature_count']}",
        flush=True,
    )
    print(f"  Grup dağılımı  -> {schema['group_counts']}", flush=True)
    print(
        f"  Matrisler      -> train={X_train.shape}, val={X_val.shape} | "
        f"NaN/Inf=0 | ZeroVar={len(zero_var_features)}",
        flush=True,
    )
    print(
        f"  KNN Dengeli    -> {knn_bal_audit['total_selected']} örnek "
        f"(RAW={knn_bal_audit['raw_count']}, STEGO={knn_bal_audit['stego_count']}, "
        f"raw_id={knn_bal_audit['unique_raw_ids']})",
        flush=True,
    )
    return schema


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="EXP4 Görüntü Düzeyi Özellik Çıkarımı")
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST_PATH)
    parser.add_argument("--data-root", type=Path, default=DEFAULT_DATA_ROOT)
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    run_extraction_and_checks(
        manifest_path=args.manifest,
        data_root=args.data_root,
        cache_dir=args.cache_dir,
        seed=args.seed,
    )
