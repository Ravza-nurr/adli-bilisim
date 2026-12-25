"""
EXP3-v3 Tam Validation Değerlendirme Betiği (evaluate_exp3_v3_full_val.py)
- Mevcut EXP3-v3 best_model.pt ağırlıklarını (Max ve Norm-LSE) salt okunur yükler.
- Tam 1.872 görüntülük validation kümesinde (144 raw_id) ve checkpoint seçiminde kullanılan
  8 raw_id dışındaki 136 ailede (1.768 görüntü) ayrı ayrı değerlendirme yapar.
- Eğitim yapmaz, ağırlıkları güncellemez, test kümesine kesinlikle erişmez.
"""

import json
import sys
import time
import collections
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    precision_recall_fscore_support,
    roc_auc_score,
)

BASE = Path(r"c:\Users\ravza\Downloads\DATASET_SPLIT-20260302T083826Z-1-001\DATASET_SPLIT\yeni_veri_calismasi")
OUT_DIR = BASE / "EXP3_V3_FULL_VALIDATION"
EXT_DIR = OUT_DIR / "extracted_v3_runs"

sys.path.insert(0, str(BASE / "exp3_srm_mil"))
sys.path.insert(1, str(BASE / "exp2_mil_raw_vs_stego"))

from dataset_mil_v2 import load_train_val_manifest, ManifestBagDataset, collate_mil_bags
from model_srm_stegnet import SRMStegNet
from train_exp3_srm_mil_v3 import pool_bag_scores, compute_binary_metrics, POOLING_METHODS, DOMAINS

MANIFEST = BASE / "colab_exp1" / "yeni_paket_manifest_train_val.csv"
DATA_ROOT = Path(r"C:\Users\ravza\Desktop\Mendeley_Yeni_Verı_Paketi")


def _compute_subset_metrics(df: pd.DataFrame, prob_col: str, pred_col: str) -> dict:
    yt = df["y_true"].to_numpy(dtype=np.int64)
    yp = df[pred_col].to_numpy(dtype=np.int64)
    pr = df[prob_col].to_numpy(dtype=np.float64)
    has_both = len(np.unique(yt)) == 2
    stego_m = yt == 1
    raw_m = yt == 0
    if has_both:
        p_mac, r_mac, f_mac, _ = precision_recall_fscore_support(yt, yp, average="macro", zero_division=0)
        p_cls, r_cls, f_cls, _ = precision_recall_fscore_support(yt, yp, labels=[0, 1], zero_division=0)
        cm = confusion_matrix(yt, yp, labels=[0, 1]).tolist()
        return {
            "n_total": int(len(df)),
            "n_raw": int(raw_m.sum()),
            "n_stego": int(stego_m.sum()),
            "accuracy": float(accuracy_score(yt, yp)),
            "balanced_accuracy": float(balanced_accuracy_score(yt, yp)),
            "roc_auc": float(roc_auc_score(yt, pr)),
            "macro_precision": float(p_mac),
            "macro_recall": float(r_mac),
            "macro_f1": float(f_mac),
            "raw_recall": float(r_cls[0]),
            "stego_recall": float(r_cls[1]),
            "raw_precision": float(p_cls[0]),
            "stego_precision": float(p_cls[1]),
            "pred_stego_rate": float(np.mean(yp == 1)),
            "confusion_matrix": cm,
        }
    return {
        "n_total": int(len(df)),
        "n_raw": int(raw_m.sum()),
        "n_stego": int(stego_m.sum()),
        "accuracy": None,
        "balanced_accuracy": None,
        "roc_auc": None,
        "macro_precision": None,
        "macro_recall": None,
        "macro_f1": None,
        "raw_recall": None,
        "stego_recall": float(np.mean(yp[stego_m] == 1)) if np.any(stego_m) else None,
        "raw_precision": None,
        "stego_precision": None,
        "pred_stego_rate": float(np.mean(yp == 1)),
        "confusion_matrix": None,
    }


