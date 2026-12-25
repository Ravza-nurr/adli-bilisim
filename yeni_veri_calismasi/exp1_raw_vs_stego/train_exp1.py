"""
Yeni Yazar Veri Paketi - Deney 1: RAW vs STEGO İkili Sınıflandırma (MiniStegNet, Seed=42)
- Veri bölümleri yalnızca yeni_paket_split_manifest.csv üzerinden yüklenir.
- Eğitim yalnızca 'train', değerlendirme ve erken durdurma yalnızca 'validation' ile yapılır.
- 'test' verisine kesinlikle erişilmez.
- Sınıf dengesizliği (RAW:STEGO = 1:12) eğitim sırasında WeightedRandomSampler ile ele alınır;
  validation dağılımı (144 RAW, 1728 STEGO) değiştirilmez.
"""

import csv
import json
import time
import random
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

from dataset_loader import load_train_val_manifest, ManifestStegoDataset

SEED = 42
TARGET_SIZE = 128
BATCH_SIZE = 64
SAMPLER_NUM_SAMPLES = 4032  # Her epoch dengeli ~2016 RAW + ~2016 STEGO (6 x 672)
MAX_EPOCHS = 20
PATIENCE = 6
LR = 1e-3

OUT_DIR = Path(__file__).resolve().parent


def set_seed(seed: int = SEED):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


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


def evaluate(model, loader, criterion, device):
    model.eval()
    total_loss = 0.0
    total_n = 0
    all_y = []
    all_preds = []
    all_probs = []
    with torch.no_grad():
        for x, y in loader:
            x = x.to(device)
            y = y.to(device)
            logits = model(x)
            loss = criterion(logits, y)
            probs = torch.softmax(logits, dim=1)
            preds = torch.argmax(probs, dim=1)

            bs = y.size(0)
            total_loss += loss.item() * bs
            total_n += bs
            all_y.extend(y.cpu().numpy().tolist())
            all_preds.extend(preds.cpu().numpy().tolist())
            all_probs.extend(probs.cpu().numpy().tolist())

    y_true = np.array(all_y)
    y_pred = np.array(all_preds)
    probs_arr = np.array(all_probs)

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
        "probs": probs_arr,
    }


def save_plots(history, best_cm, out_dir: Path):
    epochs = [h["epoch"] for h in history]
    tr_loss = [h["train_loss"] for h in history]
    va_loss = [h["val_loss"] for h in history]
    tr_acc = [h["train_acc"] for h in history]
    va_acc = [h["val_acc"] for h in history]
    va_f1 = [h["val_macro_f1"] for h in history]

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    axes[0].plot(epochs, tr_loss, marker="o", label="Train Loss (Balanced)")
    axes[0].plot(epochs, va_loss, marker="s", label="Validation Loss (1:12)")
    axes[0].set_title("Eğitim ve Validation Loss")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Cross-Entropy Loss")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    axes[1].plot(epochs, tr_acc, marker="o", label="Train Accuracy (Balanced)")
    axes[1].plot(epochs, va_acc, marker="s", label="Validation Accuracy (1:12)")
    axes[1].plot(epochs, va_f1, marker="^", linestyle="--", label="Validation Macro F1")
    axes[1].set_title("Eğitim ve Validation Accuracy / Macro F1")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Skor")
    axes[1].set_ylim(0.0, 1.05)
    axes[1].grid(True, alpha=0.3)
    axes[1].legend()

    plt.tight_layout()
    plt.savefig(out_dir / "loss_accuracy_curves.png", dpi=150)
    plt.close(fig)

    # Confusion matrix plot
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
        title="Validation Confusion Matrix (En İyi Model)",
    )
    thresh = cm.max() / 2.0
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


