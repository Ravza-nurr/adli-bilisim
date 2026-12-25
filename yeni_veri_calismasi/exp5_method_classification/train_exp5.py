import csv
import gc
import json
import math
import random
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    precision_recall_fscore_support,
    roc_auc_score,
)
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, WeightedRandomSampler

THIS_DIR = Path(__file__).resolve().parent
EXP2_DIR = THIS_DIR.parent / "exp2_mil_raw_vs_stego"
for p in (EXP2_DIR, THIS_DIR):
    if p.is_dir() and str(p) not in sys.path:
        sys.path.insert(0, str(p))

from dataset_exp5 import (  # noqa: E402
    CLASS_NAMES,
    DOMAINS,
    PATCH_SIZE,
    Exp5BagDataset,
    collate_mil_bags,
    load_exp5_train_val_manifest,
    split_validation_select_holdout,
    summarize_exp5_records,
)
from model_exp5 import Exp5SRMStegNet  # noqa: E402

POOLING_METHODS = ["max", "top2", "norm_lse"]
PAYLOADS = [
    "1_Plaintext_LoremIpsum",
    "2_Structured_Binary",
    "3_Compressed_Zlib",
    "4_Encrypted_AES256",
]


def set_seed(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False


def make_multiclass_bag_sampler(dataset: Exp5BagDataset, num_samples: int, seed: int):
    labels = dataset.labels
    num_classes = len(CLASS_NAMES)
    class_counts = np.bincount(labels, minlength=num_classes)
    class_weights = 1.0 / np.maximum(class_counts, 1)
    sample_weights = class_weights[labels].astype(np.float64)
    gen = torch.Generator().manual_seed(seed)
    return WeightedRandomSampler(
        weights=torch.from_numpy(sample_weights),
        num_samples=int(num_samples),
        replacement=True,
        generator=gen,
    )


def pool_bag_logits_4class(
    patch_logits: torch.Tensor,
    bag_lengths,
    method: str = "norm_lse",
    lse_tau: float = 1.0,
) -> torch.Tensor:
    """(sum_K, 4) yama logitlerini bag düzeyinde (N_bags, 4) logitlerine birleştirir."""
    splits = torch.split(patch_logits, list(bag_lengths), dim=0)
    out_logits = []
    for sp, k_len in zip(splits, bag_lengths):
        if method == "max":
            out_logits.append(sp.max(dim=0).values)
        elif method == "top2":
            m = min(2, k_len)
            topk_vals, _ = torch.topk(sp, k=m, dim=0)
            out_logits.append(topk_vals.mean(dim=0))
        elif method == "norm_lse":
            out_logits.append(lse_tau * (torch.logsumexp(sp / lse_tau, dim=0) - math.log(k_len)))
        else:
            raise ValueError(f"Bilinmeyen pooling yöntemi: {method}")
    return torch.stack(out_logits, dim=0)


def compute_multiclass_metrics(y_true: np.ndarray, bag_logits: np.ndarray):
    logits_t = torch.from_numpy(bag_logits).float()
    probs = torch.softmax(logits_t, dim=1).numpy()
    y_pred = np.argmax(probs, axis=1).astype(np.int64)

    acc = float(accuracy_score(y_true, y_pred))
    bacc = float(balanced_accuracy_score(y_true, y_pred))
    p_cls, r_cls, f_cls, sup_cls = precision_recall_fscore_support(
        y_true, y_pred, labels=list(range(len(CLASS_NAMES))), zero_division=0
    )
    p_mac, r_mac, f_mac, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )
    cm = confusion_matrix(y_true, y_pred, labels=list(range(len(CLASS_NAMES))))

    ovr_auc = None
    if len(np.unique(y_true)) == len(CLASS_NAMES):
        try:
            ovr_auc = float(roc_auc_score(y_true, probs, multi_class="ovr", average="macro"))
        except ValueError:
            ovr_auc = None

    sel_score = 0.5 * bacc + 0.5 * float(f_mac)

    per_class = {}
    for idx, cname in enumerate(CLASS_NAMES):
        per_class[cname] = {
            "precision": float(p_cls[idx]),
            "recall": float(r_cls[idx]),
            "f1": float(f_cls[idx]),
            "support": int(sup_cls[idx]),
        }

    return {
        "accuracy": acc,
        "balanced_accuracy": bacc,
        "macro_precision": float(p_mac),
        "macro_recall": float(r_mac),
        "macro_f1": float(f_mac),
        "ovr_macro_roc_auc": ovr_auc,
        "selection_score": float(sel_score),
        "per_class": per_class,
        "confusion_matrix": cm.tolist(),
        "y_pred": y_pred,
        "probs": probs,
    }


