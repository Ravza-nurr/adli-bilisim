"""
EXP3 – SRMStegNet + MIL Eğitim ve Değerlendirme Modülü (train_exp3_srm_mil.py)
- Mevcut dataset_mil_v2.py dosyasını değiştirmeden doğrudan içe aktarır.
- MIL bag yapısını, raw_id bütünlüğünü ve stride64_edge koordinatlarını korur.
- Eğitimde yalnızca seçilen train_pooling kullanılır; doğrulamada aynı model çıktıları üzerinde
  Max (Top-1), Top-2 ve norm_lse pooling yöntemleri eşzamanlı değerlendirilir.
- Model seçimi: 0.5 * Balanced Accuracy + 0.5 * ROC-AUC.
- Test manifestine ve test görsellerine kesinlikle erişilmez.
"""

import csv
import json
import sys
import time
import math
import random
import collections
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, WeightedRandomSampler
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_recall_fscore_support,
    confusion_matrix,
    roc_auc_score,
)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Mevcut dataset_mil_v2.py'yi değiştirmeden bul ve içe aktar
_THIS_DIR = Path(__file__).resolve().parent
_CANDIDATE_V2_DIRS = [
    _THIS_DIR,
    _THIS_DIR.parent / "exp2_mil_raw_vs_stego",
    Path("/content/drive/MyDrive/YZM365_YENI_VERI_EXP2"),
    Path("/content/drive/MyDrive/YZM365_YENI_VERI_EXP3"),
]
for _d in _CANDIDATE_V2_DIRS:
    if (_d / "dataset_mil_v2.py").is_file() and str(_d) not in sys.path:
        sys.path.insert(0, str(_d))

from dataset_mil_v2 import (
    load_train_val_manifest,
    ManifestBagDataset,
    collate_mil_bags,
    PATCH_SIZE,
)
from model_srm_stegnet import SRMStegNet

POOLING_METHODS = ("max", "top2", "norm_lse")


