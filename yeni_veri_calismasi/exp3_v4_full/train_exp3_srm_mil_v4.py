import csv
import gc
import json
import math
import random
import sys
import time
from collections import Counter, defaultdict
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
EXP3_DIR = THIS_DIR.parent / "exp3_srm_mil"
EXP2_DIR = THIS_DIR.parent / "exp2_mil_raw_vs_stego"
for p in (EXP2_DIR, EXP3_DIR, THIS_DIR):
    if p.exists() and str(p) not in sys.path:
        sys.path.insert(0, str(p))

from dataset_mil_v2 import (
    PATCH_SIZE,
    ManifestBagDataset,
    collate_mil_bags,
    load_train_val_manifest,
)
from model_srm_stegnet import SRMStegNet

DOMAINS = ["BCC_pokemon", "FC_full_color", "Gray", "SSC_android_icon"]
POOLING_METHODS = ["max", "top2", "norm_lse"]
METHODS = ["LSB", "PVD", "BPCS"]


def set_seed(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False


def split_validation_select_holdout(
    val_records,
    select_per_domain: int = 12,
    seed: int = 42,
):
    """Split validation records deterministically into val_select and val_eval by family_id & domain.

    Each family_id is kept completely atomic so near-duplicates / multi-form families never split
    across val_select (used for checkpointing/early stopping) and val_eval (unbiased holdout).
    """
    rng = random.Random(seed + 1000)

    by_domain_family = defaultdict(lambda: defaultdict(list))
    for r in val_records:
        by_domain_family[r["domain"]][r["family_id"]].append(r)

    select_raw_ids = set()
    eval_raw_ids = set()
    select_family_ids = set()
    eval_family_ids = set()
    domain_split_summary = {}

    for dom in DOMAINS:
        fam_items = list(by_domain_family[dom].items())
        fam_items.sort(key=lambda x: x[0])
        rng.shuffle(fam_items)

        sel_fams = []
        sel_raw_count = 0
        eval_fams = []
        for fam_id, recs in fam_items:
            raw_cnt = len({r["raw_id"] for r in recs})
            if sel_raw_count + raw_cnt <= select_per_domain:
                sel_fams.append((fam_id, recs))
                sel_raw_count += raw_cnt
            else:
                eval_fams.append((fam_id, recs))

        for fam_id, recs in sel_fams:
            select_family_ids.add(fam_id)
            for r in recs:
                select_raw_ids.add(r["raw_id"])

        for fam_id, recs in eval_fams:
            eval_family_ids.add(fam_id)
            for r in recs:
                eval_raw_ids.add(r["raw_id"])

        domain_split_summary[dom] = {
            "val_select_raw_ids": len({r["raw_id"] for _, recs in sel_fams for r in recs}),
            "val_eval_raw_ids": len({r["raw_id"] for _, recs in eval_fams for r in recs}),
            "val_select_images": sum(len(recs) for _, recs in sel_fams),
            "val_eval_images": sum(len(recs) for _, recs in eval_fams),
        }

    assert len(select_raw_ids & eval_raw_ids) == 0, "raw_id leakage between val_select and val_eval!"
    assert len(select_family_ids & eval_family_ids) == 0, "family_id leakage between val_select and val_eval!"

    val_select_recs = [r for r in val_records if r["raw_id"] in select_raw_ids]
    val_eval_recs = [r for r in val_records if r["raw_id"] in eval_raw_ids]
    return val_select_recs, val_eval_recs, domain_split_summary


def summarize_records(records):
    raw_ids = sorted({r["raw_id"] for r in records})
    family_ids = sorted({r["family_id"] for r in records})
    return {
        "n_images": len(records),
        "n_raw_ids": len(raw_ids),
        "n_family_ids": len(family_ids),
        "n_raw": sum(1 for r in records if r["label"] == 0),
        "n_stego": sum(1 for r in records if r["label"] == 1),
        "by_domain": dict(sorted(Counter(r["domain"] for r in records).items())),
        "by_method": dict(sorted(Counter(r["method"] for r in records).items())),
        "by_payload": dict(sorted(Counter(r["payload"] for r in records).items())),
    }


def make_bag_sampler(dataset: ManifestBagDataset, num_samples: int, seed: int):
    labels = dataset.labels
    class_counts = np.bincount(labels, minlength=2)
    class_weights = 1.0 / np.maximum(class_counts, 1)
    sample_weights = class_weights[labels].astype(np.float64)
    gen = torch.Generator().manual_seed(seed)
    return WeightedRandomSampler(
        weights=torch.from_numpy(sample_weights),
        num_samples=int(num_samples),
        replacement=True,
        generator=gen,
    )


def pool_bag_scores(patch_scores: torch.Tensor, bag_lengths, method: str = "norm_lse", lse_tau: float = 1.0):
    splits = torch.split(patch_scores, list(bag_lengths), dim=0)
    out_scores = []
    for sp, k_len in zip(splits, bag_lengths):
        if method == "max":
            out_scores.append(sp.max())
        elif method == "top2":
            m = min(2, k_len)
            topk_vals, _ = torch.topk(sp, k=m, dim=0)
            out_scores.append(topk_vals.mean())
        elif method == "norm_lse":
            out_scores.append(lse_tau * (torch.logsumexp(sp / lse_tau, dim=0) - math.log(k_len)))
        else:
            raise ValueError(f"Bilinmeyen pooling yöntemi: {method}")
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

    raw_probs = probs_stego[y_true == 0]
    stego_probs = probs_stego[y_true == 1]

    return {
        "accuracy": acc,
        "balanced_accuracy": bacc,
        "roc_auc": roc_auc,
        "macro_precision": float(p_mac),
        "macro_recall": float(r_mac),
        "macro_f1": float(f_mac),
        "raw_precision": float(p_cls[0]),
        "stego_precision": float(p_cls[1]),
        "raw_recall": float(r_cls[0]),
        "stego_recall": float(r_cls[1]),
        "pred_stego_rate": pred_stego_rate,
        "selection_score": float(sel_score),
        "prob_summary": {
            "all_min": float(np.min(probs_stego)),
            "all_mean": float(np.mean(probs_stego)),
            "all_max": float(np.max(probs_stego)),
            "raw_mean": float(np.mean(raw_probs)) if len(raw_probs) else None,
            "stego_mean": float(np.mean(stego_probs)) if len(stego_probs) else None,
        },
        "per_class": {
            "RAW": {"precision": float(p_cls[0]), "recall": float(r_cls[0]), "f1": float(f_cls[0]), "support": int(sup_cls[0])},
            "STEGO": {"precision": float(p_cls[1]), "recall": float(r_cls[1]), "f1": float(f_cls[1]), "support": int(sup_cls[1])},
        },
        "confusion_matrix": cm.tolist(),
        "y_pred": y_pred,
        "prob_stego": probs_stego,
    }


def evaluate_all_poolings(model, loader, criterion, device, primary_pooling: str, lse_tau: float = 1.0):
    model.eval()
    all_patch_scores = []
    all_bag_lengths = []
    all_y = []

    with torch.inference_mode():
        for all_patches, bag_lengths, bag_labels in loader:
            all_patches = all_patches.to(device, non_blocking=True)
            patch_logits = model(all_patches)
            patch_scores = (patch_logits[:, 1] - patch_logits[:, 0]).detach().cpu()
            all_patch_scores.append(patch_scores)
            all_bag_lengths.extend(bag_lengths)
            all_y.extend(bag_labels.numpy().tolist())
            del all_patches, patch_logits, patch_scores

    cat_scores = torch.cat(all_patch_scores, dim=0)
    y_true = np.array(all_y, dtype=np.int64)
    bag_lens_arr = np.array(all_bag_lengths, dtype=np.int64)
    unique_ks = sorted(set(int(k) for k in bag_lens_arr))

    pooling_results = {}
    for pm in POOLING_METHODS:
        pooled_t = pool_bag_scores(cat_scores, all_bag_lengths, method=pm, lse_tau=lse_tau)
        loss_val = float(criterion(pooled_t, torch.from_numpy(y_true).float()).item())
        m = compute_binary_metrics(y_true, pooled_t.numpy())
        m["loss"] = loss_val

        bag_size_bias = {}
        groups = [("n_patches_eq_1", bag_lens_arr == 1), ("n_patches_gt_1", bag_lens_arr > 1)]
        for k_val in unique_ks:
            groups.append((f"K_eq_{k_val}", bag_lens_arr == k_val))

        for grp_name, mask in groups:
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
                "stego_recall": sub_m["stego_recall"],
                "pred_stego_rate": sub_m["pred_stego_rate"],
                "prob_mean": sub_m["prob_summary"]["all_mean"],
            }
        m["bag_size_bias"] = bag_size_bias
        pooling_results[pm] = m

    return y_true, pooling_results, pooling_results[primary_pooling]