def evaluate_all_poolings_4class(
    model,
    loader,
    criterion,
    device,
    primary_pooling: str,
    lse_tau: float = 1.0,
):
    model.eval()
    all_patch_logits = []
    all_bag_lengths = []
    all_y = []

    with torch.inference_mode():
        for all_patches, bag_lengths, bag_labels in loader:
            all_patches = all_patches.to(device, non_blocking=True)
            patch_logits = model(all_patches).detach().cpu()
            all_patch_logits.append(patch_logits)
            all_bag_lengths.extend(bag_lengths)
            all_y.extend(bag_labels.numpy().tolist())
            del all_patches, patch_logits

    cat_logits = torch.cat(all_patch_logits, dim=0)
    y_true = np.array(all_y, dtype=np.int64)
    y_true_t = torch.from_numpy(y_true).long()

    pooling_results = {}
    for pm in POOLING_METHODS:
        pooled_t = pool_bag_logits_4class(cat_logits, all_bag_lengths, method=pm, lse_tau=lse_tau)
        loss_val = float(criterion(pooled_t, y_true_t).item())
        m = compute_multiclass_metrics(y_true, pooled_t.numpy())
        m["loss"] = loss_val
        pooling_results[pm] = m

    return y_true, pooling_results, pooling_results[primary_pooling]