def _evaluate_model_on_full_val(tag: str, run_dir: Path, val_recs, val_ds, val_loader, ckpt_sel_raw_ids: set):
    ckpt = torch.load(run_dir / "best_model.pt", map_location="cpu", weights_only=False)
    model = SRMStegNet(tlu_threshold=float(ckpt["tlu_threshold"]), num_classes=2)
    model.load_state_dict(ckpt["model_state_dict"], strict=True)
    model.eval()

    t0 = time.time()
    all_patch_scores = []
    all_bag_lengths = []
    all_y = []
    with torch.inference_mode():
        for all_patches, bag_lengths, bag_labels in val_loader:
            patch_logits = model(all_patches)
            patch_scores = (patch_logits[:, 1] - patch_logits[:, 0]).detach().cpu()
            all_patch_scores.append(patch_scores)
            all_bag_lengths.extend(bag_lengths)
            all_y.extend(bag_labels.numpy().tolist())
            del all_patches, patch_logits, patch_scores

    cat_scores = torch.cat(all_patch_scores, dim=0)
    y_true = np.array(all_y, dtype=np.int64)
    eval_sec = round(time.time() - t0, 2)

    df = pd.DataFrame({
        "file_path": [r["file_path"] for r in val_recs],
        "raw_id": [r["raw_id"] for r in val_recs],
        "family_id": [r["family_id"] for r in val_recs],
        "domain": [r["domain"] for r in val_recs],
        "method": [r["method"] for r in val_recs],
        "payload": [r["payload"] for r in val_recs],
        "n_patches": [len(r["patch_coords"]) for r in val_recs],
        "in_ckpt_sel_8_families": [r["raw_id"] in ckpt_sel_raw_ids for r in val_recs],
        "y_true": y_true,
    })

    criterion = nn.BCEWithLogitsLoss()
    pooling_metrics = {}
    for pm in POOLING_METHODS:
        pooled_t = pool_bag_scores(cat_scores, all_bag_lengths, method=pm, lse_tau=1.0)
        m = compute_binary_metrics(y_true, pooled_t.numpy())
        m["loss"] = float(criterion(pooled_t, torch.from_numpy(y_true).float()).item())
        df[f"pred_{pm}"] = m["y_pred"]
        df[f"prob_{pm}"] = np.round(m["prob_stego"], 6)
        pooling_metrics[pm] = {k: v for k, v in m.items() if k not in ("y_pred", "prob_stego")}

    df.to_csv(OUT_DIR / f"{tag}_full_val_predictions.csv", index=False)

    # 3 kume ayrımı: Tam (1.872), Secim 8 Aile (104), Disindaki 136 Aile (1.768)
    split_views = {
        "full_1872": df,
        "ckpt_8_families_104": df[df["in_ckpt_sel_8_families"]],
        "unseen_136_families_1768": df[~df["in_ckpt_sel_8_families"]],
    }
    comp_rows = []
    for view_name, vdf in split_views.items():
        for pm in POOLING_METHODS:
            sm = _compute_subset_metrics(vdf, f"prob_{pm}", f"pred_{pm}")
            comp_rows.append({
                "model": tag,
                "train_pooling": ckpt["train_pooling"],
                "ckpt_epoch": int(ckpt["epoch"]),
                "view": view_name,
                "eval_pooling": pm,
                **sm,
            })

    # Hata analizi: primary pooling uzerinden (domain, method, payload, Method x Domain, Method x Payload)
    prim_prob = f"prob_{ckpt['train_pooling']}"
    prim_pred = f"pred_{ckpt['train_pooling']}"
    bd_rows = []
    for view_name, vdf in (("full_1872", df), ("unseen_136_families_1768", df[~df["in_ckpt_sel_8_families"]])):
        raw_df = vdf[vdf["method"] == "RAW"]
        for dom in DOMAINS:
            sm = _compute_subset_metrics(vdf[vdf["domain"] == dom], prim_prob, prim_pred)
            bd_rows.append({"model": tag, "view": view_name, "axis": "domain", "subgroup": dom, **sm})
        for mth in ("LSB", "PVD", "BPCS"):
            sub_st = vdf[vdf["method"] == mth]
            sm_st = _compute_subset_metrics(sub_st, prim_prob, prim_pred)
            bd_rows.append({"model": tag, "view": view_name, "axis": "method_stego_only", "subgroup": mth, **sm_st})
            sm_pair = _compute_subset_metrics(pd.concat([raw_df, sub_st]), prim_prob, prim_pred)
            bd_rows.append({"model": tag, "view": view_name, "axis": "method_vs_raw", "subgroup": f"RAW_vs_{mth}", **sm_pair})
        for pay in ("1_Plaintext_LoremIpsum", "2_Structured_Binary", "3_Compressed_Zlib", "4_Encrypted_AES256"):
            sub_p = vdf[vdf["payload"] == pay]
            sm_p = _compute_subset_metrics(sub_p, prim_prob, prim_pred)
            bd_rows.append({"model": tag, "view": view_name, "axis": "payload_stego_only", "subgroup": pay, **sm_p})
            sm_pp = _compute_subset_metrics(pd.concat([raw_df, sub_p]), prim_prob, prim_pred)
            bd_rows.append({"model": tag, "view": view_name, "axis": "payload_vs_raw", "subgroup": f"RAW_vs_{pay}", **sm_pp})
        for dom in DOMAINS:
            dom_raw = raw_df[raw_df["domain"] == dom]
            for mth in ("LSB", "PVD", "BPCS"):
                sub_dm = vdf[(vdf["domain"] == dom) & (vdf["method"] == mth)]
                sm_dm = _compute_subset_metrics(sub_dm, prim_prob, prim_pred)
                bd_rows.append({"model": tag, "view": view_name, "axis": "method_x_domain_stego_only", "subgroup": f"{dom}__{mth}", **sm_dm})
                sm_dmp = _compute_subset_metrics(pd.concat([dom_raw, sub_dm]), prim_prob, prim_pred)
                bd_rows.append({"model": tag, "view": view_name, "axis": "method_x_domain_vs_raw", "subgroup": f"{dom}__RAW_vs_{mth}", **sm_dmp})
        for mth in ("LSB", "PVD", "BPCS"):
            for pay in ("1_Plaintext_LoremIpsum", "2_Structured_Binary", "3_Compressed_Zlib", "4_Encrypted_AES256"):
                sub_mp = vdf[(vdf["method"] == mth) & (vdf["payload"] == pay)]
                sm_mp = _compute_subset_metrics(sub_mp, prim_prob, prim_pred)
                bd_rows.append({"model": tag, "view": view_name, "axis": "method_x_payload_stego_only", "subgroup": f"{mth}__{pay}", **sm_mp})

    print(f"[{tag}] Eval finished in {eval_sec}s", flush=True)
    return {
        "eval_seconds": eval_sec,
        "ckpt_epoch": int(ckpt["epoch"]),
        "train_pooling": ckpt["train_pooling"],
        "pooling_metrics_full": pooling_metrics,
        "comp_rows": comp_rows,
        "bd_rows": bd_rows,
    }