def set_seed(seed: int = 42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False


def pool_bag_scores(patch_scores: torch.Tensor, bag_lengths, method: str = "max", lse_tau: float = 1.0):
    """
    patch_scores: (sum_k K_i,) -> STEGO lehine log-odds (z1 - z0)
    Not: Max ve Top-1 matematiksel olarak özdeştir ve tek yöntem ('max') altında temsil edilir.
    """
    assert method in POOLING_METHODS, f"Geçersiz pooling: {method}. Seçenekler: {POOLING_METHODS}"
    splits = torch.split(patch_scores, bag_lengths, dim=0)
    out_scores = []
    for sp in splits:
        k_len = sp.size(0)
        if method == "max":
            out_scores.append(torch.max(sp))
        elif method == "top2":
            m = min(2, k_len)
            topk_vals, _ = torch.topk(sp, k=m, dim=0)
            out_scores.append(topk_vals.mean())
        elif method == "norm_lse":
            out_scores.append(lse_tau * (torch.logsumexp(sp / lse_tau, dim=0) - math.log(k_len)))
    return torch.stack(out_scores, dim=0)


def compute_binary_metrics(y_true: np.ndarray, bag_scores: np.ndarray):
    probs_stego = 1.0 / (1.0 + np.exp(-np.clip(bag_scores, -40.0, 40.0)))
    y_pred = (probs_stego >= 0.5).astype(np.int64)

    acc = float(accuracy_score(y_true, y_pred))
    bacc = float(balanced_accuracy_score(y_true, y_pred))
    p_cls, r_cls, f_cls, sup_cls = precision_recall_fscore_support(
        y_true, y_pred, labels=[0, 1], zero_division=0
    )
    p_mac, r_mac, f_mac, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    roc_auc = float(roc_auc_score(y_true, probs_stego)) if len(np.unique(y_true)) == 2 else None
    pred_stego_rate = float(np.mean(y_pred == 1))
    sel_score = 0.5 * bacc + 0.5 * (roc_auc if roc_auc is not None else bacc)

    return {
        "accuracy": acc,
        "balanced_accuracy": bacc,
        "roc_auc": roc_auc,
        "macro_precision": float(p_mac),
        "macro_recall": float(r_mac),
        "macro_f1": float(f_mac),
        "raw_recall": float(r_cls[0]),
        "stego_recall": float(r_cls[1]),
        "pred_stego_rate": pred_stego_rate,
        "selection_score": float(sel_score),
        "per_class": {
            "RAW": {"precision": float(p_cls[0]), "recall": float(r_cls[0]), "f1": float(f_cls[0]), "support": int(sup_cls[0])},
            "STEGO": {"precision": float(p_cls[1]), "recall": float(r_cls[1]), "f1": float(f_cls[1]), "support": int(sup_cls[1])},
        },
        "confusion_matrix": cm.tolist(),
        "y_pred": y_pred,
        "prob_stego": probs_stego,
    }


def evaluate_all_poolings(model, val_loader, criterion, device, primary_pooling: str, lse_tau: float = 1.0):
    model.eval()
    all_patch_scores = []
    all_bag_lengths = []
    all_y = []

    with torch.no_grad():
        for all_patches, bag_lengths, bag_labels in val_loader:
            all_patches = all_patches.to(device, non_blocking=True)
            patch_logits = model(all_patches)
            patch_scores = (patch_logits[:, 1] - patch_logits[:, 0]).cpu()
            all_patch_scores.append(patch_scores)
            all_bag_lengths.extend(bag_lengths)
            all_y.extend(bag_labels.numpy().tolist())

    cat_scores = torch.cat(all_patch_scores, dim=0)
    y_true = np.array(all_y, dtype=np.int64)
    bag_lens_arr = np.array(all_bag_lengths, dtype=np.int64)

    pooling_results = {}
    for pm in POOLING_METHODS:
        pooled_t = pool_bag_scores(cat_scores, all_bag_lengths, method=pm, lse_tau=lse_tau)
        loss_val = float(criterion(pooled_t, torch.from_numpy(y_true).float()).item())
        m = compute_binary_metrics(y_true, pooled_t.numpy())
        m["loss"] = loss_val

        bag_size_bias = {}
        for grp_name, mask in [("n_patches_eq_1", bag_lens_arr == 1), ("n_patches_gt_1", bag_lens_arr > 1)]:
            if int(mask.sum()) == 0:
                continue
            sub_m = compute_binary_metrics(y_true[mask], pooled_t.numpy()[mask])
            bag_size_bias[grp_name] = {
                "n_images": int(mask.sum()),
                "raw_support": sub_m["per_class"]["RAW"]["support"],
                "stego_support": sub_m["per_class"]["STEGO"]["support"],
                "accuracy": sub_m["accuracy"],
                "balanced_accuracy": sub_m["balanced_accuracy"],
                "roc_auc": sub_m["roc_auc"],
                "raw_recall": sub_m["raw_recall"],
                "raw_fpr": float(1.0 - sub_m["raw_recall"]),
                "stego_recall": sub_m["stego_recall"],
                "pred_stego_rate": sub_m["pred_stego_rate"],
            }
        m["bag_size_bias"] = bag_size_bias
        pooling_results[pm] = m

    return y_true, pooling_results, pooling_results[primary_pooling]


def save_plots(history, best_cm, out_dir: Path, title_prefix: str = ""):
    epochs = [h["epoch"] for h in history]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8))

    axes[0].plot(epochs, [h["train_loss"] for h in history], marker="o", label="Train MIL Loss")
    axes[0].plot(epochs, [h["val_loss"] for h in history], marker="s", label="Val MIL Loss")
    axes[0].set_title(f"{title_prefix}SRM-MIL Loss Eğrileri")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("BCEWithLogits Loss")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    axes[1].plot(epochs, [h["val_balanced_accuracy"] for h in history], marker="o", label="Val Balanced Acc")
    axes[1].plot(epochs, [h["val_roc_auc"] if h["val_roc_auc"] is not None else 0.5 for h in history], marker="^", label="Val ROC-AUC")
    axes[1].plot(epochs, [h["val_macro_f1"] for h in history], marker="d", linestyle="--", label="Val Macro F1")
    axes[1].plot(epochs, [h["val_pred_stego_rate"] for h in history], marker="x", linestyle=":", label="Val Pred STEGO Rate")
    axes[1].set_title(f"{title_prefix}Validation Dengeli Metrikler")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Skor / Oran")
    axes[1].set_ylim(0.0, 1.05)
    axes[1].grid(True, alpha=0.3)
    axes[1].legend()

    plt.tight_layout()
    plt.savefig(out_dir / "loss_accuracy_curves.png", dpi=150)
    plt.close(fig)

    cm = np.array(best_cm)
    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    im = ax.imshow(cm, interpolation="nearest", cmap=plt.cm.Blues)
    ax.figure.colorbar(im, ax=ax)
    classes = ["RAW (0)", "STEGO (1)"]
    ax.set(
        xticks=[0, 1],
        yticks=[0, 1],
        xticklabels=classes,
        yticklabels=classes,
        ylabel="Gerçek Sınıf",
        xlabel="Tahmin Edilen Sınıf",
        title=f"{title_prefix}SRM-MIL Confusion Matrix",
    )
    thresh = cm.max() / 2.0 if cm.max() > 0 else 0.5
    for i in range(2):
        for j in range(2):
            ax.text(
                j, i, f"{cm[i, j]}",
                ha="center", va="center",
                color="white" if cm[i, j] > thresh else "black",
                fontsize=13, fontweight="bold",
            )
    plt.tight_layout()
    plt.savefig(out_dir / "confusion_matrix.png", dpi=150)
    plt.close(fig)