def compute_subgroup_breakdowns_4class(records, y_true: np.ndarray, pooling_results: dict):
    out = {}
    for pm in POOLING_METHODS:
        yp = pooling_results[pm]["y_pred"]

        by_domain = {}
        for dom in DOMAINS:
            idx = [i for i, r in enumerate(records) if r["domain"] == dom]
            if not idx:
                continue
            yt_d, yp_d = y_true[idx], yp[idx]
            _, _, f_m, _ = precision_recall_fscore_support(yt_d, yp_d, average="macro", zero_division=0)
            by_domain[dom] = {
                "n": len(idx),
                "accuracy": float(accuracy_score(yt_d, yp_d)),
                "balanced_accuracy": float(balanced_accuracy_score(yt_d, yp_d)),
                "macro_f1": float(f_m),
                "per_class_recall": {
                    cname: float(np.mean(yp_d[yt_d == c_idx] == c_idx)) if np.any(yt_d == c_idx) else None
                    for c_idx, cname in enumerate(CLASS_NAMES)
                },
            }

        by_payload_stego = {}
        by_payload_with_raw = {}
        by_payload_method = {}
        stego_labels = [1, 2, 3]
        all_labels = [0, 1, 2, 3]

        for pay in PAYLOADS:
            idx_stego = [i for i, r in enumerate(records) if r["payload"] == pay]
            if idx_stego:
                yt_p, yp_p = y_true[idx_stego], yp[idx_stego]
                p_s, r_s, f_s, sup_s = precision_recall_fscore_support(
                    yt_p, yp_p, labels=stego_labels, zero_division=0
                )
                _, _, f_mac_s, _ = precision_recall_fscore_support(
                    yt_p, yp_p, labels=stego_labels, average="macro", zero_division=0
                )
                cm_3x4 = confusion_matrix(yt_p, yp_p, labels=all_labels)[1:, :].tolist()
                by_payload_stego[pay] = {
                    "n_stego": len(idx_stego),
                    "accuracy": float(accuracy_score(yt_p, yp_p)),
                    "macro_f1": float(f_mac_s),
                    "per_method": {
                        CLASS_NAMES[c_idx]: {
                            "precision": float(p_s[k]),
                            "recall": float(r_s[k]),
                            "f1": float(f_s[k]),
                            "support": int(sup_s[k]),
                        }
                        for k, c_idx in enumerate(stego_labels)
                    },
                    "confusion_matrix_3x4_rows_LSB_BPCS_PVD_cols_RAW_LSB_BPCS_PVD": cm_3x4,
                }

            idx_with_raw = [i for i, r in enumerate(records) if r["label"] == 0 or r["payload"] == pay]
            if idx_with_raw:
                yt_r, yp_r = y_true[idx_with_raw], yp[idx_with_raw]
                p_4, r_4, f_4, sup_4 = precision_recall_fscore_support(
                    yt_r, yp_r, labels=all_labels, zero_division=0
                )
                _, _, f_mac_4, _ = precision_recall_fscore_support(
                    yt_r, yp_r, labels=all_labels, average="macro", zero_division=0
                )
                cm_4x4 = confusion_matrix(yt_r, yp_r, labels=all_labels).tolist()
                by_payload_with_raw[pay] = {
                    "n_total": len(idx_with_raw),
                    "accuracy": float(accuracy_score(yt_r, yp_r)),
                    "balanced_accuracy": float(balanced_accuracy_score(yt_r, yp_r)),
                    "macro_f1": float(f_mac_4),
                    "per_class": {
                        CLASS_NAMES[c_idx]: {
                            "precision": float(p_4[c_idx]),
                            "recall": float(r_4[c_idx]),
                            "f1": float(f_4[c_idx]),
                            "support": int(sup_4[c_idx]),
                        }
                        for c_idx in all_labels
                    },
                    "confusion_matrix_4x4": cm_4x4,
                }

            for meth in ("LSB", "BPCS", "PVD"):
                idx_pm = [i for i, r in enumerate(records) if r["payload"] == pay and r["method"] == meth]
                if not idx_pm:
                    continue
                yp_pm = yp[idx_pm]
                true_cls = CLASS_NAMES.index(meth)
                cell_key = f"{pay}|{meth}"
                by_payload_method[cell_key] = {
                    "payload": pay,
                    "method": meth,
                    "n": len(idx_pm),
                    "recall": float(np.mean(yp_pm == true_cls)),
                    "pred_counts": {
                        cname: int(np.sum(yp_pm == c_idx))
                        for c_idx, cname in enumerate(CLASS_NAMES)
                    },
                }

        out[pm] = {
            "by_domain": by_domain,
            "by_payload_stego": by_payload_stego,
            "by_payload_with_raw": by_payload_with_raw,
            "by_payload_method": by_payload_method,
        }
    return out


def save_csv_rows(path: Path, rows: list):
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def save_confusion_matrix_plot(cm_list, out_path: Path, title: str):
    cm = np.array(cm_list)
    fig, ax = plt.subplots(figsize=(6.0, 5.2))
    ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(len(CLASS_NAMES)), CLASS_NAMES)
    ax.set_yticks(range(len(CLASS_NAMES)), CLASS_NAMES)
    ax.set_xlabel("Tahmin")
    ax.set_ylabel("Gerçek")
    ax.set_title(title)
    for r in range(len(CLASS_NAMES)):
        for c in range(len(CLASS_NAMES)):
            ax.text(c, r, str(cm[r, c]), ha="center", va="center", color="black")
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close(fig)


