"""
Deney 2 – Görüntü Seviyesinde MIL (RAW vs STEGO İkili Sınıflandırma)
- MiniStegNet mimarisi Deney 1 ile birebir aynıdır (henüz SRM/high-pass filtre eklenmemiştir).
- Her görsel (1 veya 9 adet 64x64 yama) tek bir bag olarak işlenir.
- Tüm yamalar MiniStegNet'ten geçirilir; her yama için STEGO log-odds skoru (z_1 - z_0) elde edilir.
- Görüntü seviyesinde MIL max pooling uygulanır:
    s_bag = max_{k=1..K_i} (z_{k,1} - z_{k,0})
  Not: sigmoid(z_{k,1} - z_{k,0}) = softmax(z_k)[1] olduğundan, logit farkı üzerinden max pooling
  yapmak en yüksek STEGO olasılıklı yamayı seçmekle matematiksel olarak özdeştir ve BCEWithLogitsLoss
  ile sayısal kararlılık sağlar.
- Eğitimde WeightedRandomSampler doğrudan görüntü/bag seviyesinde RAW:STEGO = 1:12 dengesini kurar.
- Validation aşamasında dağılım değiştirilmez (144 RAW / 1728 STEGO) ve aynı MIL max pooling kullanılır.
- Ayrıca 1-yamalı (64x64) ve 9-yamalı (>64x64) görseller arasındaki potansiyel max-pooling yanlılığı
  ayrı alt grup metrikleriyle raporlanır.
"""

import csv
import json
import time
import random
import collections
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, WeightedRandomSampler
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    confusion_matrix,
)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from dataset_mil_loader import (
    load_train_val_manifest,
    ManifestBagDataset,
    collate_mil_bags,
    PATCH_SIZE,
)


def set_seed(seed: int = 42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False


class MiniStegNet(nn.Module):
    """Deney 1 ile birebir aynı CNN mimarisi."""

    def __init__(self, in_channels: int = 3, num_classes: int = 2):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(in_channels, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),

            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),

            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),

            nn.AdaptiveAvgPool2d((1, 1)),
        )
        self.classifier = nn.Sequential(
            nn.Linear(128, 64),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(64, num_classes),
        )

    def forward(self, x):
        feat = self.features(x)
        feat = feat.view(feat.size(0), -1)
        return self.classifier(feat)


def mil_max_pool_logits(patch_logits: torch.Tensor, bag_lengths):
    """
    patch_logits: (sum_k K_i, 2)
    Her yamanın STEGO lehine log-odds skoru: s_k = z_{k,1} - z_{k,0}.
    Her bag için: s_bag = max_k s_k, ayrıca kazanan yama indeksi döndürülür.
    """
    patch_scores = patch_logits[:, 1] - patch_logits[:, 0]
    splits = torch.split(patch_scores, bag_lengths, dim=0)
    bag_scores = []
    argmax_indices = []
    for sp in splits:
        val, idx = torch.max(sp, dim=0)
        bag_scores.append(val)
        argmax_indices.append(int(idx.item()))
    return torch.stack(bag_scores, dim=0), argmax_indices


def evaluate_mil(model, val_loader, val_ds: ManifestBagDataset, criterion, device):
    model.eval()
    total_loss = 0.0
    total_n = 0
    all_y = []
    all_preds = []
    all_probs_stego = []
    all_win_patch_pos = []

    img_offset = 0
    with torch.no_grad():
        for all_patches, bag_lengths, bag_labels in val_loader:
            all_patches = all_patches.to(device, non_blocking=True)
            bag_labels = bag_labels.to(device, non_blocking=True)

            patch_logits = model(all_patches)
            bag_scores, win_indices = mil_max_pool_logits(patch_logits, bag_lengths)
            loss = criterion(bag_scores, bag_labels.float())

            probs_stego = torch.sigmoid(bag_scores)
            preds = (probs_stego >= 0.5).long()

            bs = bag_labels.size(0)
            total_loss += loss.item() * bs
            total_n += bs
            all_y.extend(bag_labels.cpu().numpy().tolist())
            all_preds.extend(preds.cpu().numpy().tolist())
            all_probs_stego.extend(probs_stego.cpu().numpy().tolist())

            for local_i, w_idx in enumerate(win_indices):
                rec = val_ds.records[img_offset + local_i]
                all_win_patch_pos.append(rec["patch_coords"][w_idx]["pos_name"])
            img_offset += bs

    y_true = np.array(all_y, dtype=np.int64)
    y_pred = np.array(all_preds, dtype=np.int64)
    p_stego = np.array(all_probs_stego, dtype=np.float64)
    p_raw = 1.0 - p_stego

    acc = float(accuracy_score(y_true, y_pred))
    p_cls, r_cls, f_cls, sup_cls = precision_recall_fscore_support(
        y_true, y_pred, labels=[0, 1], zero_division=0
    )
    p_mac, r_mac, f_mac, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])

    return {
        "loss": float(total_loss / total_n),
        "acc": acc,
        "macro_precision": float(p_mac),
        "macro_recall": float(r_mac),
        "macro_f1": float(f_mac),
        "per_class": {
            "RAW": {"precision": float(p_cls[0]), "recall": float(r_cls[0]), "f1": float(f_cls[0]), "support": int(sup_cls[0])},
            "STEGO": {"precision": float(p_cls[1]), "recall": float(r_cls[1]), "f1": float(f_cls[1]), "support": int(sup_cls[1])},
        },
        "confusion_matrix": cm.tolist(),
        "y_true": y_true,
        "y_pred": y_pred,
        "prob_raw": p_raw,
        "prob_stego": p_stego,
        "winning_patch_pos": all_win_patch_pos,
    }