def _select_smoke_subset_by_raw_id(records, n_raw_ids: int, seed: int = 42):
    rng = random.Random(seed)
    by_id = collections.defaultdict(list)
    for r in records:
        by_id[r["raw_id"]].append(r)

    ids_64 = sorted(rid for rid, items in by_id.items() if items[0]["width"] == 64 and items[0]["height"] == 64)
    ids_gt = sorted(rid for rid, items in by_id.items() if items[0]["width"] > 64 or items[0]["height"] > 64)
    rng.shuffle(ids_64)
    rng.shuffle(ids_gt)

    chosen = []
    if ids_64:
        chosen.extend(ids_64[:max(2, min(len(ids_64), n_raw_ids // 4))])
    chosen.extend(ids_gt[:max(0, n_raw_ids - len(chosen))])

    out = []
    for rid in chosen:
        out.extend(by_id[rid])
    return out


def _select_balanced_smoke_subset_by_domain(records, n_per_domain: int, seed: int = 42):
    rng = random.Random(seed)
    by_domain = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in records:
        by_domain[r["domain"]][r["raw_id"]].append(r)

    chosen_ids = []
    chosen_by_domain = {}
    for dom in ("SSC_android_icon", "BCC_pokemon", "Gray", "FC_full_color"):
        rids = sorted(by_domain[dom].keys())
        assert len(rids) >= n_per_domain, (
            f"Domain={dom} için yeterli raw_id yok: {len(rids)} < {n_per_domain}"
        )
        rng.shuffle(rids)
        picked = sorted(rids[:n_per_domain])
        chosen_by_domain[dom] = picked
        chosen_ids.extend(picked)

    out = []
    for dom in ("SSC_android_icon", "BCC_pokemon", "Gray", "FC_full_color"):
        for rid in chosen_by_domain[dom]:
            items = by_domain[dom][rid]
            assert len(items) == 13, f"raw_id={rid} için 13 görsel bekleniyordu, {len(items)} bulundu."
            out.extend(items)
    return out, chosen_by_domain


def _summarize_records_distribution(records):
    raw_recs = [r for r in records if r["label"] == 0]
    return {
        "total_images": len(records),
        "unique_raw_ids": sorted({r["raw_id"] for r in records}),
        "unique_family_ids": sorted({r["family_id"] for r in records}),
        "raw_count": len(raw_recs),
        "stego_count": len(records) - len(raw_recs),
        "by_domain_total": dict(collections.Counter(r["domain"] for r in records)),
        "by_domain_raw_ids": {
            dom: sorted({r["raw_id"] for r in records if r["domain"] == dom})
            for dom in ("SSC_android_icon", "BCC_pokemon", "Gray", "FC_full_color")
        },
        "by_method": dict(collections.Counter(r["method"] for r in records)),
        "by_payload": dict(collections.Counter(r["payload"] for r in records)),
    }


def run_exp3_srm_experiment(
    manifest_path: Path,
    data_root: Path,
    out_dir: Path,
    patch_mode: str = "stride64_edge",
    train_pooling: str = "max",
    tlu_threshold: float = 3.0,
    lse_tau: float = 1.0,
    seed: int = 42,
    patch_size: int = PATCH_SIZE,
    batch_size: int = 16,
    sampler_num_bags: int = 4032,
    max_epochs: int = 25,
    patience: int = 7,
    lr: float = 1e-3,
    weight_decay: float = 1e-4,
    smoke_test: bool = False,
    smoke_balanced: bool = False,
    smoke_epochs: int = 5,
    require_gpu: bool = True,
):
    assert train_pooling in POOLING_METHODS
    set_seed(seed)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if require_gpu and not torch.cuda.is_available():
        raise RuntimeError("GPU bulunamadı! Colab Runtime -> Change runtime type -> GPU seçin.")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    device_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu"

    t_start = time.time()
    train_recs, val_recs, filtered_small = load_train_val_manifest(
        manifest_path, data_root, patch_mode=patch_mode, min_size=patch_size
    )

    smoke_subset_info = None
    if smoke_balanced:
        train_recs, tr_dom_ids = _select_balanced_smoke_subset_by_domain(train_recs, n_per_domain=3, seed=seed)
        val_recs, va_dom_ids = _select_balanced_smoke_subset_by_domain(val_recs, n_per_domain=2, seed=seed)
        assert len({r["raw_id"] for r in train_recs} & {r["raw_id"] for r in val_recs}) == 0
        assert len({r["family_id"] for r in train_recs} & {r["family_id"] for r in val_recs}) == 0
        max_epochs = min(int(smoke_epochs), 5)
        sampler_num_bags = 96
        smoke_subset_info = {
            "type": "domain_balanced_3_train_2_val",
            "train_raw_ids_by_domain": tr_dom_ids,
            "val_raw_ids_by_domain": va_dom_ids,
            "train_distribution": _summarize_records_distribution(train_recs),
            "val_distribution": _summarize_records_distribution(val_recs),
        }
    elif smoke_test:
        train_recs = _select_smoke_subset_by_raw_id(train_recs, n_raw_ids=12, seed=seed)
        val_recs = _select_smoke_subset_by_raw_id(val_recs, n_raw_ids=8, seed=seed)
        max_epochs = 2
        sampler_num_bags = 96

    train_ds = ManifestBagDataset(train_recs, patch_size=patch_size, split_name="train")
    val_ds = ManifestBagDataset(val_recs, patch_size=patch_size, split_name="validation")

    bag_cls_counts = np.bincount(train_ds.labels, minlength=2)
    bag_weights = np.where(train_ds.labels == 0, 1.0 / bag_cls_counts[0], 1.0 / bag_cls_counts[1])
    gen = torch.Generator()
    gen.manual_seed(seed)
    sampler = WeightedRandomSampler(
        weights=torch.from_numpy(bag_weights).double(),
        num_samples=sampler_num_bags,
        replacement=True,
        generator=gen,
    )

    pin = torch.cuda.is_available()
    train_loader = DataLoader(
        train_ds, batch_size=batch_size, sampler=sampler, collate_fn=collate_mil_bags, num_workers=0, pin_memory=pin
    )
    val_loader = DataLoader(
        val_ds, batch_size=batch_size, shuffle=False, collate_fn=collate_mil_bags, num_workers=0, pin_memory=pin
    )

    model = SRMStegNet(tlu_threshold=tlu_threshold, num_classes=2).to(device)
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    frozen_params = total_params - trainable_params

    # Şekil kontrolü (ilk batch'ten tek örnek tensör ile)
    with torch.no_grad():
        sample_p, _, _ = next(iter(val_loader))
        _, shape_trace = model(sample_p[:min(4, sample_p.size(0))].to(device), return_shapes=True)

    criterion = nn.BCEWithLogitsLoss()
    optimizer = torch.optim.AdamW(
        [p for p in model.parameters() if p.requires_grad],
        lr=lr,
        weight_decay=weight_decay,
    )
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="max", factor=0.5, patience=3
    )

    best_sel_score = -1.0
    best_epoch = 0
    best_all_poolings = None
    best_primary = None
    best_y_true = None
    no_improve = 0
    history = []
    pooling_history = []

    is_smoke = smoke_test or smoke_balanced
    print(
        f"[EXP3 SRM {'BALANCED SMOKE' if smoke_balanced else ('SMOKE TEST' if smoke_test else 'TAM EĞİTİM')}] "
        f"mode={patch_mode} train_pool={train_pooling} T={tlu_threshold} "
        f"| Device={device} ({device_name}) | Params(train={trainable_params}, frozen_srm={frozen_params}) "
        f"| Train bags={len(train_ds)} (patches={int(train_ds.bag_lengths.sum())}) "
        f"| Val bags={len(val_ds)} (patches={int(val_ds.bag_lengths.sum())})"
    )

    if torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats(device)

    for epoch in range(1, max_epochs + 1):
        ep_t0 = time.time()
        model.train()
        tr_loss_sum = 0.0
        tr_correct = 0
        tr_total = 0

        for all_patches, bag_lengths, bag_labels in train_loader:
            all_patches = all_patches.to(device, non_blocking=True)
            bag_labels = bag_labels.to(device, non_blocking=True)

            optimizer.zero_grad()
            patch_logits = model(all_patches)
            patch_scores = patch_logits[:, 1] - patch_logits[:, 0]
            bag_scores = pool_bag_scores(patch_scores, bag_lengths, method=train_pooling, lse_tau=lse_tau)
            loss = criterion(bag_scores, bag_labels.float())
            loss.backward()
            optimizer.step()

            preds = (bag_scores >= 0.0).long()
            bs = bag_labels.size(0)
            tr_loss_sum += loss.item() * bs
            tr_correct += int((preds == bag_labels).sum().item())
            tr_total += bs

        tr_loss = tr_loss_sum / tr_total
        tr_acc = tr_correct / tr_total

        y_true_v, all_poolings, primary = evaluate_all_poolings(
            model, val_loader, criterion, device, primary_pooling=train_pooling, lse_tau=lse_tau
        )
        cur_lr = float(optimizer.param_groups[0]["lr"])
        scheduler.step(primary["selection_score"])
        ep_dt = time.time() - ep_t0

        row = {
            "epoch": epoch,
            "train_loss": round(tr_loss, 6),
            "train_acc": round(tr_acc, 6),
            "val_loss": round(primary["loss"], 6),
            "val_accuracy": round(primary["accuracy"], 6),
            "val_balanced_accuracy": round(primary["balanced_accuracy"], 6),
            "val_roc_auc": round(primary["roc_auc"], 6) if primary["roc_auc"] is not None else None,
            "val_macro_f1": round(primary["macro_f1"], 6),
            "val_raw_recall": round(primary["raw_recall"], 6),
            "val_stego_recall": round(primary["stego_recall"], 6),
            "val_pred_stego_rate": round(primary["pred_stego_rate"], 6),
            "val_selection_score": round(primary["selection_score"], 6),
            "lr": cur_lr,
            "epoch_seconds": round(ep_dt, 2),
        }
        history.append(row)
        for pm in POOLING_METHODS:
            pm_m = all_poolings[pm]
            pooling_history.append({
                "epoch": epoch,
                "pooling": pm,
                "train_loss": round(tr_loss, 6),
                "val_loss": round(pm_m["loss"], 6),
                "accuracy": round(pm_m["accuracy"], 6),
                "balanced_accuracy": round(pm_m["balanced_accuracy"], 6),
                "roc_auc": round(pm_m["roc_auc"], 6) if pm_m["roc_auc"] is not None else None,
                "macro_f1": round(pm_m["macro_f1"], 6),
                "raw_recall": round(pm_m["raw_recall"], 6),
                "stego_recall": round(pm_m["stego_recall"], 6),
                "pred_stego_rate": round(pm_m["pred_stego_rate"], 6),
                "selection_score": round(pm_m["selection_score"], 6),
            })
        print(
            f"Epoch {epoch:02d}/{max_epochs} ({ep_dt:.1f}s) | tr_loss={tr_loss:.4f} | "
            f"val_bacc={primary['balanced_accuracy']:.4f} val_auc={primary['roc_auc'] or 0:.4f} "
            f"val_f1={primary['macro_f1']:.4f} (RAW_R={primary['raw_recall']:.4f}, STEGO_R={primary['stego_recall']:.4f}, pred_STEGO%={100*primary['pred_stego_rate']:.1f}%)",
            flush=True,
        )

        if primary["selection_score"] > best_sel_score + 1e-6:
            best_sel_score = primary["selection_score"]
            best_epoch = epoch
            best_all_poolings = all_poolings
            best_primary = primary
            best_y_true = y_true_v
            no_improve = 0
            torch.save(
                {
                    "epoch": epoch,
                    "model_state_dict": model.state_dict(),
                    "seed": seed,
                    "patch_mode": patch_mode,
                    "train_pooling": train_pooling,
                    "tlu_threshold": tlu_threshold,
                    "selection_score": best_sel_score,
                    "balanced_accuracy": primary["balanced_accuracy"],
                    "roc_auc": primary["roc_auc"],
                },
                out_dir / "best_model.pt",
            )
        else:
            no_improve += 1
            if not is_smoke and epoch >= 6 and no_improve >= patience:
                print(f"Early stopping tetiklendi (epoch={epoch}, best_epoch={best_epoch}).")
                break

    total_seconds = time.time() - t_start
    peak_vram_mb = (
        round(torch.cuda.max_memory_allocated(device) / (1024 ** 2), 2)
        if torch.cuda.is_available()
        else None
    )

    with (out_dir / "history.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(history[0].keys()))
        writer.writeheader()
        writer.writerows(history)

    with (out_dir / "pooling_history.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(pooling_history[0].keys()))
        writer.writeheader()
        writer.writerows(pooling_history)

    with (out_dir / "val_predictions.csv").open("w", encoding="utf-8", newline="") as f:
        fieldnames = [
            "file_path", "raw_id", "family_id", "domain", "method", "payload", "n_patches", "y_true",
            "pred_max", "prob_max", "pred_top2", "prob_top2", "pred_norm_lse", "prob_norm_lse"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for i, r in enumerate(val_recs):
            writer.writerow({
                "file_path": r["file_path"],
                "raw_id": r["raw_id"],
                "family_id": r["family_id"],
                "domain": r["domain"],
                "method": r["method"],
                "payload": r["payload"],
                "n_patches": len(r["patch_coords"]),
                "y_true": int(best_y_true[i]),
                "pred_max": int(best_all_poolings["max"]["y_pred"][i]),
                "prob_max": round(float(best_all_poolings["max"]["prob_stego"][i]), 6),
                "pred_top2": int(best_all_poolings["top2"]["y_pred"][i]),
                "prob_top2": round(float(best_all_poolings["top2"]["prob_stego"][i]), 6),
                "pred_norm_lse": int(best_all_poolings["norm_lse"]["y_pred"][i]),
                "prob_norm_lse": round(float(best_all_poolings["norm_lse"]["prob_stego"][i]), 6),
            })

    pooling_summary = {
        pm: {k: v for k, v in m.items() if k not in ("y_pred", "prob_stego")}
        for pm, m in best_all_poolings.items()
    }

    # Yöntem ve kaynak grubu kırılımı (primary pooling üzerinden)
    yp_primary = best_primary["y_pred"]
    pr_primary = best_primary["prob_stego"]
    by_method = {}
    for mth in ["RAW", "LSB", "PVD", "BPCS"]:
        idx = [i for i, r in enumerate(val_recs) if r["method"] == mth]
        if idx:
            by_method[mth] = {
                "n": len(idx),
                "acc": float(accuracy_score(best_y_true[idx], yp_primary[idx])),
                "mean_prob_stego": float(np.mean(pr_primary[idx])),
            }

    by_domain = {}
    for dom in ["SSC_android_icon", "BCC_pokemon", "Gray", "FC_full_color"]:
        idx = [i for i, r in enumerate(val_recs) if r["domain"] == dom]
        if idx:
            yt_d, yp_d, pr_d = best_y_true[idx], yp_primary[idx], pr_primary[idx]
            by_domain[dom] = {
                "n": len(idx),
                "balanced_accuracy": float(balanced_accuracy_score(yt_d, yp_d)),
                "roc_auc": float(roc_auc_score(yt_d, pr_d)) if len(np.unique(yt_d)) == 2 else None,
            }

    by_domain_all_poolings = {}
    for pm in POOLING_METHODS:
        yp_pm = best_all_poolings[pm]["y_pred"]
        pr_pm = best_all_poolings[pm]["prob_stego"]
        by_domain_all_poolings[pm] = {}
        for dom in ["SSC_android_icon", "BCC_pokemon", "Gray", "FC_full_color"]:
            idx = [i for i, r in enumerate(val_recs) if r["domain"] == dom]
            if idx:
                yt_d, yp_d, pr_d = best_y_true[idx], yp_pm[idx], pr_pm[idx]
                p_m, r_m, f_m, _ = precision_recall_fscore_support(yt_d, yp_d, average="macro", zero_division=0)
                by_domain_all_poolings[pm][dom] = {
                    "n": len(idx),
                    "balanced_accuracy": float(balanced_accuracy_score(yt_d, yp_d)),
                    "roc_auc": float(roc_auc_score(yt_d, pr_d)) if len(np.unique(yt_d)) == 2 else None,
                    "macro_f1": float(f_m),
                    "raw_recall": float(np.mean(yp_d[yt_d == 0] == 0)),
                    "stego_recall": float(np.mean(yp_d[yt_d == 1] == 1)),
                    "pred_stego_rate": float(np.mean(yp_d == 1)),
                }

    config = {
        "experiment": "exp3_srm_mil",
        "mode": "smoke_balanced" if smoke_balanced else ("smoke_test" if smoke_test else "full_training"),
        "model": "SRMStegNet",
        "total_params": total_params,
        "trainable_params": trainable_params,
        "frozen_srm_params": frozen_params,
        "tlu_threshold": tlu_threshold,
        "seed": seed,
        "device": device_name,
        "patch_mode": patch_mode,
        "train_pooling": train_pooling,
        "lse_tau": lse_tau,
        "selection_criterion": "0.5 * balanced_accuracy + 0.5 * roc_auc",
        "optimizer": "AdamW",
        "lr": lr,
        "weight_decay": weight_decay,
        "sampler": f"WeightedRandomSampler(bag-level, num_samples={sampler_num_bags})",
        "batch_size_bags": batch_size,
        "max_epochs": max_epochs,
        "patience": patience,
        "peak_vram_mb": peak_vram_mb,
        "shape_trace": shape_trace,
        "test_accessed": False,
    }
    (out_dir / "config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")

    metrics = {
        "config": config,
        "train_bags": len(train_recs),
        "train_patches": int(train_ds.bag_lengths.sum()),
        "val_bags": len(val_recs),
        "val_patches": int(val_ds.bag_lengths.sum()),
        "filtered_small_images": {"train": len(filtered_small["train"]), "validation": len(filtered_small["validation"])},
        "epochs_completed": len(history),
        "best_epoch": best_epoch,
        "total_training_seconds": round(total_seconds, 2),
        "primary_validation": pooling_summary[train_pooling],
        "pooling_comparison_same_outputs": pooling_summary,
        "validation_by_method": by_method,
        "validation_by_domain": by_domain,
        "validation_by_domain_all_poolings": by_domain_all_poolings,
        "smoke_subset_info": smoke_subset_info,
    }
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    prefix = f"[EXP3 SRM {patch_mode}/{train_pooling}] "
    save_plots(history, best_primary["confusion_matrix"], out_dir, title_prefix=prefix)
    return metrics