def compute_subgroup_breakdowns(records, y_true: np.ndarray, pooling_results: dict):
    out = {}
    for pm in POOLING_METHODS:
        yp = pooling_results[pm]["y_pred"]
        pr = pooling_results[pm]["prob_stego"]

        by_domain = {}
        for dom in DOMAINS:
            idx = [i for i, r in enumerate(records) if r["domain"] == dom]
            if not idx:
                continue
            yt_d, yp_d, pr_d = y_true[idx], yp[idx], pr[idx]
            _, _, f_m, _ = precision_recall_fscore_support(yt_d, yp_d, average="macro", zero_division=0)
            by_domain[dom] = {
                "n": len(idx),
                "accuracy": float(accuracy_score(yt_d, yp_d)),
                "balanced_accuracy": float(balanced_accuracy_score(yt_d, yp_d)),
                "roc_auc": float(roc_auc_score(yt_d, pr_d)) if len(np.unique(yt_d)) == 2 else None,
                "macro_f1": float(f_m),
                "raw_recall": float(np.mean(yp_d[yt_d == 0] == 0)) if np.any(yt_d == 0) else None,
                "stego_recall": float(np.mean(yp_d[yt_d == 1] == 1)) if np.any(yt_d == 1) else None,
                "pred_stego_rate": float(np.mean(yp_d == 1)),
            }

        by_method = {}
        for meth in METHODS:
            idx = [i for i, r in enumerate(records) if r["label"] == 1 and r["method"] == meth]
            if not idx:
                continue
            yp_m = yp[idx]
            pr_m = pr[idx]
            by_method[meth] = {
                "n_stego": len(idx),
                "stego_recall": float(np.mean(yp_m == 1)),
                "fn_count": int(np.sum(yp_m == 0)),
                "prob_mean": float(np.mean(pr_m)),
            }

        out[pm] = {"by_domain": by_domain, "by_method": by_method}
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
    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    ax.imshow(cm, cmap="Blues")
    ax.set_xticks([0, 1], ["RAW (0)", "STEGO (1)"])
    ax.set_yticks([0, 1], ["RAW (0)", "STEGO (1)"])
    ax.set_xlabel("Tahmin")
    ax.set_ylabel("Gerçek")
    ax.set_title(title)
    for r in range(2):
        for c in range(2):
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
    axes[0].set_ylabel("BCE Loss")
    axes[0].set_title(f"{title_prefix}Loss")
    axes[0].legend()
    axes[0].grid(alpha=0.3)

    axes[1].plot(epochs, [h["val_balanced_accuracy"] for h in history], marker="o", label="Val-Select Balanced Acc")
    axes[1].plot(epochs, [h["val_roc_auc"] or 0.0 for h in history], marker="s", label="Val-Select ROC-AUC")
    axes[1].plot(epochs, [h["val_pred_stego_rate"] for h in history], marker="^", linestyle="--", label="Pred STEGO Rate")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Skor")
    axes[1].set_ylim(-0.05, 1.05)
    axes[1].set_title(f"{title_prefix}Val-Select Balanced Acc & ROC-AUC")
    axes[1].legend()
    axes[1].grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig(out_dir / "loss_accuracy_curves.png", dpi=150)
    plt.close(fig)