def save_training_plots(history, out_dir: Path, title_prefix: str = ""):
    epochs = [h["epoch"] for h in history]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8))

    axes[0].plot(epochs, [h["train_loss"] for h in history], marker="o", label="Train Loss")
    axes[0].plot(epochs, [h["val_loss"] for h in history], marker="s", label="Val-Select Loss")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("CrossEntropy Loss")
    axes[0].set_title(f"{title_prefix}Loss")
    axes[0].legend()
    axes[0].grid(alpha=0.3)

    axes[1].plot(epochs, [h["val_balanced_accuracy"] for h in history], marker="o", label="Val-Select Balanced Acc")
    axes[1].plot(epochs, [h["val_macro_f1"] for h in history], marker="s", label="Val-Select Macro F1")
    axes[1].plot(epochs, [h["val_selection_score"] for h in history], marker="^", linestyle="--", label="Selection Score")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Skor")
    axes[1].set_ylim(-0.05, 1.05)
    axes[1].set_title(f"{title_prefix}Val-Select Balanced Acc & Macro F1")
    axes[1].legend()
    axes[1].grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig(out_dir / "loss_accuracy_curves.png", dpi=150)
    plt.close(fig)


def run_exp5_experiment(
    manifest_path: Path,
    data_root: Path,
    out_dir: Path,
    srm_mode: str = "groups3",
    train_pooling: str = "norm_lse",
    patch_mode: str = "stride64_edge",
    tlu_threshold: float = 3.0,
    lse_tau: float = 1.0,
    seed: int = 42,
    patch_size: int = PATCH_SIZE,
    val_select_per_domain: int = 12,
    batch_size: int = 4,
    gradient_accumulation_steps: int = 4,
    sampler_num_bags: int = 4032,
    max_epochs: int = 25,
    patience: int = 7,
    min_early_stop_epoch: int = 6,
    lr: float = 5e-4,
    weight_decay: float = 1e-4,
    grad_clip_norm: float = 1.0,
    use_amp: bool = False,
    require_gpu: bool = True,
):
    assert train_pooling in POOLING_METHODS, f"Geçersiz train_pooling: {train_pooling}"
    assert srm_mode in ("groups3", "channel_shared"), f"Geçersiz srm_mode: {srm_mode}"
    assert batch_size >= 1 and gradient_accumulation_steps >= 1
    set_seed(seed)

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if require_gpu and not torch.cuda.is_available():
        raise RuntimeError("GPU bulunamadı! Colab Runtime -> Change runtime type -> GPU seçin.")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    device_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu"
    amp_enabled = bool(use_amp and device.type == "cuda")

    all_train_recs, all_val_recs, filtered_small = load_exp5_train_val_manifest(
        manifest_path=Path(manifest_path),
        data_root=Path(data_root),
        patch_mode=patch_mode,
        min_size=patch_size,
    )

    val_select_recs, val_eval_recs, val_split_summary = split_validation_select_holdout(
        all_val_recs,
        select_per_domain=val_select_per_domain,
        seed=seed,
    )

    tr_raw = {r["raw_id"] for r in all_train_recs}
    vs_raw = {r["raw_id"] for r in val_select_recs}
    ve_raw = {r["raw_id"] for r in val_eval_recs}
    tr_fam = {r["family_id"] for r in all_train_recs}
    vs_fam = {r["family_id"] for r in val_select_recs}
    ve_fam = {r["family_id"] for r in val_eval_recs}

    assert len(tr_raw & vs_raw) == 0 and len(tr_raw & ve_raw) == 0 and len(vs_raw & ve_raw) == 0
    assert len(tr_fam & vs_fam) == 0 and len(tr_fam & ve_fam) == 0 and len(vs_fam & ve_fam) == 0

    split_summary = {
        "train": summarize_exp5_records(all_train_recs),
        "val_select": summarize_exp5_records(val_select_recs),
        "val_eval": summarize_exp5_records(val_eval_recs),
        "val_full": summarize_exp5_records(all_val_recs),
        "val_split_by_domain": val_split_summary,
        "filtered_small_images": {
            "train": len(filtered_small["train"]),
            "validation": len(filtered_small["validation"]),
        },
        "overlap_raw_id": 0,
        "overlap_family_id": 0,
    }

    print(
        f"[EXP5 {srm_mode}/{train_pooling}] Device: {device_name} | AMP: {amp_enabled} | "
        f"Train: {len(all_train_recs)} | Val-Select: {len(val_select_recs)} | Val-Eval: {len(val_eval_recs)}"
    )

    train_ds = Exp5BagDataset(all_train_recs, patch_size=patch_size, split_name="train")
    val_select_ds = Exp5BagDataset(val_select_recs, patch_size=patch_size, split_name="validation")
    val_eval_ds = Exp5BagDataset(val_eval_recs, patch_size=patch_size, split_name="validation")

    train_sampler = make_multiclass_bag_sampler(train_ds, num_samples=sampler_num_bags, seed=seed)
    train_loader = DataLoader(
        train_ds,
        batch_size=batch_size,
        sampler=train_sampler,
        collate_fn=collate_mil_bags,
        num_workers=0,
        pin_memory=(device.type == "cuda"),
    )
    val_select_loader = DataLoader(
        val_select_ds,
        batch_size=batch_size,
        shuffle=False,
        collate_fn=collate_mil_bags,
        num_workers=0,
        pin_memory=(device.type == "cuda"),
    )
    val_eval_loader = DataLoader(
        val_eval_ds,
        batch_size=batch_size,
        shuffle=False,
        collate_fn=collate_mil_bags,
        num_workers=0,
        pin_memory=(device.type == "cuda"),
    )

    set_seed(seed)
    model = Exp5SRMStegNet(
        tlu_threshold=tlu_threshold,
        num_classes=len(CLASS_NAMES),
        srm_mode=srm_mode,
    ).to(device)

    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    frozen_params = total_params - trainable_params

    model.eval()
    with torch.no_grad():
        dummy = torch.zeros(2, 3, patch_size, patch_size, device=device)
        _, shape_trace = model(dummy, return_shapes=True)
        del dummy

    # Ağırlıksız CrossEntropyLoss (dengeleme WeightedRandomSampler ile sağlanır)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(
        (p for p in model.parameters() if p.requires_grad),
        lr=lr,
        weight_decay=weight_decay,
    )
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="max", factor=0.5, patience=3, min_lr=1e-5
    )

    micro_batches_per_epoch = len(train_loader)
    updates_per_epoch = math.ceil(micro_batches_per_epoch / gradient_accumulation_steps)
    effective_batch_size = batch_size * gradient_accumulation_steps

    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats(device)

    history = []
    pooling_history = []
    best_sel_score = -1.0
    best_epoch = 0
    epochs_no_improve = 0
    best_ckpt_path = out_dir / "best_model.pt"
    t0 = time.time()

    for epoch in range(1, max_epochs + 1):
        ep_t0 = time.time()
        model.train()
        running_loss = 0.0
        n_bags_seen = 0
        sampler_cls_counts = [0] * len(CLASS_NAMES)
        grad_norm_sum = 0.0
        n_updates = 0

        optimizer.zero_grad(set_to_none=True)
        total_batches = len(train_loader)

        for step_idx, (all_patches, bag_lengths, bag_labels) in enumerate(train_loader):
            y_np = bag_labels.numpy()
            for c_idx in range(len(CLASS_NAMES)):
                sampler_cls_counts[c_idx] += int(np.sum(y_np == c_idx))

            all_patches = all_patches.to(device, non_blocking=True)
            bag_labels_dev = bag_labels.to(device, non_blocking=True).long()

            patch_logits = model(all_patches)
            bag_logits = pool_bag_logits_4class(
                patch_logits, bag_lengths, method=train_pooling, lse_tau=lse_tau
            )
            raw_loss = criterion(bag_logits, bag_labels_dev)

            rem = total_batches - (step_idx // gradient_accumulation_steps) * gradient_accumulation_steps
            window_size = min(gradient_accumulation_steps, rem)
            scaled_loss = raw_loss / float(window_size)
            scaled_loss.backward()

            bs = len(bag_lengths)
            running_loss += float(raw_loss.item()) * bs
            n_bags_seen += bs

            del all_patches, bag_labels_dev, patch_logits, bag_logits, raw_loss, scaled_loss

            is_step_boundary = ((step_idx + 1) % gradient_accumulation_steps == 0) or ((step_idx + 1) == total_batches)
            if is_step_boundary:
                gn = float(torch.nn.utils.clip_grad_norm_(
                    (p for p in model.parameters() if p.requires_grad),
                    grad_clip_norm,
                ))
                optimizer.step()
                optimizer.zero_grad(set_to_none=True)
                grad_norm_sum += gn
                n_updates += 1

        train_loss = running_loss / max(n_bags_seen, 1)
        avg_grad_norm = grad_norm_sum / max(n_updates, 1)
        current_lr = float(optimizer.param_groups[0]["lr"])

        # Checkpoint ve early stopping YALNIZCA val_select üzerinde
        _, vs_all_poolings, vs_primary = evaluate_all_poolings_4class(
            model, val_select_loader, criterion, device, primary_pooling=train_pooling, lse_tau=lse_tau
        )

        scheduler.step(vs_primary["selection_score"])
        ep_sec = time.time() - ep_t0

        row = {
            "epoch": epoch,
            "lr": round(current_lr, 8),
            "train_loss": round(train_loss, 6),
            "avg_grad_norm": round(avg_grad_norm, 4),
            "optimizer_updates": n_updates,
            "sampler_raw": sampler_cls_counts[0],
            "sampler_lsb": sampler_cls_counts[1],
            "sampler_bpcs": sampler_cls_counts[2],
            "sampler_pvd": sampler_cls_counts[3],
            "val_loss": round(vs_primary["loss"], 6),
            "val_accuracy": round(vs_primary["accuracy"], 6),
            "val_balanced_accuracy": round(vs_primary["balanced_accuracy"], 6),
            "val_macro_f1": round(vs_primary["macro_f1"], 6),
            "val_ovr_macro_auc": round(vs_primary["ovr_macro_roc_auc"], 6) if vs_primary["ovr_macro_roc_auc"] is not None else None,
            "val_raw_recall": round(vs_primary["per_class"]["RAW"]["recall"], 6),
            "val_lsb_recall": round(vs_primary["per_class"]["LSB"]["recall"], 6),
            "val_bpcs_recall": round(vs_primary["per_class"]["BPCS"]["recall"], 6),
            "val_pvd_recall": round(vs_primary["per_class"]["PVD"]["recall"], 6),
            "val_selection_score": round(vs_primary["selection_score"], 6),
            "epoch_seconds": round(ep_sec, 2),
        }
        history.append(row)

        for pm in POOLING_METHODS:
            m_pm = vs_all_poolings[pm]
            pooling_history.append({
                "epoch": epoch,
                "pooling": pm,
                "val_split": "val_select",
                "val_loss": round(m_pm["loss"], 6),
                "accuracy": round(m_pm["accuracy"], 6),
                "balanced_accuracy": round(m_pm["balanced_accuracy"], 6),
                "macro_f1": round(m_pm["macro_f1"], 6),
                "ovr_macro_auc": round(m_pm["ovr_macro_roc_auc"], 6) if m_pm["ovr_macro_roc_auc"] is not None else None,
                "selection_score": round(m_pm["selection_score"], 6),
            })

        improved = vs_primary["selection_score"] > best_sel_score
        if improved:
            best_sel_score = vs_primary["selection_score"]
            best_epoch = epoch
            epochs_no_improve = 0
            torch.save(
                {
                    "epoch": epoch,
                    "model_state_dict": model.state_dict(),
                    "selection_score": best_sel_score,
                    "selection_criterion": "0.5 * balanced_accuracy + 0.5 * macro_f1",
                    "train_pooling": train_pooling,
                    "srm_mode": srm_mode,
                    "num_classes": len(CLASS_NAMES),
                    "class_names": CLASS_NAMES,
                },
                best_ckpt_path,
            )
        else:
            epochs_no_improve += 1

        save_csv_rows(out_dir / "history.csv", history)
        save_csv_rows(out_dir / "pooling_history.csv", pooling_history)

        print(
            f"Epoch {epoch:02d}/{max_epochs} ({ep_sec:.1f}s) | lr={current_lr:.1e} | tr_loss={train_loss:.4f} | "
            f"val_sel BAcc={vs_primary['balanced_accuracy']:.4f} MF1={vs_primary['macro_f1']:.4f} "
            f"Sel={vs_primary['selection_score']:.4f} | best_ep={best_epoch}"
        )

        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        if epoch >= min_early_stop_epoch and epochs_no_improve >= patience:
            print(f"Early stopping triggered at epoch {epoch} (best_epoch={best_epoch}, patience={patience}).")
            break

    total_seconds = time.time() - t0
    peak_vram_mb = round(torch.cuda.max_memory_allocated(device) / (1024 ** 2), 2) if device.type == "cuda" else 0.0

    # En iyi checkpoint ile val_select, val_eval (tarafsız holdout) ve val_full değerlendirmesi
    ckpt = torch.load(best_ckpt_path, map_location=device, weights_only=False)
    model.load_state_dict(ckpt["model_state_dict"])

    vs_y, vs_poolings, _ = evaluate_all_poolings_4class(
        model, val_select_loader, criterion, device, primary_pooling=train_pooling, lse_tau=lse_tau
    )
    ve_y, ve_poolings, ve_best = evaluate_all_poolings_4class(
        model, val_eval_loader, criterion, device, primary_pooling=train_pooling, lse_tau=lse_tau
    )

    val_full_ds = Exp5BagDataset(all_val_recs, patch_size=patch_size, split_name="validation")
    val_full_loader = DataLoader(
        val_full_ds,
        batch_size=batch_size,
        shuffle=False,
        collate_fn=collate_mil_bags,
        num_workers=0,
        pin_memory=(device.type == "cuda"),
    )
    vf_y, vf_poolings, vf_best = evaluate_all_poolings_4class(
        model, val_full_loader, criterion, device, primary_pooling=train_pooling, lse_tau=lse_tau
    )

    select_set = {r["raw_id"] for r in val_select_recs}
    pred_rows = []
    for i, r in enumerate(all_val_recs):
        probs_p = vf_poolings[train_pooling]["probs"][i]
        pred_idx = int(vf_poolings[train_pooling]["y_pred"][i])
        pred_rows.append({
            "raw_id": r["raw_id"],
            "family_id": r["family_id"],
            "val_subset": "val_select" if r["raw_id"] in select_set else "val_eval",
            "domain": r["domain"],
            "method": r["method"],
            "payload": r["payload"],
            "n_patches": int(val_full_ds.bag_lengths[i]),
            "y_true": int(vf_y[i]),
            "y_true_name": CLASS_NAMES[int(vf_y[i])],
            "y_pred": pred_idx,
            "y_pred_name": CLASS_NAMES[pred_idx],
            "prob_raw": round(float(probs_p[0]), 6),
            "prob_lsb": round(float(probs_p[1]), 6),
            "prob_bpcs": round(float(probs_p[2]), 6),
            "prob_pvd": round(float(probs_p[3]), 6),
        })
    save_csv_rows(out_dir / "val_predictions_full.csv", pred_rows)

    def strip_arrays(pool_dict):
        return {
            pm: {k: v for k, v in m.items() if k not in ("y_pred", "probs")}
            for pm, m in pool_dict.items()
        }

    config = {
        "experiment": f"exp5_4class_{srm_mode}_{train_pooling}",
        "model": "Exp5SRMStegNet",
        "srm_mode": srm_mode,
        "num_classes": len(CLASS_NAMES),
        "class_names": CLASS_NAMES,
        "total_params": total_params,
        "trainable_params": trainable_params,
        "frozen_srm_params": frozen_params,
        "tlu_threshold": tlu_threshold,
        "seed": seed,
        "device": device_name,
        "amp_enabled": amp_enabled,
        "patch_mode": patch_mode,
        "train_pooling": train_pooling,
        "lse_tau": lse_tau,
        "loss": "CrossEntropyLoss(unweighted)",
        "selection_split": "val_select",
        "selection_criterion": "0.5 * balanced_accuracy + 0.5 * macro_f1",
        "optimizer": "AdamW",
        "lr": lr,
        "weight_decay": weight_decay,
        "grad_clip_norm": grad_clip_norm,
        "scheduler": "ReduceLROnPlateau(mode='max', factor=0.5, patience=3, min_lr=1e-5)",
        "sampler": f"WeightedRandomSampler(4-class balanced, num_samples={sampler_num_bags})",
        "micro_batch_size_bags": batch_size,
        "gradient_accumulation_steps": gradient_accumulation_steps,
        "effective_batch_size_bags": effective_batch_size,
        "micro_batches_per_epoch": micro_batches_per_epoch,
        "optimizer_updates_per_epoch": updates_per_epoch,
        "max_epochs": max_epochs,
        "patience": patience,
        "min_early_stop_epoch": min_early_stop_epoch,
        "peak_vram_mb": peak_vram_mb,
        "shape_trace": shape_trace,
        "test_accessed": False,
    }
    (out_dir / "config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")

    val_eval_breakdowns = compute_subgroup_breakdowns_4class(val_eval_recs, ve_y, ve_poolings)
    val_full_breakdowns = compute_subgroup_breakdowns_4class(all_val_recs, vf_y, vf_poolings)

    payload_method_rows = []
    for pm in POOLING_METHODS:
        for cell_key, cell in val_eval_breakdowns[pm]["by_payload_method"].items():
            payload_method_rows.append({
                "val_split": "val_eval",
                "pooling": pm,
                "payload": cell["payload"],
                "method": cell["method"],
                "n": cell["n"],
                "recall": round(cell["recall"], 6),
                "pred_RAW": cell["pred_counts"]["RAW"],
                "pred_LSB": cell["pred_counts"]["LSB"],
                "pred_BPCS": cell["pred_counts"]["BPCS"],
                "pred_PVD": cell["pred_counts"]["PVD"],
            })
    save_csv_rows(out_dir / "payload_method_breakdown.csv", payload_method_rows)

    metrics = {
        "config": config,
        "split_summary": split_summary,
        "train_patches": int(train_ds.bag_lengths.sum()),
        "val_select_patches": int(val_select_ds.bag_lengths.sum()),
        "val_eval_patches": int(val_eval_ds.bag_lengths.sum()),
        "val_full_patches": int(val_full_ds.bag_lengths.sum()),
        "epochs_completed": len(history),
        "best_epoch": best_epoch,
        "total_training_seconds": round(total_seconds, 2),
        "val_select_primary": strip_arrays(vs_poolings)[train_pooling],
        "val_eval_primary_unbiased": strip_arrays(ve_poolings)[train_pooling],
        "val_full_primary": strip_arrays(vf_poolings)[train_pooling],
        "val_select_all_poolings": strip_arrays(vs_poolings),
        "val_eval_all_poolings": strip_arrays(ve_poolings),
        "val_full_all_poolings": strip_arrays(vf_poolings),
        "val_eval_breakdowns": val_eval_breakdowns,
        "val_full_breakdowns": val_full_breakdowns,
    }
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    save_training_plots(history, out_dir, title_prefix=f"[EXP5 {srm_mode}] ")
    save_confusion_matrix_plot(
        ve_best["confusion_matrix"],
        out_dir / "confusion_matrix_val_eval.png",
        title=f"[EXP5 {srm_mode}] Val-Eval Holdout 4x4 CM (n={len(val_eval_recs)})",
    )
    save_confusion_matrix_plot(
        vf_best["confusion_matrix"],
        out_dir / "confusion_matrix_val_full.png",
        title=f"[EXP5 {srm_mode}] Val-Full 4x4 CM (n={len(all_val_recs)})",
    )

    del model, optimizer, scheduler, train_loader, val_select_loader, val_eval_loader, val_full_loader
    del train_ds, val_select_ds, val_eval_ds, val_full_ds
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    return metrics
