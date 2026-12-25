"""
EXP3 v3 – Bellek-Güvenli SRMStegNet + MIL Eğitim Modülü (train_exp3_srm_mil_v3.py)

V2'deki CUDA Out of Memory hatasını gidermek için:
- batch_size = 4, gradient_accumulation_steps = 4 (etkin batch = 16 bag)
- Son eksik grup dahil doğru loss ölçeklemesi (loss / group_steps)
- Optimizer güncellemesi, gradient clipping (1.0) ve zero_grad(set_to_none=True) yalnızca
  accumulation penceresi tamamlandığında çalışır.
- Validation aşamasında torch.inference_mode() ve batch_size = 4 kullanılır; gereksiz tensör
  referansları temizlenip CUDA cache boşaltılır.
- AMP varsayılan olarak kapalıdır (use_amp=False): ±1/255 düzeyindeki steganografi kalıntılarında
  SRM ve TLU sayısal kararlılığını korumak için FP32 tercih edilir; use_amp=True seçilse dahi
  SRM + TLU ve pooling + loss FP32'de tutulur.
- Eski outputs_exp3_v2_* klasörlerine veya checkpoint'lere dokunmaz/yüklemez; yalnızca
  outputs_exp3_v3_max ve outputs_exp3_v3_norm_lse kullanır.
"""

import csv
import gc
import json
import math
import random
import sys
import time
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

_THIS_DIR = Path(__file__).resolve().parent
_CANDIDATE_V2_DIRS = [
    _THIS_DIR,
    _THIS_DIR.parent / "exp2_mil_raw_vs_stego",
    Path("/content/drive/MyDrive/YZM365_YENI_VERI_EXP2"),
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

DOMAINS = ("SSC_android_icon", "BCC_pokemon", "Gray", "FC_full_color")
POOLING_METHODS = ("max", "top2", "norm_lse")


def set_seed(seed: int = 42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False


def select_domain_balanced_subset(records, n_per_domain: int, seed: int = 42):
    rng = random.Random(seed)
    by_domain = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in records:
        by_domain[r["domain"]][r["raw_id"]].append(r)

    chosen_by_domain = {}
    out = []
    for dom in DOMAINS:
        rids = sorted(by_domain[dom].keys())
        assert len(rids) >= n_per_domain, (
            f"Domain={dom} için yeterli raw_id yok: {len(rids)} < {n_per_domain}"
        )
        rng.shuffle(rids)
        picked = sorted(rids[:n_per_domain])
        chosen_by_domain[dom] = picked
        for rid in picked:
            items = by_domain[dom][rid]
            assert len(items) == 13, f"raw_id={rid} için 13 görsel bekleniyordu, {len(items)} bulundu."
            out.extend(items)
    return out, chosen_by_domain


def summarize_records_distribution(records):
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
            for dom in DOMAINS
        },
        "by_method": dict(collections.Counter(r["method"] for r in records)),
        "by_payload": dict(collections.Counter(r["payload"] for r in records)),
        "by_n_patches_raw": dict(collections.Counter(len(r["patch_coords"]) for r in raw_recs)),
    }


def select_exp3_v3_subsets(
    manifest_path: Path,
    data_root: Path,
    patch_mode: str = "stride64_edge",
    patch_size: int = PATCH_SIZE,
    train_per_domain: int = 25,
    val_per_domain: int = 2,
    seed: int = 42,
):
    train_all, val_all, filtered_small = load_train_val_manifest(
        manifest_path, data_root, patch_mode=patch_mode, min_size=patch_size
    )
    train_recs, tr_dom_ids = select_domain_balanced_subset(train_all, n_per_domain=train_per_domain, seed=seed)
    val_recs, va_dom_ids = select_domain_balanced_subset(val_all, n_per_domain=val_per_domain, seed=seed)

    tr_rids = {r["raw_id"] for r in train_recs}
    va_rids = {r["raw_id"] for r in val_recs}
    tr_fams = {r["family_id"] for r in train_recs}
    va_fams = {r["family_id"] for r in val_recs}
    assert len(tr_rids & va_rids) == 0, "Train ve validation arasında raw_id kesişimi!"
    assert len(tr_fams & va_fams) == 0, "Train ve validation arasında family_id kesişimi!"

    info = {
        "train_per_domain": train_per_domain,
        "val_per_domain": val_per_domain,
        "train_raw_ids_by_domain": tr_dom_ids,
        "val_raw_ids_by_domain": va_dom_ids,
        "raw_id_overlap": 0,
        "family_id_overlap": 0,
        "train_distribution": summarize_records_distribution(train_recs),
        "val_distribution": summarize_records_distribution(val_recs),
        "test_accessed": False,
    }
    return train_recs, val_recs, filtered_small, info