def save_plots(history, best_cm, out_dir: Path, title_prefix: str = ""):
    epochs = [h["epoch"] for h in history]
    tr_loss = [h["train_loss"] for h in history]
    va_loss = [h["val_loss"] for h in history]
    tr_acc = [h["train_acc"] for h in history]
    va_acc = [h["val_acc"] for h in history]
    va_f1 = [h["val_macro_f1"] for h in history]

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    axes[0].plot(epochs, tr_loss, marker="o", label="Train MIL Loss (Balanced Bags)")
    axes[0].plot(epochs, va_loss, marker="s", label="Validation MIL Loss (1:12)")
    axes[0].set_title(f"{title_prefix}MIL Eğitim ve Validation Loss")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("BCEWithLogits Loss (Bag Max-Pool)")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    axes[1].plot(epochs, tr_acc, marker="o", label="Train Bag Accuracy (Balanced)")
    axes[1].plot(epochs, va_acc, marker="s", label="Validation Bag Accuracy (1:12)")
    axes[1].plot(epochs, va_f1, marker="^", linestyle="--", label="Validation Macro F1")
    axes[1].set_title(f"{title_prefix}MIL Eğitim ve Validation Accuracy / Macro F1")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Skor")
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
        title=f"{title_prefix}MIL Validation Confusion Matrix",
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
    ids = sorted(by_id.keys())
    rng.shuffle(ids)
    out = []
    for rid in ids[:n_raw_ids]:
        out.extend(by_id[rid])
    return out