def main():
    set_seed(SEED)
    torch.set_num_threads(8)
    device = torch.device("cpu")

    t_start = time.time()
    train_recs, val_recs = load_train_val_manifest()

    print(f"Train samples: {len(train_recs)} | Val samples: {len(val_recs)}")
    train_ds = ManifestStegoDataset(train_recs, target_size=TARGET_SIZE, split_name="train")
    val_ds = ManifestStegoDataset(val_recs, target_size=TARGET_SIZE, split_name="validation")

    # Sınıf dengesizliği (1:12) için WeightedRandomSampler (yalnızca train üzerinde)
    cls_counts = np.bincount(train_ds.labels, minlength=2)
    sample_weights = np.where(train_ds.labels == 0, 1.0 / cls_counts[0], 1.0 / cls_counts[1])
    gen = torch.Generator()
    gen.manual_seed(SEED)
    sampler = WeightedRandomSampler(
        weights=torch.from_numpy(sample_weights).double(),
        num_samples=SAMPLER_NUM_SAMPLES,
        replacement=True,
        generator=gen,
    )

    train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, sampler=sampler, num_workers=0)
    val_loader = DataLoader(val_ds, batch_size=BATCH_SIZE, shuffle=False, num_workers=0)

    model = MiniStegNet(in_channels=3, num_classes=2).to(device)
    param_count = sum(p.numel() for p in model.parameters())
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=LR)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="max", factor=0.5, patience=3
    )

    best_macro_f1 = -1.0
    best_epoch = 0
    best_val_res = None
    no_improve = 0
    history = []

    print(f"Model: MiniStegNet ({param_count} params) | Device: {device} | Target size: {TARGET_SIZE}x{TARGET_SIZE}")
    for epoch in range(1, MAX_EPOCHS + 1):
        ep_t0 = time.time()
        model.train()
        tr_loss_sum = 0.0
        tr_correct = 0
        tr_total = 0

        for x, y in train_loader:
            x = x.to(device)
            y = y.to(device)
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

        val_res = evaluate(model, val_loader, criterion, device)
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
            f"Epoch {epoch:02d}/{MAX_EPOCHS} ({ep_dt:.1f}s) | "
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
                    "seed": SEED,
                    "target_size": TARGET_SIZE,
                    "val_macro_f1": best_macro_f1,
                    "val_acc": val_res["acc"],
                },
                OUT_DIR / "best_model.pt",
            )
        else:
            no_improve += 1
            if epoch >= 6 and no_improve >= PATIENCE:
                print(f"Early stopping triggered at epoch {epoch} (best_epoch={best_epoch}, best_val_macro_f1={best_macro_f1:.4f}).")
                break

    total_seconds = time.time() - t_start

    # Save history.csv
    with (OUT_DIR / "history.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(history[0].keys()))
        writer.writeheader()
        writer.writerows(history)

    # Save val_predictions.csv for best model
    with (OUT_DIR / "val_predictions.csv").open("w", encoding="utf-8", newline="") as f:
        fieldnames = [
            "file_path", "raw_id", "family_id", "domain", "method", "payload",
            "y_true", "y_pred", "prob_raw", "prob_stego"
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
                "y_true": int(yt),
                "y_pred": int(yp),
                "prob_raw": round(float(pr[0]), 6),
                "prob_stego": round(float(pr[1]), 6),
            })

    # Validation subgroup breakdown (domain & method) for diagnostic summary
    y_true_v = best_val_res["y_true"]
    y_pred_v = best_val_res["y_pred"]
    by_domain = {}
    for dom in ["SSC_android_icon", "BCC_pokemon", "Gray", "FC_full_color"]:
        idx = [i for i, r in enumerate(val_recs) if r["domain"] == dom]
        yt_d, yp_d = y_true_v[idx], y_pred_v[idx]
        _, _, f_d, _ = precision_recall_fscore_support(yt_d, yp_d, average="macro", zero_division=0)
        p_c, r_c, _, _ = precision_recall_fscore_support(yt_d, yp_d, labels=[0, 1], zero_division=0)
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
        yt_m, yp_m = y_true_v[idx], y_pred_v[idx]
        by_method[mth] = {
            "n": len(idx),
            "acc": float(accuracy_score(yt_m, yp_m)),
        }

    metrics = {
        "model": "MiniStegNet",
        "param_count": param_count,
        "seed": SEED,
        "target_size": TARGET_SIZE,
        "imbalance_handling": f"WeightedRandomSampler(num_samples={SAMPLER_NUM_SAMPLES}, replacement=True)",
        "train_samples": len(train_recs),
        "train_class_counts": {"RAW": int(cls_counts[0]), "STEGO": int(cls_counts[1])},
        "validation_samples": len(val_recs),
        "validation_class_counts": {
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
        "validation_by_domain": by_domain,
        "validation_by_method": by_method,
    }
    (OUT_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    save_plots(history, best_val_res["confusion_matrix"], OUT_DIR)
    print("\n=== TRAINING FINISHED ===")
    print(json.dumps(metrics, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
