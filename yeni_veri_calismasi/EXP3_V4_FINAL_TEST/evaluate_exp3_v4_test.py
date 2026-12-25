import csv
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    precision_recall_fscore_support,
    roc_auc_score,
)
import torch

ROOT = Path(r"c:\Users\ravza\Downloads\DATASET_SPLIT-20260302T083826Z-1-001\DATASET_SPLIT")
EXP2_DIR = ROOT / "yeni_veri_calismasi" / "exp2_mil_raw_vs_stego"
EXP3_DIR = ROOT / "yeni_veri_calismasi" / "exp3_srm_mil"
EXP3_V4_DIR = ROOT / "yeni_veri_calismasi" / "exp3_v4_full"

for p in (EXP2_DIR, EXP3_DIR, EXP3_V4_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from dataset_mil_v2 import PATCH_SIZE, get_patch_coords
from model_srm_stegnet import SRMStegNet
from train_exp3_srm_mil_v4 import compute_binary_metrics, pool_bag_scores

SPLIT_MANIFEST = ROOT / "yeni_paket_split_manifest.csv"
DATA_ROOT = Path(r"C:\Users\ravza\Desktop\Mendeley_Yeni_Verı_Paketi")
CKPT_PATH = Path(r"c:\Users\ravza\Downloads\best_model (1).pt")
OUT_DIR = Path(__file__).resolve().parent

DOMAINS = ["BCC_pokemon", "FC_full_color", "Gray", "SSC_android_icon"]
METHODS = ["BPCS", "LSB", "PVD"]
PAYLOADS = [
    "1_Plaintext_LoremIpsum",
    "2_Structured_Binary",
    "3_Compressed_Zlib",
    "4_Encrypted_AES256",
]


def load_test_records():
    records = []
    with SPLIT_MANIFEST.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["split"].strip() != "test":
                continue
            role = row["role"].strip()
            label = int(row["label"])
            if role == "raw":
                assert label == 0 and row["method"] == "RAW"
            else:
                assert role == "stego" and label == 1 and row["method"] in METHODS
            w, h = int(row["width"]), int(row["height"])
            assert w >= PATCH_SIZE and h >= PATCH_SIZE, f"Beklenmeyen <64px test görseli: {row}"
            fp = DATA_ROOT / row["file_path"]
            assert fp.is_file(), f"Test dosyası bulunamadı: {fp}"
            coords = get_patch_coords(w, h, mode="stride64_edge", patch_size=PATCH_SIZE)
            records.append({
                "file_path": row["file_path"],
                "full_path": str(fp),
                "raw_id": int(row["raw_id"]),
                "family_id": row["family_id"],
                "role": role,
                "label": label,
                "method": row["method"],
                "payload": row["payload"],
                "domain": row["domain"],
                "width": w,
                "height": h,
                "patch_coords": coords,
            })
    assert len(records) == 1872, f"Beklenen 1872 test görüntüsü, bulunan: {len(records)}"
    assert sum(1 for r in records if r["label"] == 0) == 144
    assert sum(1 for r in records if r["label"] == 1) == 1728
    return records


def main():
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ckpt = torch.load(CKPT_PATH, map_location="cpu", weights_only=False)
    assert int(ckpt["epoch"]) == 19, f"Beklenen epoch=19, bulunan: {ckpt['epoch']}"
    assert ckpt["train_pooling"] == "norm_lse", f"Beklenen norm_lse, bulunan: {ckpt['train_pooling']}"

    model = SRMStegNet(tlu_threshold=3.0, num_classes=2)
    model.load_state_dict(ckpt["model_state_dict"], strict=True)
    model.to(device)
    model.eval()

    test_recs = load_test_records()

    all_patch_scores = []
    all_bag_lengths = []
    all_y = []

    batch_patches = []
    batch_lengths = []
    batch_labels = []

    def flush_batch():
        if not batch_patches:
            return
        x = torch.cat(batch_patches, dim=0).to(device)
        with torch.inference_mode():
            logits = model(x)
            scores = (logits[:, 1] - logits[:, 0]).detach().cpu()
        all_patch_scores.append(scores)
        all_bag_lengths.extend(batch_lengths)
        all_y.extend(batch_labels)
        batch_patches.clear()
        batch_lengths.clear()
        batch_labels.clear()

    for r in test_recs:
        with Image.open(r["full_path"]) as im:
            if im.mode != "RGB":
                im = im.convert("RGB")
            w, h = im.size
            assert (w, h) == (r["width"], r["height"])
            arr = np.asarray(im, dtype=np.uint8)

        patches = []
        for c in r["patch_coords"]:
            x0, y0, x1, y1 = c["box"]
            patch = arr[y0:y1, x0:x1, :]
            patches.append(np.transpose(patch, (2, 0, 1)))
        bag_t = torch.from_numpy(np.stack(patches, axis=0)).float().div_(255.0)
        batch_patches.append(bag_t)
        batch_lengths.append(len(patches))
        batch_labels.append(r["label"])

        if len(batch_patches) == 8:
            flush_batch()
    flush_batch()

    cat_scores = torch.cat(all_patch_scores, dim=0)
    y_true = np.array(all_y, dtype=np.int64)

    pooled_lse = pool_bag_scores(cat_scores, all_bag_lengths, method="norm_lse", lse_tau=1.0).numpy()
    pooled_max = pool_bag_scores(cat_scores, all_bag_lengths, method="max", lse_tau=1.0).numpy()
    pooled_top2 = pool_bag_scores(cat_scores, all_bag_lengths, method="top2", lse_tau=1.0).numpy()

    m_lse = compute_binary_metrics(y_true, pooled_lse)
    m_max = compute_binary_metrics(y_true, pooled_max)
    m_top2 = compute_binary_metrics(y_true, pooled_top2)

    yp = m_lse["y_pred"]
    pr = m_lse["prob_stego"]

    # Domain breakdowns (RAW + STEGO)
    by_domain = {}
    breakdown_rows = []
    for dom in DOMAINS:
        idx = [i for i, r in enumerate(test_recs) if r["domain"] == dom]
        yt_d, yp_d, pr_d = y_true[idx], yp[idx], pr[idx]
        p_m, r_m, f_m, _ = precision_recall_fscore_support(yt_d, yp_d, average="macro", zero_division=0)
        d_res = {
            "n": len(idx),
            "n_raw": int(np.sum(yt_d == 0)),
            "n_stego": int(np.sum(yt_d == 1)),
            "accuracy": float(accuracy_score(yt_d, yp_d)),
            "balanced_accuracy": float(balanced_accuracy_score(yt_d, yp_d)),
            "roc_auc": float(roc_auc_score(yt_d, pr_d)),
            "macro_precision": float(p_m),
            "macro_recall": float(r_m),
            "macro_f1": float(f_m),
            "raw_recall": float(np.mean(yp_d[yt_d == 0] == 0)),
            "stego_recall": float(np.mean(yp_d[yt_d == 1] == 1)),
            "fp": int(np.sum((yt_d == 0) & (yp_d == 1))),
            "fn": int(np.sum((yt_d == 1) & (yp_d == 0))),
        }
        by_domain[dom] = d_res
        breakdown_rows.append({"group_type": "domain", "group": dom, **d_res})

    # Method breakdowns (STEGO only, plus matched RAW family comparison note)
    by_method = {}
    for meth in METHODS:
        idx = [i for i, r in enumerate(test_recs) if r["label"] == 1 and r["method"] == meth]
        yp_m, pr_m = yp[idx], pr[idx]
        m_res = {
            "n_stego": len(idx),
            "stego_recall": float(np.mean(yp_m == 1)),
            "tp": int(np.sum(yp_m == 1)),
            "fn": int(np.sum(yp_m == 0)),
            "prob_mean": float(np.mean(pr_m)),
            "prob_min": float(np.min(pr_m)),
        }
        by_method[meth] = m_res
        breakdown_rows.append({"group_type": "method", "group": meth, "n": len(idx), **m_res})

    # Payload breakdowns (STEGO only)
    by_payload = {}
    for pay in PAYLOADS:
        idx = [i for i, r in enumerate(test_recs) if r["label"] == 1 and r["payload"] == pay]
        yp_p, pr_p = yp[idx], pr[idx]
        p_res = {
            "n_stego": len(idx),
            "stego_recall": float(np.mean(yp_p == 1)),
            "tp": int(np.sum(yp_p == 1)),
            "fn": int(np.sum(yp_p == 0)),
            "prob_mean": float(np.mean(pr_p)),
            "prob_min": float(np.min(pr_p)),
        }
        by_payload[pay] = p_res
        breakdown_rows.append({"group_type": "payload", "group": pay, "n": len(idx), **p_res})

    # Domain x Method
    by_domain_method = {}
    for dom in DOMAINS:
        for meth in METHODS:
            idx = [i for i, r in enumerate(test_recs) if r["label"] == 1 and r["domain"] == dom and r["method"] == meth]
            yp_dm = yp[idx]
            key = f"{dom}|{meth}"
            dm_res = {
                "n_stego": len(idx),
                "stego_recall": float(np.mean(yp_dm == 1)),
                "fn": int(np.sum(yp_dm == 0)),
            }
            by_domain_method[key] = dm_res
            breakdown_rows.append({"group_type": "domain_method", "group": key, "n": len(idx), **dm_res})

    # Save predictions CSV
    pred_rows = []
    misclassified_rows = []
    for i, r in enumerate(test_recs):
        row = {
            "raw_id": r["raw_id"],
            "family_id": r["family_id"],
            "domain": r["domain"],
            "method": r["method"],
            "payload": r["payload"],
            "file_path": r["file_path"],
            "width": r["width"],
            "height": r["height"],
            "n_patches": int(all_bag_lengths[i]),
            "y_true": int(y_true[i]),
            "pred_norm_lse": int(m_lse["y_pred"][i]),
            "prob_norm_lse": round(float(m_lse["prob_stego"][i]), 6),
            "pred_max": int(m_max["y_pred"][i]),
            "prob_max": round(float(m_max["prob_stego"][i]), 6),
            "pred_top2": int(m_top2["y_pred"][i]),
            "prob_top2": round(float(m_top2["prob_stego"][i]), 6),
        }
        pred_rows.append(row)
        if int(y_true[i]) != int(m_lse["y_pred"][i]):
            misclassified_rows.append(row)

    def write_csv(path: Path, rows: list):
        if not rows:
            path.write_text("", encoding="utf-8")
            return
        all_keys = []
        for row in rows:
            for k in row.keys():
                if k not in all_keys:
                    all_keys.append(k)
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=all_keys)
            writer.writeheader()
            writer.writerows(rows)

    write_csv(OUT_DIR / "test_predictions.csv", pred_rows)
    write_csv(OUT_DIR / "test_misclassified.csv", misclassified_rows)
    write_csv(OUT_DIR / "test_breakdowns.csv", breakdown_rows)

    # Confusion matrix plot
    cm = np.array(m_lse["confusion_matrix"])
    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    ax.imshow(cm, cmap="Blues")
    ax.set_xticks([0, 1], ["RAW (0)", "STEGO (1)"])
    ax.set_yticks([0, 1], ["RAW (0)", "STEGO (1)"])
    ax.set_xlabel("Tahmin")
    ax.set_ylabel("Gerçek")
    ax.set_title("[EXP3-v4 Final Test] Norm-LSE CM (n=1872)")
    for r_i in range(2):
        for c_i in range(2):
            ax.text(c_i, r_i, str(cm[r_i, c_i]), ha="center", va="center", color="black")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "confusion_matrix_test.png", dpi=150)
    plt.close(fig)

    def strip_arr(m):
        return {k: v for k, v in m.items() if k not in ("y_pred", "prob_stego")}

    elapsed = round(time.time() - t0, 2)
    out_json = {
        "evaluation_config": {
            "checkpoint_path": str(CKPT_PATH),
            "checkpoint_epoch": int(ckpt["epoch"]),
            "checkpoint_train_pooling": ckpt["train_pooling"],
            "checkpoint_val_select_score": float(ckpt["selection_score"]),
            "architecture": "SRMStegNet(tlu_threshold=3.0, groups=3)",
            "patch_mode": "stride64_edge",
            "pooling": "norm_lse",
            "lse_tau": 1.0,
            "decision_threshold": 0.5,
            "manifest_path": str(SPLIT_MANIFEST),
            "split_evaluated": "test",
            "device": str(device),
            "n_test_images": len(test_recs),
            "n_test_patches": int(sum(all_bag_lengths)),
            "elapsed_seconds": elapsed,
        },
        "primary_norm_lse": strip_arr(m_lse),
        "reference_same_patch_scores": {
            "max": strip_arr(m_max),
            "top2": strip_arr(m_top2),
        },
        "by_domain": by_domain,
        "by_method_stego": by_method,
        "by_payload_stego": by_payload,
        "by_domain_method_stego": by_domain_method,
        "n_misclassified": len(misclassified_rows),
    }
    (OUT_DIR / "test_metrics.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"DONE in {elapsed}s | n={len(test_recs)} | patches={sum(all_bag_lengths)}")
    print(f"Accuracy={m_lse['accuracy']:.6f} | ROC-AUC={m_lse['roc_auc']:.6f} | BalancedAcc={m_lse['balanced_accuracy']:.6f}")
    print(f"MacroP={m_lse['macro_precision']:.6f} | MacroR={m_lse['macro_recall']:.6f} | MacroF1={m_lse['macro_f1']:.6f}")
    print(f"RAW_Recall={m_lse['raw_recall']:.6f} | STEGO_Recall={m_lse['stego_recall']:.6f} | CM={m_lse['confusion_matrix']}")
    print(f"Misclassified: {len(misclassified_rows)}")


if __name__ == "__main__":
    main()