def run_exp3_v4_experiment(
    manifest_path: Path,
    data_root: Path,
    out_dir: Path,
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
    assert batch_size >= 1 and gradient_accumulation_steps >= 1
    set_seed(seed)

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if require_gpu and not torch.cuda.is_available():
        raise RuntimeError("GPU bulunamadı! Colab Runtime -> Change runtime type -> GPU seçin.")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    device_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu"
    amp_enabled = bool(use_amp and device.type == "cuda")

    all_train_recs, all_val_recs, filtered_small = load_train_val_manifest(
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

    # Split integrity assertions (RAW ID and Family ID)
    tr_raw = {r["raw_id"] for r in all_train_recs}
    vs_raw = {r["raw_id"] for r in val_select_recs}
    ve_raw = {r["raw_id"] for r in val_eval_recs}
    tr_fam = {r["family_id"] for r in all_train_recs}
    vs_fam = {r["family_id"] for r in val_select_recs}
    ve_fam = {r["family_id"] for r in val_eval_recs}

    assert len(tr_raw & vs_raw) == 0 and len(tr_raw & ve_raw) == 0 and len(vs_raw & ve_raw) == 0
    assert len(tr_fam & vs_fam) == 0 and len(tr_fam & ve_fam) == 0 and len(vs_fam & ve_fam) == 0

    split_summary = {
        "train": summarize_records(all_train_recs),
        "val_select": summarize_records(val_select_recs),
        "val_eval": summarize_records(val_eval_recs),
        "val_full": summarize_records(all_val_recs),
        "val_split_by_domain": val_split_summary,
        "filtered_small_images": {
            "train": len(filtered_small["train"]),
            "validation": len(filtered_small["validation"]),
        },
        "overlap_raw_id": 0,
        "overlap_family_id": 0,
    }

    print(
        f"[EXP3-v4 {train_pooling}] Device: {device_name} | AMP: {amp_enabled} | "
        f"Train bags: {len(all_train_recs)} ({split_summary['train']['n_raw_ids']} families) | "
        f"Val-Select: {len(val_select_recs)} ({split_summary['val_select']['n_raw_ids']} families) | "
        f"Val-Eval (Holdout): {len(val_eval_recs)} ({split_summary['val_eval']['n_raw_ids']} families)"
    )

    train_ds = ManifestBagDataset(all_train_recs, patch_size=patch_size, split_name="train")
    val_select_ds = ManifestBagDataset(val_select_recs, patch_size=patch_size, split_name="validation")
    val_eval_ds = ManifestBagDataset(val_eval_recs, patch_size=patch_size, split_name="validation")

    train_sampler = make_bag_sampler(train_ds, num_samples=sampler_num_bags, seed=seed)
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
    model = SRMStegNet(tlu_threshold=tlu_threshold, num_classes=2).to(device)
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    frozen_params = total_params - trainable_params

    model.eval()
    with torch.no_grad():
        dummy = torch.zeros(2, 3, patch_size, patch_size, device=device)
        _, shape_trace = model(dummy, return_shapes=True)
        del dummy

    criterion = nn.BCEWithLogitsLoss()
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

    print(
        f"  batch_size={batch_size}, grad_accum={gradient_accumulation_steps} (eff={effective_batch_size}) | "
        f"micro_batches/epoch={micro_batches_per_epoch}, updates/epoch={updates_per_epoch} | max_epochs={max_epochs}"
    )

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
        sampler_raw = 0
        sampler_stego = 0
        grad_norm_sum = 0.0
        n_updates = 0

        optimizer.zero_grad(set_to_none=True)
        total_batches = len(train_loader)

        for step_idx, (all_patches, bag_lengths, bag_labels) in enumerate(train_loader):
            y_np = bag_labels.numpy()
            sampler_raw += int(np.sum(y_np == 0))
            sampler_stego += int(np.sum(y_np == 1))

            all_patches = all_patches.to(device, non_blocking=True)
            bag_labels_f = bag_labels.to(device, non_blocking=True).float()

            patch_logits = model(all_patches)
            patch_scores = patch_logits[:, 1] - patch_logits[:, 0]
            bag_scores = pool_bag_scores(patch_scores, bag_lengths, method=train_pooling, lse_tau=lse_tau)
            raw_loss = criterion(bag_scores, bag_labels_f)

            rem = total_batches - (step_idx // gradient_accumulation_steps) * gradient_accumulation_steps
            window_size = min(gradient_accumulation_steps, rem)
            scaled_loss = raw_loss / float(window_size)
            scaled_loss.backward()

            bs = len(bag_lengths)
            running_loss += float(raw_loss.item()) * bs
            n_bags_seen += bs

            del all_patches, bag_labels_f, patch_logits, patch_scores, bag_scores, raw_loss, scaled_loss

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

        # Evaluate ONLY on val_select during training so val_eval remains strictly untouched!
        _, vs_all_poolings, vs_primary = evaluate_all_poolings(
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
            "sampler_raw_bags": sampler_raw,
            "sampler_stego_bags": sampler_stego,
            "val_loss": round(vs_primary["loss"], 6),
            "val_accuracy": round(vs_primary["accuracy"], 6),
            "val_balanced_accuracy": round(vs_primary["balanced_accuracy"], 6),
            "val_roc_auc": round(vs_primary["roc_auc"], 6) if vs_primary["roc_auc"] is not None else None,
            "val_macro_f1": round(vs_primary["macro_f1"], 6),
            "val_raw_recall": round(vs_primary["raw_recall"], 6),
            "val_stego_recall": round(vs_primary["stego_recall"], 6),
            "val_pred_stego_rate": round(vs_primary["pred_stego_rate"], 6),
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
                "roc_auc": round(m_pm["roc_auc"], 6) if m_pm["roc_auc"] is not None else None,
                "macro_f1": round(m_pm["macro_f1"], 6),
                "raw_recall": round(m_pm["raw_recall"], 6),
                "stego_recall": round(m_pm["stego_recall"], 6),
                "pred_stego_rate": round(m_pm["pred_stego_rate"], 6),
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
                    "train_pooling": train_pooling,
                },
                best_ckpt_path,
            )
        else:
            epochs_no_improve += 1

        save_csv_rows(out_dir / "history.csv", history)
        save_csv_rows(out_dir / "pooling_history.csv", pooling_history)

        auc_str = f"{vs_primary['roc_auc']:.4f}" if vs_primary["roc_auc"] is not None else "N/A"
        print(
            f"Epoch {epoch:02d}/{max_epochs} ({ep_sec:.1f}s) | lr={current_lr:.1e} | tr_loss={train_loss:.4f} | "
            f"val_sel_bacc={vs_primary['balanced_accuracy']:.4f} val_sel_auc={auc_str} "
            f"(RAW_R={vs_primary['raw_recall']:.3f}, STEGO_R={vs_primary['stego_recall']:.3f}, "
            f"pred_stego={vs_primary['pred_stego_rate']:.3f}) | best_ep={best_epoch}"
        )

        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        if epoch >= min_early_stop_epoch and epochs_no_improve >= patience:
            print(f"Early stopping triggered at epoch {epoch} (best_epoch={best_epoch}, patience={patience}).")
            break

    total_seconds = time.time() - t0
    peak_vram_mb = round(torch.cuda.max_memory_allocated(device) / (1024 ** 2), 2) if device.type == "cuda" else 0.0

    # Load best checkpoint and evaluate once on val_select, val_eval (unbiased holdout), and val_full
    ckpt = torch.load(best_ckpt_path, map_location=device, weights_only=False)
    model.load_state_dict(ckpt["model_state_dict"])

    vs_y, vs_poolings, vs_best = evaluate_all_poolings(
        model, val_select_loader, criterion, device, primary_pooling=train_pooling, lse_tau=lse_tau
    )
    ve_y, ve_poolings, ve_best = evaluate_all_poolings(
        model, val_eval_loader, criterion, device, primary_pooling=train_pooling, lse_tau=lse_tau
    )

    val_full_ds = ManifestBagDataset(all_val_recs, patch_size=patch_size, split_name="validation")
    val_full_loader = DataLoader(
        val_full_ds,
        batch_size=batch_size,
        shuffle=False,
        collate_fn=collate_mil_bags,
        num_workers=0,
        pin_memory=(device.type == "cuda"),
    )
    vf_y, vf_poolings, vf_best = evaluate_all_poolings(
        model, val_full_loader, criterion, device, primary_pooling=train_pooling, lse_tau=lse_tau
    )

    select_set = {r["raw_id"] for r in val_select_recs}
    pred_rows = []
    for i, r in enumerate(all_val_recs):
        pred_rows.append({
            "raw_id": r["raw_id"],
            "family_id": r["family_id"],
            "val_subset": "val_select" if r["raw_id"] in select_set else "val_eval",
            "domain": r["domain"],
            "method": r["method"],
            "payload": r["payload"],
            "n_patches": int(val_full_ds.bag_lengths[i]),
            "y_true": int(vf_y[i]),
            "pred_max": int(vf_poolings["max"]["y_pred"][i]),
            "prob_max": round(float(vf_poolings["max"]["prob_stego"][i]), 6),
            "pred_top2": int(vf_poolings["top2"]["y_pred"][i]),
            "prob_top2": round(float(vf_poolings["top2"]["prob_stego"][i]), 6),
            "pred_norm_lse": int(vf_poolings["norm_lse"]["y_pred"][i]),
            "prob_norm_lse": round(float(vf_poolings["norm_lse"]["prob_stego"][i]), 6),
        })
    save_csv_rows(out_dir / "val_predictions_full.csv", pred_rows)

    def strip_arrays(pool_dict):
        return {
            pm: {k: v for k, v in m.items() if k not in ("y_pred", "prob_stego")}
            for pm, m in pool_dict.items()
        }

    config = {
        "experiment": f"exp3_v4_full_{train_pooling}",
        "model": "SRMStegNet",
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
        "selection_split": "val_select",
        "selection_criterion": "0.5 * balanced_accuracy + 0.5 * roc_auc",
        "optimizer": "AdamW",
        "lr": lr,
        "weight_decay": weight_decay,
        "grad_clip_norm": grad_clip_norm,
        "scheduler": "ReduceLROnPlateau(mode='max', factor=0.5, patience=3, min_lr=1e-5)",
        "sampler": f"WeightedRandomSampler(bag-level, num_samples={sampler_num_bags})",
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
        "val_eval_breakdowns": compute_subgroup_breakdowns(val_eval_recs, ve_y, ve_poolings),
        "val_full_breakdowns": compute_subgroup_breakdowns(all_val_recs, vf_y, vf_poolings),
    }
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    save_training_plots(history, out_dir, title_prefix=f"[EXP3-v4 {train_pooling}] ")
    save_confusion_matrix_plot(
        ve_best["confusion_matrix"],
        out_dir / "confusion_matrix_val_eval.png",
        title=f"[EXP3-v4 {train_pooling}] Val-Eval Holdout CM (n={len(val_eval_recs)})",
    )
    save_confusion_matrix_plot(
        vf_best["confusion_matrix"],
        out_dir / "confusion_matrix_val_full.png",
        title=f"[EXP3-v4 {train_pooling}] Val-Full CM (n={len(all_val_recs)})",
    )

    del model, optimizer, scheduler, train_loader, val_select_loader, val_eval_loader, val_full_loader
    del train_ds, val_select_ds, val_eval_ds, val_full_ds
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    return metrics
