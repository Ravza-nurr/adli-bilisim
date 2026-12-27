import csv
import json
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
import torch

ROOT = Path(__file__).resolve().parents[2]
EXP2_DIR = ROOT / "yeni_veri_calismasi" / "exp2_mil_raw_vs_stego"
EXP3_DIR = ROOT / "yeni_veri_calismasi" / "exp3_srm_mil"
EXP5_DIR = ROOT / "yeni_veri_calismasi" / "exp5_method_classification"

for p in (EXP2_DIR, EXP3_DIR, EXP5_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from dataset_mil_v2 import PATCH_SIZE, get_patch_coords  # noqa: E402
from dataset_exp5 import CLASS_NAMES, DOMAINS  # noqa: E402
from model_exp5 import Exp5SRMStegNet  # noqa: E402
from train_exp5 import (  # noqa: E402
    PAYLOADS,
    compute_multiclass_metrics,
    compute_subgroup_breakdowns_4class,
    pool_bag_logits_4class,
    save_confusion_matrix_plot,
    save_csv_rows,
)

SPLIT_MANIFEST = ROOT / "yeni_paket_split_manifest.csv"
DATA_ROOT = Path(r"C:\Users\ravza\Desktop\Mendeley_Yeni_Verı_Paketi")
CKPT_PATH = ROOT / "webapp" / "backend" / "weights" / "best_model_exp5.pt"
OUT_DIR = Path(__file__).resolve().parent


def load_test_records():
    records = []
    with SPLIT_MANIFEST.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["split"].strip() != "test":
                continue
            role = row["role"].strip()
            method = row["method"].strip()
            bin_label = int(row["label"])
            if role == "raw":
                assert method == "RAW" and bin_label == 0
            else:
                assert role == "stego" and method in ("LSB", "BPCS", "PVD") and bin_label == 1

            w, h = int(row["width"]), int(row["height"])
            assert w >= PATCH_SIZE and h >= PATCH_SIZE, f"<64px test görseli: {row}"
            fp = DATA_ROOT / row["file_path"]
            assert fp.is_file(), f"Test dosyası bulunamadı: {fp}"
            coords = get_patch_coords(w, h, mode="stride64_edge", patch_size=PATCH_SIZE)
            records.append({
                "file_path": row["file_path"],
                "full_path": str(fp),
                "raw_id": int(row["raw_id"]),
                "family_id": row["family_id"],
                "role": role,
                "label": CLASS_NAMES.index(method),
                "method": method,
                "payload": row["payload"].strip(),
                "domain": row["domain"].strip(),
                "width": w,
                "height": h,
                "patch_coords": coords,
            })

    assert len(records) == 1872, f"Beklenen 1872, bulunan: {len(records)}"
    assert sum(1 for r in records if r["method"] == "RAW") == 144
    assert sum(1 for r in records if r["method"] == "LSB") == 576
    assert sum(1 for r in records if r["method"] == "BPCS") == 576
    assert sum(1 for r in records if r["method"] == "PVD") == 576
    return records


def extract_image_patches(rec) -> torch.Tensor:
    with Image.open(rec["full_path"]) as im:
        rgb = im.convert("RGB") if im.mode != "RGB" else im
        arr = np.asarray(rgb, dtype=np.uint8)
    patches = []
    for c in rec["patch_coords"]:
        x0, y0, x1, y1 = c["box"]
        patch = arr[y0:y1, x0:x1, :]
        if patch.shape != (PATCH_SIZE, PATCH_SIZE, 3):
            raise RuntimeError(f"Beklenmeyen yama boyutu: {patch.shape}")
        patches.append(np.transpose(patch, (2, 0, 1)))
    return torch.from_numpy(np.stack(patches, axis=0)).float().div_(255.0)


def main():
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    device = torch.device("cpu")

    records = load_test_records()
    total_patches = sum(len(r["patch_coords"]) for r in records)
    print(f"Loaded {len(records)} test images | total_patches={total_patches} | device={device}")

    ckpt = torch.load(CKPT_PATH, map_location="cpu", weights_only=False)
    ckpt_epoch = int(ckpt.get("epoch", -1))
    srm_mode = str(ckpt.get("srm_mode", "groups3"))
    train_pooling = str(ckpt.get("train_pooling", "norm_lse"))
    assert srm_mode == "groups3" and train_pooling == "norm_lse"

    model = Exp5SRMStegNet(tlu_threshold=3.0, num_classes=len(CLASS_NAMES), srm_mode=srm_mode)
    model.load_state_dict(ckpt["model_state_dict"], strict=True)
    model.to(device)
    model.eval()

    chunk_size = 64
    bag_logits_list = []
    y_true = np.array([r["label"] for r in records], dtype=np.int64)

    with torch.inference_mode():
        for idx, rec in enumerate(records, 1):
            patches_t = extract_image_patches(rec)
            n_p = patches_t.shape[0]
            logits_chunks = []
            for start in range(0, n_p, chunk_size):
                batch = patches_t[start : start + chunk_size].to(device)
                logits_chunks.append(model(batch).detach().cpu())
            cat_logits = torch.cat(logits_chunks, dim=0)
            bag_logit = pool_bag_logits_4class(cat_logits, [n_p], method="norm_lse", lse_tau=1.0)[0]
            bag_logits_list.append(bag_logit.numpy())
            if idx % 200 == 0 or idx == len(records):
                print(f"  Evaluated {idx}/{len(records)} ({time.time() - t0:.1f}s)")

    bag_logits_np = np.stack(bag_logits_list, axis=0)
    metrics_dict = compute_multiclass_metrics(y_true, bag_logits_np)
    probs = metrics_dict["probs"]
    y_pred = metrics_dict["y_pred"]

    pool_pack = {"max": metrics_dict, "top2": metrics_dict, "norm_lse": metrics_dict}
    breakdowns = compute_subgroup_breakdowns_4class(records, y_true, pool_pack)["norm_lse"]

    # 1. test_predictions.csv & test_misclassified.csv
    pred_rows = []
    mis_rows = []
    for i, r in enumerate(records):
        yt = int(y_true[i])
        yp = int(y_pred[i])
        row = {
            "raw_id": r["raw_id"],
            "family_id": r["family_id"],
            "domain": r["domain"],
            "method": r["method"],
            "payload": r["payload"],
            "file_path": r["file_path"],
            "width": r["width"],
            "height": r["height"],
            "n_patches": len(r["patch_coords"]),
            "y_true": yt,
            "y_true_name": CLASS_NAMES[yt],
            "y_pred": yp,
            "y_pred_name": CLASS_NAMES[yp],
            "correct": int(yt == yp),
            "prob_raw": round(float(probs[i, 0]), 6),
            "prob_lsb": round(float(probs[i, 1]), 6),
            "prob_bpcs": round(float(probs[i, 2]), 6),
            "prob_pvd": round(float(probs[i, 3]), 6),
            "logit_raw": round(float(bag_logits_np[i, 0]), 6),
            "logit_lsb": round(float(bag_logits_np[i, 1]), 6),
            "logit_bpcs": round(float(bag_logits_np[i, 2]), 6),
            "logit_pvd": round(float(bag_logits_np[i, 3]), 6),
        }
        pred_rows.append(row)
        if yt != yp:
            mis_rows.append(row)

    save_csv_rows(OUT_DIR / "test_predictions.csv", pred_rows)
    if mis_rows:
        save_csv_rows(OUT_DIR / "test_misclassified.csv", mis_rows)
    else:
        with open(OUT_DIR / "test_misclassified.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(pred_rows[0].keys()))
            writer.writeheader()

    # 2. test_breakdowns.csv
    bd_rows = []
    for dom, v in breakdowns["by_domain"].items():
        bd_rows.append({
            "group_type": "domain",
            "group_name": dom,
            "n": v["n"],
            "accuracy": round(v["accuracy"], 6),
            "balanced_accuracy": round(v["balanced_accuracy"], 6),
            "macro_f1": round(v["macro_f1"], 6),
            "raw_recall": round(v["per_class_recall"]["RAW"], 6),
            "lsb_recall": round(v["per_class_recall"]["LSB"], 6),
            "bpcs_recall": round(v["per_class_recall"]["BPCS"], 6),
            "pvd_recall": round(v["per_class_recall"]["PVD"], 6),
        })
    for pay, v in breakdowns["by_payload_with_raw"].items():
        bd_rows.append({
            "group_type": "payload_with_raw",
            "group_name": pay,
            "n": v["n_total"],
            "accuracy": round(v["accuracy"], 6),
            "balanced_accuracy": round(v["balanced_accuracy"], 6),
            "macro_f1": round(v["macro_f1"], 6),
            "raw_recall": round(v["per_class"]["RAW"]["recall"], 6),
            "lsb_recall": round(v["per_class"]["LSB"]["recall"], 6),
            "bpcs_recall": round(v["per_class"]["BPCS"]["recall"], 6),
            "pvd_recall": round(v["per_class"]["PVD"]["recall"], 6),
        })
    for cell_key, v in breakdowns["by_payload_method"].items():
        bd_rows.append({
            "group_type": "payload_method",
            "group_name": cell_key,
            "n": v["n"],
            "accuracy": round(v["recall"], 6),
            "balanced_accuracy": "",
            "macro_f1": "",
            "raw_recall": round(v["recall"], 6) if v["method"] == "RAW" else "",
            "lsb_recall": round(v["recall"], 6) if v["method"] == "LSB" else "",
            "bpcs_recall": round(v["recall"], 6) if v["method"] == "BPCS" else "",
            "pvd_recall": round(v["recall"], 6) if v["method"] == "PVD" else "",
        })
    save_csv_rows(OUT_DIR / "test_breakdowns.csv", bd_rows)

    # 3. confusion_matrix_test.png
    save_confusion_matrix_plot(
        metrics_dict["confusion_matrix"],
        OUT_DIR / "confusion_matrix_test.png",
        title=f"[EXP5 Final Test] 4x4 Confusion Matrix (n={len(records)})",
    )

    # 4. test_metrics.json
    elapsed = round(time.time() - t0, 2)
    summary_metrics = {k: v for k, v in metrics_dict.items() if k not in ("y_pred", "probs")}
    payload = {
        "evaluation": "EXP5_FINAL_TEST",
        "model": "Exp5SRMStegNet",
        "srm_mode": srm_mode,
        "pooling": train_pooling,
        "lse_tau": 1.0,
        "patch_mode": "stride64_edge",
        "patch_size": PATCH_SIZE,
        "checkpoint_path": str(CKPT_PATH),
        "checkpoint_epoch": ckpt_epoch,
        "manifest_path": str(SPLIT_MANIFEST),
        "split": "test",
        "n_images": len(records),
        "n_patches": int(total_patches),
        "n_misclassified": len(mis_rows),
        "device": str(device),
        "elapsed_seconds": elapsed,
        "overall": summary_metrics,
        "breakdowns": breakdowns,
    }
    (OUT_DIR / "test_metrics.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print(
        f"DONE in {elapsed}s | Acc={summary_metrics['accuracy']:.6f} | "
        f"BAcc={summary_metrics['balanced_accuracy']:.6f} | MacroF1={summary_metrics['macro_f1']:.6f} | "
        f"OvR_AUC={summary_metrics['ovr_macro_roc_auc']:.6f} | Misclassified={len(mis_rows)}"
    )


if __name__ == "__main__":
    main()