def pool_bag_scores(patch_scores: torch.Tensor, bag_lengths, method: str = "max", lse_tau: float = 1.0):
    assert method in POOLING_METHODS, f"Geçersiz pooling: {method}. Seçenekler: {POOLING_METHODS}"
    splits = torch.split(patch_scores.float(), bag_lengths, dim=0)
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


def evaluate_all_poolings(model, val_loader, criterion, device, primary_pooling: str, lse_tau: float = 1.0):
    model.eval()
    all_patch_scores = []
    all_bag_lengths = []
    all_y = []

    with torch.inference_mode():
        for all_patches, bag_lengths, bag_labels in val_loader:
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


def save_plots(history, best_cm, out_dir: Path, title_prefix: str = ""):
    epochs = [h["epoch"] for h in history]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8))

    axes[0].plot(epochs, [h["train_loss"] for h in history], marker="o", label="Train Loss")
    axes[0].plot(epochs, [h["val_loss"] for h in history], marker="s", label="Val Loss")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("BCE Loss")
    axes[0].set_title(f"{title_prefix}Loss")
    axes[0].legend()
    axes[0].grid(alpha=0.3)

    axes[1].plot(epochs, [h["val_balanced_accuracy"] for h in history], marker="o", label="Val Balanced Acc")
    axes[1].plot(epochs, [h["val_roc_auc"] or 0.0 for h in history], marker="s", label="Val ROC-AUC")
    axes[1].plot(epochs, [h["val_pred_stego_rate"] for h in history], marker="^", linestyle="--", label="Pred STEGO Rate")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Skor")
    axes[1].set_ylim(-0.05, 1.05)
    axes[1].set_title(f"{title_prefix}Balanced Acc & ROC-AUC")
    axes[1].legend()
    axes[1].grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig(out_dir / "loss_accuracy_curves.png", dpi=150)
    plt.close(fig)

    cm = np.array(best_cm)
    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    ax.imshow(cm, cmap="Blues")
    ax.set_xticks([0, 1], ["RAW (0)", "STEGO (1)"])
    ax.set_yticks([0, 1], ["RAW (0)", "STEGO (1)"])
    ax.set_xlabel("Tahmin")
    ax.set_ylabel("Gerçek")
    ax.set_title(f"{title_prefix}Validation Confusion Matrix")
    for r in range(2):
        for c in range(2):
            ax.text(c, r, str(cm[r, c]), ha="center", va="center", color="black")
    plt.tight_layout()
    plt.savefig(out_dir / "confusion_matrix.png", dpi=150)
    plt.close(fig)