def main():
    max_dir = list((EXT_DIR / "max").rglob("metrics.json"))[0].parent
    lse_dir = list((EXT_DIR / "norm_lse").rglob("metrics.json"))[0].parent
    m_max_ref = json.loads((max_dir / "metrics.json").read_text(encoding="utf-8"))
    ckpt_sel_raw_ids = set(m_max_ref["subset_info"]["val_distribution"]["unique_raw_ids"])
    assert len(ckpt_sel_raw_ids) == 8

    _, val_recs, fsmall = load_train_val_manifest(MANIFEST, DATA_ROOT, patch_mode="stride64_edge")
    assert len(val_recs) == 1872 and len(fsmall["validation"]) == 0
    val_ds = ManifestBagDataset(val_recs, patch_size=64, split_name="validation")
    val_loader = DataLoader(val_ds, batch_size=4, shuffle=False, collate_fn=collate_mil_bags, num_workers=0)

    res_max = _evaluate_model_on_full_val("max", max_dir, val_recs, val_ds, val_loader, ckpt_sel_raw_ids)
    res_lse = _evaluate_model_on_full_val("norm_lse", lse_dir, val_recs, val_ds, val_loader, ckpt_sel_raw_ids)

    comp_df = pd.DataFrame(res_max["comp_rows"] + res_lse["comp_rows"])
    comp_df.to_csv(OUT_DIR / "full_val_comparison.csv", index=False)

    bd_df = pd.DataFrame(res_max["bd_rows"] + res_lse["bd_rows"])
    bd_df.to_csv(OUT_DIR / "error_analysis_by_domain_method_payload.csv", index=False)

    summary = {
        "ckpt_sel_8_raw_ids": sorted(ckpt_sel_raw_ids),
        "val_total_images": len(val_recs),
        "val_total_patches": int(val_ds.bag_lengths.sum()),
        "test_accessed": False,
        "max": {k: v for k, v in res_max.items() if k not in ("comp_rows", "bd_rows")},
        "norm_lse": {k: v for k, v in res_lse.items() if k not in ("comp_rows", "bd_rows")},
    }
    (OUT_DIR / "full_val_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n=== FULL VAL COMPARISON (primary poolings) ===")
    prim_comp = comp_df[comp_df["train_pooling"] == comp_df["eval_pooling"]]
    print(prim_comp[["model", "view", "n_total", "accuracy", "balanced_accuracy", "roc_auc", "macro_f1", "raw_recall", "stego_recall", "confusion_matrix"]].to_string(index=False))


if __name__ == "__main__":
    main()
