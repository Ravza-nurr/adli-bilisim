"""
Yeni Yazar Veri Paketi - Deney 1 (RAW vs STEGO) Colab Pro GPU 64x64 Yama Tabanlı Eğitim Modülü
- Tek model: MiniStegNet, sabit seed=42
- Girdi: Yeniden boyutlandırma olmadan deterministik 64x64 yamalar
  * 64x64 görseller -> doğrudan 1 yama (0, 0, 64, 64)
  * >64x64 görseller -> deterministik 3x3 ızgara ile 9 yama
- Eğitim: yalnızca 'train' yamaları (RAW:STEGO = 1:12 ve 1:9 yama sayısı dengesi için WeightedRandomSampler)
- Değerlendirme & erken durdurma: yalnızca 'validation' (tüm deterministik yamalar üzerinde tahmin yapılıp
  görüntü düzeyinde olasılık ortalaması / Soft Voting Pooling ile gerçek 1:12 validation dağılımı korunur)
- 'test' verisine kesinlikle erişilmez.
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

from dataset_loader_colab import load_train_val_manifest, ManifestPatchDataset, PATCH_SIZE


def set_seed(seed: int = 42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False


class MiniStegNet(nn.Module):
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


def evaluate_image_level(model, val_loader, val_ds: ManifestPatchDataset, criterion, device):
    """
    Tüm validation yamaları üzerinde tahmin üretir ve her görselin kendi deterministik yamalarının
    olasılıklarını aritmetik ortalamayla (Soft Voting Pooling) birleştirip görüntü düzeyinde metrikleri hesaplar.
    """
    model.eval()
    patch_loss_sum = 0.0
    patch_n = 0
    all_patch_probs = []

    with torch.no_grad():
        for x, y in val_loader:
            x = x.to(device, non_blocking=True)
            y = y.to(device, non_blocking=True)
            logits = model(x)
            loss = criterion(logits, y)
            probs = torch.softmax(logits, dim=1)

            bs = y.size(0)
            patch_loss_sum += loss.item() * bs
            patch_n += bs
            all_patch_probs.append(probs.cpu().numpy())

    patch_probs = np.concatenate(all_patch_probs, axis=0)
    assert len(patch_probs) == len(val_ds.patch_meta)

    n_imgs = len(val_ds.image_records)
    img_probs = np.zeros((n_imgs, 2), dtype=np.float64)
    img_counts = np.zeros(n_imgs, dtype=np.int64)

    for p_idx, m in enumerate(val_ds.patch_meta):
        i_idx = m["image_idx"]
        img_probs[i_idx] += patch_probs[p_idx]
        img_counts[i_idx] += 1

    assert np.all(img_counts >= 1), "Yamasız validation görseli var!"
    img_probs /= img_counts[:, None]

    y_true = np.array([r["label"] for r in val_ds.image_records], dtype=np.int64)
    y_pred = np.argmax(img_probs, axis=1)

    acc = float(accuracy_score(y_true, y_pred))
    p_cls, r_cls, f_cls, sup_cls = precision_recall_fscore_support(
        y_true, y_pred, labels=[0, 1], zero_division=0
    )
    p_mac, r_mac, f_mac, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])

    # Görüntü düzeyinde BCE/CE loss
    eps = 1e-7
    p_clipped = np.clip(img_probs[np.arange(n_imgs), y_true], eps, 1.0 - eps)
    img_loss = float(-np.mean(np.log(p_clipped)))

    return {
        "patch_loss": float(patch_loss_sum / patch_n),
        "loss": img_loss,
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
        "probs": img_probs,
        "patch_probs": patch_probs,
    }


def save_plots(history, best_cm, out_dir: Path, title_prefix: str = ""):
    epochs = [h["epoch"] for h in history]
    tr_loss = [h["train_loss"] for h in history]
    va_loss = [h["val_loss"] for h in history]
    tr_acc = [h["train_acc"] for h in history]
    va_acc = [h["val_acc"] for h in history]
    va_f1 = [h["val_macro_f1"] for h in history]

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    axes[0].plot(epochs, tr_loss, marker="o", label="Train Loss (64x64 Patch Balanced)")
    axes[0].plot(epochs, va_loss, marker="s", label="Validation Loss (Image-Level 1:12)")
    axes[0].set_title(f"{title_prefix}Eğitim ve Validation Loss")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Cross-Entropy Loss")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    axes[1].plot(epochs, tr_acc, marker="o", label="Train Patch Accuracy (Balanced)")
    axes[1].plot(epochs, va_acc, marker="s", label="Validation Image Accuracy (1:12)")
    axes[1].plot(epochs, va_f1, marker="^", linestyle="--", label="Validation Image Macro F1")
    axes[1].set_title(f"{title_prefix}Eğitim ve Validation Accuracy / Macro F1")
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
        title=f"{title_prefix}Validation Confusion Matrix (Görüntü Düzeyi)",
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
    """raw_id grup bütünlüğünü bozmadan smoke test için az sayıda raw_id (x13 dosya) seçer."""
    rng = random.Random(seed)
    by_id = collections.defaultdict(list)
    for r in records:
        by_id[r["raw_id"]].append(r)
    ids = sorted(by_id.keys())
    rng.shuffle(ids)
    chosen = ids[:n_raw_ids]
    out = []
    for rid in chosen:
        out.extend(by_id[rid])
    return out


def run_experiment(
    manifest_path: Path,
    data_root: Path,
    out_dir: Path,
    seed: int = 42,
    patch_size: int = PATCH_SIZE,
    batch_size: int = 128,
    sampler_num_samples: int = 16128,  # Her epoch dengeli ~8064 RAW yama + ~8064 STEGO yama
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
        # 16 train raw_id (208 görsel), 8 val raw_id (104 görsel) -> grup bütünlüğü korunur
        train_recs = _select_smoke_subset_by_raw_id(train_recs, n_raw_ids=16, seed=seed)
        val_recs = _select_smoke_subset_by_raw_id(val_recs, n_raw_ids=8, seed=seed)
        max_epochs = 2
        sampler_num_samples = 512

    print(
        f"[{'SMOKE TEST' if smoke_test else 'TAM EĞİTİM'}] Device: {device} ({device_name}) | "
        f"Train imgs: {len(train_recs)} | Val imgs: {len(val_recs)} | "
        f"Filtered <{patch_size}px: train={len(filtered_small['train'])}, val={len(filtered_small['validation'])} | "
        f"Skipped test rows: {skipped_test}"
    )

    t_load0 = time.time()
    train_ds = ManifestPatchDataset(train_recs, patch_size=patch_size, split_name="train")
    val_ds = ManifestPatchDataset(val_recs, patch_size=patch_size, split_name="validation")
    print(f"Yamalar belleğe çıkarıldı ({time.time() - t_load0:.1f}s) -> Train patches: {len(train_ds)} | Val patches: {len(val_ds)}")

    # Sınıf dengesizliği (RAW:STEGO = 1:12) ve görüntü içi yama sayısı (1 vs 9) için normalize edilmiş ağırlık:
    # Her görüntü kendi sınıfı içinde eşit toplam ağırlığa sahiptir; RAW toplam ağırlığı == STEGO toplam ağırlığıdır.
    img_cls_counts = collections.Counter(r["label"] for r in train_recs)
    sample_weights = np.array(
        [1.0 / (img_cls_counts[m["label"]] * m["n_patches_in_image"]) for m in train_ds.patch_meta],
        dtype=np.float64,
    )
    gen = torch.Generator()
    gen.manual_seed(seed)
    sampler = WeightedRandomSampler(
        weights=torch.from_numpy(sample_weights),
        num_samples=sampler_num_samples,
        replacement=True,
        generator=gen,
    )

    pin = torch.cuda.is_available()
    train_loader = DataLoader(train_ds, batch_size=batch_size, sampler=sampler, num_workers=0, pin_memory=pin)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, num_workers=0, pin_memory=pin)

    model = MiniStegNet(in_channels=3, num_classes=2).to(device)
    param_count = sum(p.numel() for p in model.parameters())
    criterion = nn.CrossEntropyLoss()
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

        for x, y in train_loader:
            x = x.to(device, non_blocking=True)
            y = y.to(device, non_blocking=True)
            optimizer.zero_grad()
            logits = model(x)
            loss = criterion(logits, y)
            loss.backward()
            optimizer.step()

            bs = y.size(0)
            tr_loss_sum += loss.item() * bs
            tr_correct += int((torch.argmax(logits, dim=1) == y).sum().item())
            tr_total += bs

        tr_loss = tr_loss_sum / tr_total
        tr_acc = tr_correct / tr_total

        val_res = evaluate_image_level(model, val_loader, val_ds, criterion, device)
        cur_lr = float(optimizer.param_groups[0]["lr"])
        scheduler.step(val_res["macro_f1"])
        ep_dt = time.time() - ep_t0

        row = {
            "epoch": epoch,
            "train_loss": round(tr_loss, 6),
            "train_acc": round(tr_acc, 6),
            "val_loss": round(val_res["loss"], 6),
            "val_patch_loss": round(val_res["patch_loss"], 6),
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

    # history.csv
    with (out_dir / "history.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(history[0].keys()))
        writer.writeheader()
        writer.writerows(history)

    # val_predictions.csv (görüntü düzeyi)
    with (out_dir / "val_predictions.csv").open("w", encoding="utf-8", newline="") as f:
        fieldnames = [
            "file_path", "raw_id", "family_id", "domain", "method", "payload",
            "n_patches", "y_true", "y_pred", "prob_raw", "prob_stego"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r, yt, yp, pr in zip(val_recs, best_val_res["y_true"], best_val_res["y_pred"], best_val_res["probs"]):
            writer.writerow({
                "file_path": r["file_path"],
                "raw_id": r["raw_id"],
                "family_id": r["family_id"],
                "domain": r["domain"],
                "method": r["method"],
                "payload": r["payload"],
                "n_patches": len(r["patch_coords"]),
                "y_true": int(yt),
                "y_pred": int(yp),
                "prob_raw": round(float(pr[0]), 6),
                "prob_stego": round(float(pr[1]), 6),
            })

    y_true_v = best_val_res["y_true"]
    y_pred_v = best_val_res["y_pred"]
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

    config = {
        "mode": "smoke_test" if smoke_test else "full_training",
        "model": "MiniStegNet",
        "param_count": param_count,
        "seed": seed,
        "device": device_name,
        "input_strategy": "deterministic_64x64_patches_no_resize",
        "patch_size": patch_size,
        "batch_size": batch_size,
        "sampler_num_samples": sampler_num_samples,
        "max_epochs": max_epochs,
        "patience": patience,
        "lr": lr,
        "filtered_small_images": {
            "train": len(filtered_small["train"]),
            "validation": len(filtered_small["validation"]),
            "examples": filtered_small["train"][:3],
        },
        "test_accessed": False,
    }
    (out_dir / "config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")

    metrics = {
        "config": config,
        "train_images": len(train_recs),
        "train_patches": len(train_ds),
        "train_image_class_counts": {"RAW": int(img_cls_counts[0]), "STEGO": int(img_cls_counts[1])},
        "validation_images": len(val_recs),
        "validation_patches": len(val_ds),
        "validation_image_class_counts": {
            "RAW": best_val_res["per_class"]["RAW"]["support"],
            "STEGO": best_val_res["per_class"]["STEGO"]["support"],
        },
        "epochs_completed": len(history),
        "best_epoch": best_epoch,
        "total_training_seconds": round(total_seconds, 2),
        "best_validation": {
            "loss": best_val_res["loss"],
            "patch_loss": best_val_res["patch_loss"],
            "accuracy": best_val_res["acc"],
            "macro_precision": best_val_res["macro_precision"],
            "macro_recall": best_val_res["macro_recall"],
            "macro_f1": best_val_res["macro_f1"],
            "per_class": best_val_res["per_class"],
            "confusion_matrix": best_val_res["confusion_matrix"],
        },
        "validation_by_domain": by_domain,
        "validation_by_method": by_method,
    }
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    prefix = "[Smoke Test] " if smoke_test else ""
    save_plots(history, best_val_res["confusion_matrix"], out_dir, title_prefix=prefix)
    return metrics