def run_exp3_v3_experiment(
    manifest_path: Path,
    data_root: Path,
    out_dir: Path,
    train_pooling: str,
    patch_mode: str = "stride64_edge",
    tlu_threshold: float = 3.0,
    lse_tau: float = 1.0,
    seed: int = 42,
    patch_size: int = PATCH_SIZE,
    train_per_domain: int = 25,
    val_per_domain: int = 2,
    batch_size: int = 4,
    gradient_accumulation_steps: int = 4,
    sampler_num_bags: int = 800,
    max_epochs: int = 10,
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

    t_start = time.time()
    train_recs, val_recs, filtered_small, subset_info = select_exp3_v3_subsets(
        manifest_path=manifest_path,
        data_root=data_root,
        patch_mode=patch_mode,
        patch_size=patch_size,
        train_per_domain=train_per_domain,
        val_per_domain=val_per_domain,
        seed=seed,
    )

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

    # Her iki kosuda da sifirdan ayni baslangic agirliklariyla bagimsiz model baslatilir (eski checkpoint yuklenmez)
    set_seed(seed)
    model = SRMStegNet(tlu_threshold=tlu_threshold, num_classes=2).to(device)
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    frozen_params = total_params - trainable_params

    with torch.inference_mode():
        sample_p, _, _ = next(iter(val_loader))
        _, shape_trace = model(sample_p[:min(4, sample_p.size(0))].to(device), return_shapes=True)
        del sample_p

    criterion = nn.BCEWithLogitsLoss()
    trainable_param_list = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(trainable_param_list, lr=lr, weight_decay=weight_decay)

    amp_enabled = bool(use_amp and torch.cuda.is_available())
    scaler = torch.amp.GradScaler("cuda", enabled=amp_enabled)

    micro_batches_per_epoch = len(train_loader)
    updates_per_epoch = math.ceil(micro_batches_per_epoch / gradient_accumulation_steps)
    total_optimizer_updates = updates_per_epoch * max_epochs
    effective_batch_size = batch_size * gradient_accumulation_steps

    print(
        f"[EXP3-v3 | train_pooling={train_pooling}] Device={device} ({device_name}) | AMP={amp_enabled} "
        f"| Train bags={len(train_ds)} (patches={int(train_ds.bag_lengths.sum())}) "
        f"| Val bags={len(val_ds)} (patches={int(val_ds.bag_lengths.sum())}) "
        f"| micro_bs={batch_size} x accum={gradient_accumulation_steps} (eff_bs={effective_batch_size}) "
        f"| {micro_batches_per_epoch} micro-batch/epoch -> {updates_per_epoch} updates/epoch "
        f"x {max_epochs} = {total_optimizer_updates} toplam güncelleme",
        flush=True,
    )

    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats(device)

    best_sel_score = -1.0
    best_epoch = 0
    best_all_poolings = None
    best_primary = None
    best_y_true = None
    history = []
    pooling_history = []

    for epoch in range(1, max_epochs + 1):
        ep_t0 = time.time()
        model.train()
        optimizer.zero_grad(set_to_none=True)

        tr_loss_sum = 0.0
        tr_correct = 0
        tr_total = 0
        grad_norms = []
        ep_updates = 0

        for step_idx, (all_patches, bag_lengths, bag_labels) in enumerate(train_loader):
            # Mevcut accumulation grubunun gerçek adım sayısı (son eksik grup için otomatik uyum)
            group_start = (step_idx // gradient_accumulation_steps) * gradient_accumulation_steps
            group_steps = min(gradient_accumulation_steps, micro_batches_per_epoch - group_start)

            all_patches = all_patches.to(device, non_blocking=True)
            bag_labels = bag_labels.to(device, non_blocking=True)

            if amp_enabled:
                with torch.amp.autocast("cuda", dtype=torch.float16):
                    patch_logits = model(all_patches)
                # Pooling ve loss daima FP32'de hesaplanir
                patch_scores = (patch_logits[:, 1] - patch_logits[:, 0]).float()
            else:
                patch_logits = model(all_patches)
                patch_scores = patch_logits[:, 1] - patch_logits[:, 0]

            bag_scores = pool_bag_scores(patch_scores, bag_lengths, method=train_pooling, lse_tau=lse_tau)
            loss = criterion(bag_scores, bag_labels.float())
            loss_scaled = loss / float(group_steps)

            if amp_enabled:
                scaler.scale(loss_scaled).backward()
            else:
                loss_scaled.backward()

            bs = bag_labels.size(0)
            tr_loss_sum += float(loss.detach().item()) * bs
            preds = (bag_scores.detach() >= 0.0).long()
            tr_correct += int((preds == bag_labels).sum().item())
            tr_total += bs

            del all_patches, bag_labels, patch_logits, patch_scores, bag_scores, loss, loss_scaled, preds

            is_step_boundary = ((step_idx + 1) % gradient_accumulation_steps == 0) or ((step_idx + 1) == micro_batches_per_epoch)
            if is_step_boundary:
                if amp_enabled:
                    scaler.unscale_(optimizer)
                    gnorm = float(torch.nn.utils.clip_grad_norm_(trainable_param_list, max_norm=grad_clip_norm))
                    scaler.step(optimizer)
                    scaler.update()
                else:
                    gnorm = float(torch.nn.utils.clip_grad_norm_(trainable_param_list, max_norm=grad_clip_norm))
                    optimizer.step()
                optimizer.zero_grad(set_to_none=True)
                grad_norms.append(gnorm)
                ep_updates += 1

        assert ep_updates == updates_per_epoch, f"Beklenen güncelleme={updates_per_epoch}, gerçekleşen={ep_updates}"

        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        tr_loss = tr_loss_sum / tr_total
        tr_acc = tr_correct / tr_total
        mean_grad_norm = float(np.mean(grad_norms))

        y_true_v, all_poolings, primary = evaluate_all_poolings(
            model, val_loader, criterion, device, primary_pooling=train_pooling, lse_tau=lse_tau
        )
        ep_dt = time.time() - ep_t0

        row = {
            "epoch": epoch,
            "train_loss": round(tr_loss, 6),
            "train_acc": round(tr_acc, 6),
            "mean_grad_norm": round(mean_grad_norm, 6),
            "optimizer_updates": ep_updates,
            "val_loss": round(primary["loss"], 6),
            "val_accuracy": round(primary["accuracy"], 6),
            "val_balanced_accuracy": round(primary["balanced_accuracy"], 6),
            "val_roc_auc": round(primary["roc_auc"], 6) if primary["roc_auc"] is not None else None,
            "val_macro_precision": round(primary["macro_precision"], 6),
            "val_macro_f1": round(primary["macro_f1"], 6),
            "val_raw_recall": round(primary["raw_recall"], 6),
            "val_stego_recall": round(primary["stego_recall"], 6),
            "val_pred_stego_rate": round(primary["pred_stego_rate"], 6),
            "val_selection_score": round(primary["selection_score"], 6),
            "lr": lr,
            "epoch_seconds": round(ep_dt, 2),
        }
        history.append(row)

        for pm in POOLING_METHODS:
            pm_m = all_poolings[pm]
            cm = pm_m["confusion_matrix"]
            pooling_history.append({
                "epoch": epoch,
                "train_pooling": train_pooling,
                "eval_pooling": pm,
                "train_loss": round(tr_loss, 6),
                "val_loss": round(pm_m["loss"], 6),
                "accuracy": round(pm_m["accuracy"], 6),
                "balanced_accuracy": round(pm_m["balanced_accuracy"], 6),
                "roc_auc": round(pm_m["roc_auc"], 6) if pm_m["roc_auc"] is not None else None,
                "macro_precision": round(pm_m["macro_precision"], 6),
                "raw_precision": round(pm_m["raw_precision"], 6),
                "stego_precision": round(pm_m["stego_precision"], 6),
                "macro_f1": round(pm_m["macro_f1"], 6),
                "raw_recall": round(pm_m["raw_recall"], 6),
                "stego_recall": round(pm_m["stego_recall"], 6),
                "pred_stego_rate": round(pm_m["pred_stego_rate"], 6),
                "selection_score": round(pm_m["selection_score"], 6),
                "tn": cm[0][0],
                "fp": cm[0][1],
                "fn": cm[1][0],
                "tp": cm[1][1],
            })

        print(
            f"Epoch {epoch:02d}/{max_epochs} ({ep_dt:.1f}s) | tr_loss={tr_loss:.4f} | val_loss={primary['loss']:.4f} | "
            f"AUC={primary['roc_auc']:.4f} BAcc={primary['balanced_accuracy']:.4f} F1={primary['macro_f1']:.4f} "
            f"(RAW_R={primary['raw_recall']:.4f}, STEGO_R={primary['stego_recall']:.4f}, pred_STEGO%={100*primary['pred_stego_rate']:.1f}%)",
            flush=True,
        )

        # Her epoch sonunda history.csv ve pooling_history.csv guncellenir (kesinti/OOM durumunda kaybi onler)
        with (out_dir / "history.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(history[0].keys()))
            writer.writeheader()
            writer.writerows(history)

        with (out_dir / "pooling_history.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(pooling_history[0].keys()))
            writer.writeheader()
            writer.writerows(pooling_history)

        if primary["selection_score"] > best_sel_score + 1e-6:
            best_sel_score = primary["selection_score"]
            best_epoch = epoch
            best_all_poolings = all_poolings
            best_primary = primary
            best_y_true = y_true_v
            torch.save(
                {
                    "epoch": epoch,
                    "model_state_dict": model.state_dict(),
                    "seed": seed,
                    "patch_mode": patch_mode,
                    "train_pooling": train_pooling,
                    "tlu_threshold": tlu_threshold,
                    "lr": lr,
                    "grad_clip_norm": grad_clip_norm,
                    "batch_size": batch_size,
                    "gradient_accumulation_steps": gradient_accumulation_steps,
                    "selection_score": best_sel_score,
                    "balanced_accuracy": primary["balanced_accuracy"],
                    "roc_auc": primary["roc_auc"],
                },
                out_dir / "best_model.pt",
            )

    total_seconds = time.time() - t_start
    peak_vram_mb = (
        round(torch.cuda.max_memory_allocated(device) / (1024 ** 2), 2)
        if torch.cuda.is_available()
        else None
    )

    with (out_dir / "val_predictions.csv").open("w", encoding="utf-8", newline="") as f:
        fieldnames = [
            "file_path", "raw_id", "family_id", "domain", "method", "payload", "n_patches", "y_true",
            "pred_max", "prob_max", "pred_top2", "prob_top2", "pred_norm_lse", "prob_norm_lse",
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

    by_domain_all_poolings = {}
    for pm in POOLING_METHODS:
        yp_pm = best_all_poolings[pm]["y_pred"]
        pr_pm = best_all_poolings[pm]["prob_stego"]
        by_domain_all_poolings[pm] = {}
        for dom in DOMAINS:
            idx = [i for i, r in enumerate(val_recs) if r["domain"] == dom]
            yt_d, yp_d, pr_d = best_y_true[idx], yp_pm[idx], pr_pm[idx]
            _, _, f_m, _ = precision_recall_fscore_support(yt_d, yp_d, average="macro", zero_division=0)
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
        "experiment": f"exp3_v3_{train_pooling}",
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
        "selection_criterion": "0.5 * balanced_accuracy + 0.5 * roc_auc",
        "optimizer": "AdamW",
        "lr": lr,
        "weight_decay": weight_decay,
        "grad_clip_norm": grad_clip_norm,
        "sampler": f"WeightedRandomSampler(bag-level, num_samples={sampler_num_bags})",
        "micro_batch_size_bags": batch_size,
        "gradient_accumulation_steps": gradient_accumulation_steps,
        "effective_batch_size_bags": effective_batch_size,
        "micro_batches_per_epoch": micro_batches_per_epoch,
        "optimizer_updates_per_epoch": updates_per_epoch,
        "max_epochs": max_epochs,
        "total_optimizer_updates": total_optimizer_updates,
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
        "validation_by_domain_all_poolings": by_domain_all_poolings,
        "subset_info": subset_info,
    }
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    prefix = f"[EXP3-v3 {train_pooling}] "
    save_plots(history, best_primary["confusion_matrix"], out_dir, title_prefix=prefix)

    del model, optimizer, scaler, train_loader, val_loader, train_ds, val_ds
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    return metrics