def run_mil_experiment(
    manifest_path: Path,
    data_root: Path,
    out_dir: Path,
    seed: int = 42,
    patch_size: int = PATCH_SIZE,
    batch_size: int = 32,            # 32 bag (~256 yama / batch)
    sampler_num_bags: int = 4032,    # Her epoch dengeli ~2016 RAW bag + ~2016 STEGO bag (6 x 672)
    max_epochs: int = 20,
    patience: int = 6,
    lr: float = 1e-3,
    smoke_test: bool = False,
    require_gpu: bool = True,
):
    set_seed(seed)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if require_gpu and not torch.cuda.is_available():
        raise RuntimeError("GPU bulunamadı! Colab Runtime -> Change runtime type -> GPU seçin veya require_gpu=False yapın.")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    device_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu"

    t_start = time.time()
    train_recs, val_recs, skipped_test, filtered_small = load_train_val_manifest(
        manifest_path, data_root, min_size=patch_size
    )

    if smoke_test:
        train_recs = _select_smoke_subset_by_raw_id(train_recs, n_raw_ids=16, seed=seed)
        val_recs = _select_smoke_subset_by_raw_id(val_recs, n_raw_ids=8, seed=seed)
        max_epochs = 2
        sampler_num_bags = 128

    print(
        f"[{'MIL SMOKE TEST' if smoke_test else 'MIL TAM EĞİTİM'}] Device: {device} ({device_name}) | "
        f"Train bags: {len(train_recs)} | Val bags: {len(val_recs)} | "
        f"Filtered <{patch_size}px: train={len(filtered_small['train'])}, val={len(filtered_small['validation'])} | "
        f"Skipped test rows: {skipped_test}"
    )

    t_load0 = time.time()
    train_ds = ManifestBagDataset(train_recs, patch_size=patch_size, split_name="train")
    val_ds = ManifestBagDataset(val_recs, patch_size=patch_size, split_name="validation")
    print(
        f"MIL bag'ler belleğe yüklendi ({time.time() - t_load0:.1f}s) | "
        f"Train bags={len(train_ds)} (patches={int(train_ds.bag_lengths.sum())}) | "
        f"Val bags={len(val_ds)} (patches={int(val_ds.bag_lengths.sum())})"
    )

    # Görüntü/Bag seviyesinde WeightedRandomSampler (RAW:STEGO = 1:12 dengelenir; 1 vs 9 yama farkı burada çarpan oluşturmaz)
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

    model = MiniStegNet(in_channels=3, num_classes=2).to(device)
    param_count = sum(p.numel() for p in model.parameters())
    criterion = nn.BCEWithLogitsLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="max", factor=0.5, patience=3
    )

    best_macro_f1 = -1.0
    best_epoch = 0
    best_val_res = None
    no_improve = 0
    history = []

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
            bag_scores, _ = mil_max_pool_logits(patch_logits, bag_lengths)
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

        val_res = evaluate_mil(model, val_loader, val_ds, criterion, device)
        cur_lr = float(optimizer.param_groups[0]["lr"])
        scheduler.step(val_res["macro_f1"])
        ep_dt = time.time() - ep_t0

        row = {
            "epoch": epoch,
            "train_loss": round(tr_loss, 6),
            "train_acc": round(tr_acc, 6),
            "val_loss": round(val_res["loss"], 6),
            "val_acc": round(val_res["acc"], 6),
            "val_macro_precision": round(val_res["macro_precision"], 6),
            "val_macro_recall": round(val_res["macro_recall"], 6),
            "val_macro_f1": round(val_res["macro_f1"], 6),
            "lr": cur_lr,
            "epoch_seconds": round(ep_dt, 2),
        }
        history.append(row)
        print(
            f"Epoch {epoch:02d}/{max_epochs} ({ep_dt:.1f}s) | "
            f"tr_loss={tr_loss:.4f} tr_acc={tr_acc:.4f} | "
            f"val_loss={val_res['loss']:.4f} val_acc={val_res['acc']:.4f} "
            f"val_macro_f1={val_res['macro_f1']:.4f} (RAW_R={val_res['per_class']['RAW']['recall']:.4f}, STEGO_R={val_res['per_class']['STEGO']['recall']:.4f})",
            flush=True,
        )

        if val_res["macro_f1"] > best_macro_f1 + 1e-6:
            best_macro_f1 = val_res["macro_f1"]
            best_epoch = epoch
            best_val_res = val_res
            no_improve = 0
            torch.save(
                {
                    "epoch": epoch,
                    "model_state_dict": model.state_dict(),
                    "seed": seed,
                    "patch_size": patch_size,
                    "mil_pooling": "max_over_stego_log_odds",
                    "val_macro_f1": best_macro_f1,
                    "val_acc": val_res["acc"],
                    "device_trained": device_name,
                },
                out_dir / "best_model.pt",
            )
        else:
            no_improve += 1
            if not smoke_test and epoch >= 6 and no_improve >= patience:
                print(f"Early stopping tetiklendi (epoch={epoch}, best_epoch={best_epoch}, best_val_macro_f1={best_macro_f1:.4f}).")
                break

    total_seconds = time.time() - t_start

    with (out_dir / "history.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(history[0].keys()))
        writer.writeheader()
        writer.writerows(history)

    with (out_dir / "val_predictions.csv").open("w", encoding="utf-8", newline="") as f:
        fieldnames = [
            "file_path", "raw_id", "family_id", "domain", "method", "payload",
            "n_patches", "winning_patch_pos", "y_true", "y_pred", "prob_raw", "prob_stego"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r, wpos, yt, yp, pr, ps in zip(
            val_recs,
            best_val_res["winning_patch_pos"],
            best_val_res["y_true"],
            best_val_res["y_pred"],
            best_val_res["prob_raw"],
            best_val_res["prob_stego"],
        ):
            writer.writerow({
                "file_path": r["file_path"],
                "raw_id": r["raw_id"],
                "family_id": r["family_id"],
                "domain": r["domain"],
                "method": r["method"],
                "payload": r["payload"],
                "n_patches": len(r["patch_coords"]),
                "winning_patch_pos": wpos,
                "y_true": int(yt),
                "y_pred": int(yp),
                "prob_raw": round(float(pr), 6),
                "prob_stego": round(float(ps), 6),
            })

    y_true_v = best_val_res["y_true"]
    y_pred_v = best_val_res["y_pred"]

    # Yama sayısına (1 vs 9) göre olası max-pooling yanlılığı analizi
    by_bag_size = {}
    for k_cnt in sorted(set(int(x) for x in val_ds.bag_lengths)):
        idx = [i for i, r in enumerate(val_recs) if len(r["patch_coords"]) == k_cnt]
        yt_k, yp_k = y_true_v[idx], y_pred_v[idx]
        _, _, f_k, _ = precision_recall_fscore_support(yt_k, yp_k, average="macro", zero_division=0)
        p_c, r_c, _, _ = precision_recall_fscore_support(yt_k, yp_k, labels=[0, 1], zero_division=0)
        cm_k = confusion_matrix(yt_k, yp_k, labels=[0, 1])
        by_bag_size[f"n_patches_{k_cnt}"] = {
            "n_images": len(idx),
            "acc": float(accuracy_score(yt_k, yp_k)),
            "macro_f1": float(f_k),
            "raw_recall": float(r_c[0]),
            "raw_false_positive_rate": float(1.0 - r_c[0]),
            "stego_recall": float(r_c[1]),
            "confusion_matrix": cm_k.tolist(),
        }

    by_domain = {}
    for dom in ["SSC_android_icon", "BCC_pokemon", "Gray", "FC_full_color"]:
        idx = [i for i, r in enumerate(val_recs) if r["domain"] == dom]
        if not idx:
            continue
        yt_d, yp_d = y_true_v[idx], y_pred_v[idx]
        _, _, f_d, _ = precision_recall_fscore_support(yt_d, yp_d, average="macro", zero_division=0)
        _, r_c, _, _ = precision_recall_fscore_support(yt_d, yp_d, labels=[0, 1], zero_division=0)
        by_domain[dom] = {
            "n": len(idx),
            "acc": float(accuracy_score(yt_d, yp_d)),
            "macro_f1": float(f_d),
            "raw_recall": float(r_c[0]),
            "stego_recall": float(r_c[1]),
        }

    by_method = {}
    for mth in ["RAW", "LSB", "PVD", "BPCS"]:
        idx = [i for i, r in enumerate(val_recs) if r["method"] == mth]
        if not idx:
            continue
        by_method[mth] = {
            "n": len(idx),
            "acc": float(accuracy_score(y_true_v[idx], y_pred_v[idx])),
        }

    pred_dist = {
        "pred_RAW_count": int((y_pred_v == 0).sum()),
        "pred_STEGO_count": int((y_pred_v == 1).sum()),
        "prob_stego_min": float(best_val_res["prob_stego"].min()),
        "prob_stego_median": float(np.median(best_val_res["prob_stego"])),
        "prob_stego_mean": float(best_val_res["prob_stego"].mean()),
        "prob_stego_max": float(best_val_res["prob_stego"].max()),
        "winning_patch_pos_counts": dict(collections.Counter(best_val_res["winning_patch_pos"])),
    }

    config = {
        "experiment": "exp2_mil_raw_vs_stego",
        "mode": "smoke_test" if smoke_test else "full_training",
        "model": "MiniStegNet",
        "param_count": param_count,
        "seed": seed,
        "device": device_name,
        "mil_pooling": "max_over_patch_stego_log_odds (z1 - z0)",
        "loss": "BCEWithLogitsLoss (image/bag level)",
        "sampler": f"WeightedRandomSampler(bag-level, num_samples={sampler_num_bags}, replacement=True)",
        "patch_size": patch_size,
        "batch_size_bags": batch_size,
        "max_epochs": max_epochs,
        "patience": patience,
        "lr": lr,
        "test_accessed": False,
    }
    (out_dir / "config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")

    metrics = {
        "config": config,
        "train_bags": len(train_recs),
        "train_patches": int(train_ds.bag_lengths.sum()),
        "train_bag_class_counts": {"RAW": int(bag_cls_counts[0]), "STEGO": int(bag_cls_counts[1])},
        "validation_bags": len(val_recs),
        "validation_patches": int(val_ds.bag_lengths.sum()),
        "validation_bag_class_counts": {
            "RAW": best_val_res["per_class"]["RAW"]["support"],
            "STEGO": best_val_res["per_class"]["STEGO"]["support"],
        },
        "epochs_completed": len(history),
        "best_epoch": best_epoch,
        "total_training_seconds": round(total_seconds, 2),
        "best_validation": {
            "loss": best_val_res["loss"],
            "accuracy": best_val_res["acc"],
            "macro_precision": best_val_res["macro_precision"],
            "macro_recall": best_val_res["macro_recall"],
            "macro_f1": best_val_res["macro_f1"],
            "per_class": best_val_res["per_class"],
            "confusion_matrix": best_val_res["confusion_matrix"],
        },
        "prediction_distribution": pred_dist,
        "validation_by_bag_size_bias_check": by_bag_size,
        "validation_by_domain": by_domain,
        "validation_by_method": by_method,
    }
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    prefix = "[MIL Smoke Test] " if smoke_test else "[MIL] "
    save_plots(history, best_val_res["confusion_matrix"], out_dir, title_prefix=prefix)
    return metrics
