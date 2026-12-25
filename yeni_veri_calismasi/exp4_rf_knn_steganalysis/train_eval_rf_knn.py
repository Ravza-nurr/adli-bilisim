"""
EXP4 – Random Forest ve KNN Eğitim, Değerlendirme ve Kırılım Modülü (train_eval_rf_knn.py)

Kurallar:
- Yalnızca cached_features/ altındaki doğrulanmış train+val özelliklerini okur; test verisine kesinlikle erişmez.
- İki özellik seti ve üç model yaklaşımı ile 6 deneyi sırayla çalıştırır ve her deneyin çıktısını
  bir sonrakine geçmeden diske (outputs/) kaydeder:
  1) 01_full_rf_balanced
  2) 02_full_knn_natural
  3) 03_full_knn_balanced_paired
  4) 04_ablation_rf_balanced
  5) 05_ablation_knn_natural
  6) 06_ablation_knn_balanced_paired
- StandardScaler yalnızca eğitim verisinden (CV fold'unda kendi eğitim kısmından) öğrenilir.
- StratifiedGroupKFold(n_splits=5, groups=family_id) ile aile sızıntısı engellenir.
- Hiperparametre seçimi ve OOF eşik kalibrasyonu yalnızca train üzerinde yapılır; validation yalnızca
  nihai değerlendirme için kullanılır.
"""

import os
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "4")

import argparse
import json
import time
import warnings
from pathlib import Path
from typing import Dict, List, Tuple

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    precision_recall_fscore_support,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from features_steganalysis import select_feature_matrix
from manifest_utils import EXPECTED_DOMAINS, EXPECTED_METHODS, EXPECTED_PAYLOADS

sklearn.set_config(working_memory=256)

EXP4_DIR = Path(__file__).resolve().parent
DEFAULT_CACHE_DIR = EXP4_DIR / "cached_features"
DEFAULT_OUT_DIR = EXP4_DIR / "outputs"

EXPERIMENT_PLAN = [
    ("01_full_rf_balanced", "full", "rf_balanced"),
    ("02_full_knn_natural", "full", "knn_natural"),
    ("03_full_knn_balanced_paired", "full", "knn_balanced_paired"),
    ("04_ablation_rf_balanced", "ablation_no_cross_channel", "rf_balanced"),
    ("05_ablation_knn_natural", "ablation_no_cross_channel", "knn_natural"),
    ("06_ablation_knn_balanced_paired", "ablation_no_cross_channel", "knn_balanced_paired"),
]


def load_cached_features(cache_dir: Path = DEFAULT_CACHE_DIR) -> Dict:
    cache_dir = Path(cache_dir)
    tr_npz = np.load(cache_dir / "features_train.npz")
    va_npz = np.load(cache_dir / "features_val.npz")
    meta_tr = pd.read_csv(cache_dir / "metadata_train.csv")
    meta_va = pd.read_csv(cache_dir / "metadata_val.csv")
    schema = json.loads((cache_dir / "feature_schema.json").read_text(encoding="utf-8"))

    # Guvenlik ve tutarlilik kontrolleri (test verisine erisim yok)
    assert set(meta_tr["split"].unique()) == {"train"}
    assert set(meta_va["split"].unique()) == {"validation"}
    assert not any(str(p).lower().startswith("test") for p in meta_tr["file_path"])
    assert not any(str(p).lower().startswith("test") for p in meta_va["file_path"])
    assert len(set(meta_tr["raw_id"]) & set(meta_va["raw_id"])) == 0
    assert len(set(meta_tr["family_id"]) & set(meta_va["family_id"])) == 0
    assert np.array_equal(tr_npz["y"], meta_tr["label"].to_numpy(dtype=np.int64))
    assert np.array_equal(va_npz["y"], meta_va["label"].to_numpy(dtype=np.int64))
    assert np.array_equal(tr_npz["raw_id"], meta_tr["raw_id"].to_numpy(dtype=np.int64))
    assert np.array_equal(va_npz["raw_id"], meta_va["raw_id"].to_numpy(dtype=np.int64))

    return {
        "X_train": tr_npz["X"],
        "y_train": tr_npz["y"],
        "knn_balanced_indices": tr_npz["knn_balanced_indices"],
        "X_val": va_npz["X"],
        "y_val": va_npz["y"],
        "meta_train": meta_tr,
        "meta_val": meta_va,
        "schema": schema,
    }


def compute_metrics_at_threshold(y_true: np.ndarray, probs_stego: np.ndarray, threshold: float = 0.5) -> Dict:
    y_pred = (probs_stego >= threshold).astype(np.int64)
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
    return {
        "threshold": float(threshold),
        "accuracy": acc,
        "balanced_accuracy": bacc,
        "roc_auc": roc_auc,
        "macro_precision": float(p_mac),
        "macro_recall": float(r_mac),
        "macro_f1": float(f_mac),
        "raw_precision": float(p_cls[0]),
        "raw_recall": float(r_cls[0]),
        "raw_f1": float(f_cls[0]),
        "stego_precision": float(p_cls[1]),
        "stego_recall": float(r_cls[1]),
        "stego_f1": float(f_cls[1]),
        "raw_support": int(sup_cls[0]),
        "stego_support": int(sup_cls[1]),
        "pred_stego_rate": float(np.mean(y_pred == 1)),
        "confusion_matrix": cm.tolist(),
    }


def find_best_oof_threshold(y_true: np.ndarray, oof_probs: np.ndarray) -> float:
    """
    Yalnızca eğitim setinin out-of-fold (OOF) tahminlerinden Balanced Accuracy'yi
    maksimize eden karar eşiğini seçer (validation'a kesinlikle bakmaz).
    """
    grid = np.linspace(0.05, 0.95, 91)
    best_thr = 0.50
    best_bacc = -1.0
    for thr in grid:
        pred = (oof_probs >= thr).astype(np.int64)
        bacc = float(balanced_accuracy_score(y_true, pred))
        if bacc > best_bacc + 1e-9 or (abs(bacc - best_bacc) <= 1e-9 and abs(thr - 0.5) < abs(best_thr - 0.5)):
            best_bacc = bacc
            best_thr = float(thr)
    return round(best_thr, 4)


def _select_best_by_group_cv(
    estimator_builder,
    param_grid: List[Dict],
    X_tr: np.ndarray,
    y_tr: np.ndarray,
    groups_tr: np.ndarray,
    n_splits: int = 5,
) -> Tuple[Dict, np.ndarray, List[Dict]]:
    cv = StratifiedGroupKFold(n_splits=n_splits)
    folds = list(cv.split(X_tr, y_tr, groups_tr))

    # Foldlarda sinif ve grup sizintisi olmadigini dogrula
    for tr_idx, va_idx in folds:
        assert len(set(groups_tr[tr_idx]) & set(groups_tr[va_idx])) == 0, "CV fold grup sızıntısı!"
        assert len(np.unique(y_tr[tr_idx])) == 2 and len(np.unique(y_tr[va_idx])) == 2

    cv_records = []
    best_score = -1.0
    best_params = None
    best_oof = None

    for ci, params in enumerate(param_grid, start=1):
        oof_probs = np.zeros(len(y_tr), dtype=np.float64)
        t_cand = time.time()
        for tr_idx, va_idx in folds:
            est = estimator_builder(params)
            est.fit(X_tr[tr_idx], y_tr[tr_idx])
            oof_probs[va_idx] = est.predict_proba(X_tr[va_idx])[:, 1]

        oof_roc = float(roc_auc_score(y_true=y_tr, y_score=oof_probs))
        oof_bacc_05 = float(balanced_accuracy_score(y_tr, (oof_probs >= 0.5).astype(np.int64)))
        cv_score = 0.5 * oof_roc + 0.5 * oof_bacc_05
        cand_sec = round(time.time() - t_cand, 2)
        print(
            f"    CV {ci:02d}/{len(param_grid):02d} ({cand_sec:.1f}s) | AUC={oof_roc:.4f} BAcc={oof_bacc_05:.4f} | {params}",
            flush=True,
        )
        cv_records.append({
            "params": params,
            "oof_roc_auc": round(oof_roc, 6),
            "oof_balanced_accuracy_at_0.5": round(oof_bacc_05, 6),
            "cv_selection_score": round(cv_score, 6),
            "cv_seconds": cand_sec,
        })
        if cv_score > best_score:
            best_score = cv_score
            best_params = params
            best_oof = oof_probs

    return best_params, best_oof, cv_records


def compute_subgroup_breakdowns(
    meta_val: pd.DataFrame,
    y_val: np.ndarray,
    probs: np.ndarray,
    threshold: float,
    exp_id: str,
    threshold_tag: str,
    feature_set: str,
    model_tag: str,
) -> List[Dict]:
    rows: List[Dict] = []
    y_pred = (probs >= threshold).astype(np.int64)

    def _add_row(axis: str, subgroup: str, mask: np.ndarray, validity: str):
        idx = np.where(mask)[0]
        yt = y_val[idx]
        yp = y_pred[idx]
        pr = probs[idx]
        has_both = len(np.unique(yt)) == 2
        stego_mask = yt == 1
        raw_mask = yt == 0

        if has_both:
            p_mac, r_mac, f_mac, _ = precision_recall_fscore_support(yt, yp, average="macro", zero_division=0)
            bacc = float(balanced_accuracy_score(yt, yp))
            roc = float(roc_auc_score(yt, pr))
            acc = float(accuracy_score(yt, yp))
        else:
            p_mac, r_mac, f_mac = None, None, None
            bacc, roc = None, None
            acc = None

        rows.append({
            "exp_id": exp_id,
            "feature_set": feature_set,
            "model": model_tag,
            "threshold_tag": threshold_tag,
            "threshold": threshold,
            "axis": axis,
            "subgroup": subgroup,
            "comparison_validity": validity,
            "n_total": int(len(idx)),
            "n_raw": int(raw_mask.sum()),
            "n_stego": int(stego_mask.sum()),
            "accuracy": round(acc, 6) if acc is not None else None,
            "balanced_accuracy": round(bacc, 6) if bacc is not None else None,
            "roc_auc": round(roc, 6) if roc is not None else None,
            "macro_precision": round(float(p_mac), 6) if p_mac is not None else None,
            "macro_recall": round(float(r_mac), 6) if r_mac is not None else None,
            "macro_f1": round(float(f_mac), 6) if f_mac is not None else None,
            "raw_recall": round(float(np.mean(yp[raw_mask] == 0)), 6) if np.any(raw_mask) else None,
            "stego_recall": round(float(np.mean(yp[stego_mask] == 1)), 6) if np.any(stego_mask) else None,
            "pred_stego_rate": round(float(np.mean(yp == 1)), 6),
            "mean_prob_stego_only": round(float(np.mean(pr[stego_mask])), 6) if np.any(stego_mask) else None,
        })

    raw_mask_all = (meta_val["method"] == "RAW").to_numpy()
    _add_row("overall", "ALL", np.ones(len(meta_val), dtype=bool), "valid_natural_1_to_12")

    for dom in EXPECTED_DOMAINS:
        m = (meta_val["domain"] == dom).to_numpy()
        _add_row("domain", dom, m, "valid_domain_matched_1_to_12")

    for mth in EXPECTED_METHODS:
        m_only = (meta_val["method"] == mth).to_numpy()
        _add_row("method_stego_only", mth, m_only, "single_class_stego_only_recall_only")
        _add_row("method_matched_vs_raw", f"RAW_vs_{mth}", raw_mask_all | m_only, "valid_raw_id_matched_1_to_4")

    for pay in EXPECTED_PAYLOADS:
        p_only = (meta_val["payload"] == pay).to_numpy()
        _add_row("payload_stego_only", pay, p_only, "single_class_stego_only_recall_only")
        _add_row("payload_matched_vs_raw", f"RAW_vs_{pay}", raw_mask_all | p_only, "valid_raw_id_matched_1_to_3")

    for mth in EXPECTED_METHODS:
        for pay in EXPECTED_PAYLOADS:
            mp = ((meta_val["method"] == mth) & (meta_val["payload"] == pay)).to_numpy()
            _add_row("method_x_payload_stego_only", f"{mth}__{pay}", mp, "single_class_stego_only_recall_only")
            _add_row(
                "method_x_payload_matched_vs_raw",
                f"RAW_vs_{mth}__{pay}",
                raw_mask_all | mp,
                "valid_raw_id_matched_1_to_1",
            )

    for mth in EXPECTED_METHODS:
        for dom in EXPECTED_DOMAINS:
            dom_raw = raw_mask_all & (meta_val["domain"] == dom).to_numpy()
            md = ((meta_val["method"] == mth) & (meta_val["domain"] == dom)).to_numpy()
            _add_row("method_x_domain_stego_only", f"{mth}__{dom}", md, "single_class_stego_only_recall_only")
            _add_row(
                "method_x_domain_matched_vs_raw",
                f"RAW_vs_{mth}__{dom}",
                dom_raw | md,
                "valid_domain_raw_id_matched_1_to_4",
            )

    return rows


def _save_single_experiment_plots(
    exp_dir: Path,
    exp_id: str,
    y_val: np.ndarray,
    val_probs: np.ndarray,
    m_05: Dict,
    m_oof: Dict,
):
    # ROC egri
    fpr, tpr, _ = roc_curve(y_val, val_probs)
    fig, ax = plt.subplots(figsize=(6.0, 4.8))
    ax.plot(fpr, tpr, linewidth=2.0, label=f"{exp_id} (AUC={m_05['roc_auc']:.4f})")
    ax.plot([0, 1], [0, 1], "k--", alpha=0.5, label="Şans (0.5000)")
    ax.set_xlabel("False Positive Rate (1 - RAW Recall)")
    ax.set_ylabel("True Positive Rate (STEGO Recall)")
    ax.set_title(f"ROC Eğrisi: {exp_id}")
    ax.legend(loc="lower right")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(exp_dir / "roc_curve.png", dpi=150)
    plt.close(fig)

    # Confusion matrix (0.50 ve OOF esigi yan yana)
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.0))
    for ax, title_sub, m in (
        (axes[0], "Eşik = 0.50", m_05),
        (axes[1], f"OOF Kalibreli Eşik = {m['threshold']:.2f}" if (m := m_oof) else "", m_oof),
    ):
        cm = np.array(m["confusion_matrix"])
        ax.imshow(cm, cmap="Blues")
        ax.set_xticks([0, 1], ["RAW", "STEGO"])
        ax.set_yticks([0, 1], ["RAW", "STEGO"])
        ax.set_xlabel("Tahmin")
        ax.set_ylabel("Gerçek")
        ax.set_title(f"{exp_id}\n{title_sub} | BAcc={m['balanced_accuracy']:.3f}")
        for r in range(2):
            for c in range(2):
                ax.text(c, r, str(cm[r, c]), ha="center", va="center", color="black")
    fig.tight_layout()
    fig.savefig(exp_dir / "confusion_matrix.png", dpi=150)
    plt.close(fig)


def _save_combined_comparison_plots(
    out_dir: Path,
    y_val: np.ndarray,
    probs_by_exp: Dict[str, Tuple[np.ndarray, float]],
):
    plots_dir = out_dir / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)

    for subset_name, prefix in (
        ("full", "_full_"),
        ("ablation", "_ablation_"),
        ("all6", ""),
    ):
        fig, ax = plt.subplots(figsize=(7.4, 5.6))
        for eid, (pr, auc_v) in probs_by_exp.items():
            if prefix and prefix not in eid:
                continue
            fpr, tpr, _ = roc_curve(y_val, pr)
            ax.plot(fpr, tpr, linewidth=1.8, label=f"{eid} (AUC={auc_v:.4f})")
        ax.plot([0, 1], [0, 1], "k--", alpha=0.5, label="Şans (0.5000)")
        ax.set_xlabel("False Positive Rate (1 - RAW Recall)")
        ax.set_ylabel("True Positive Rate (STEGO Recall)")
        ax.set_title(f"EXP4 Doğrulama ROC Karşılaştırması ({subset_name})")
        ax.legend(loc="lower right", fontsize=8.5)
        ax.grid(alpha=0.3)
        fig.tight_layout()
        fig.savefig(plots_dir / f"roc_comparison_{subset_name}.png", dpi=150)
        plt.close(fig)


def run_single_experiment(
    exp_id: str,
    feature_set: str,
    model_tag: str,
    data: Dict,
    out_dir: Path,
    seed: int = 42,
    n_jobs: int = 4,
) -> Dict:
    exp_dir = out_dir / exp_id
    exp_dir.mkdir(parents=True, exist_ok=True)

    X_train_all = data["X_train"]
    y_train_all = data["y_train"]
    bal_idx = data["knn_balanced_indices"]
    X_val_all = data["X_val"]
    y_val = data["y_val"]
    meta_tr = data["meta_train"]
    meta_va = data["meta_val"]
    groups_all = meta_tr["family_id"].to_numpy()
    groups_bal = groups_all[bal_idx]

    X_tr_fullset, feat_names = select_feature_matrix(X_train_all, feature_set)
    X_va_fullset, _ = select_feature_matrix(X_val_all, feature_set)

    if model_tag == "rf_balanced":
        cur_X, cur_y, cur_grp = X_tr_fullset, y_train_all, groups_all
        param_grid = [
            {"n_estimators": 300, "max_depth": None, "min_samples_leaf": 1, "max_features": "sqrt", "class_weight": "balanced"},
            {"n_estimators": 300, "max_depth": 20, "min_samples_leaf": 2, "max_features": "sqrt", "class_weight": "balanced"},
            {"n_estimators": 300, "max_depth": None, "min_samples_leaf": 1, "max_features": "sqrt", "class_weight": "balanced_subsample"},
            {"n_estimators": 500, "max_depth": None, "min_samples_leaf": 2, "max_features": 0.3, "class_weight": "balanced"},
        ]

        def builder(p):
            return RandomForestClassifier(random_state=seed, n_jobs=n_jobs, **p)

    elif model_tag == "knn_natural":
        cur_X, cur_y, cur_grp = X_tr_fullset, y_train_all, groups_all
        param_grid = [
            {"n_neighbors": k, "weights": w, "metric": m}
            for k in (3, 5, 7, 11, 15, 21)
            for w in ("distance", "uniform")
            for m in ("euclidean", "manhattan")
        ]

        def builder(p):
            return Pipeline([
                ("scaler", StandardScaler()),
                ("knn", KNeighborsClassifier(n_jobs=n_jobs, **p)),
            ])

    elif model_tag == "knn_balanced_paired":
        cur_X, cur_y, cur_grp = X_tr_fullset[bal_idx], y_train_all[bal_idx], groups_bal
        param_grid = [
            {"n_neighbors": k, "weights": w, "metric": m}
            for k in (3, 5, 7, 11, 15, 21)
            for w in ("distance", "uniform")
            for m in ("euclidean", "manhattan")
        ]

        def builder(p):
            return Pipeline([
                ("scaler", StandardScaler()),
                ("knn", KNeighborsClassifier(n_jobs=n_jobs, **p)),
            ])
    else:
        raise ValueError(f"Bilinmeyen model_tag: {model_tag}")

    print(
        f"\n[{exp_id}] Başlatılıyor: feature_set={feature_set} (D={cur_X.shape[1]}), "
        f"model={model_tag}, train_n={len(cur_y)} (RAW={int((cur_y==0).sum())}, STEGO={int((cur_y==1).sum())}), "
        f"val_n={len(y_val)}",
        flush=True,
    )

    captured_warnings: List[str] = []
    t_total0 = time.time()
    with warnings.catch_warnings(record=True) as wrec, joblib.parallel_backend("threading", n_jobs=n_jobs):
        warnings.simplefilter("always")

        t_cv0 = time.time()
        best_params, oof_probs, cv_hist = _select_best_by_group_cv(
            builder, param_grid, cur_X, cur_y, cur_grp, n_splits=5
        )
        cv_seconds = round(time.time() - t_cv0, 2)
        oof_thr = find_best_oof_threshold(cur_y, oof_probs)

        final_est = builder(best_params)
        t_fit0 = time.time()
        final_est.fit(cur_X, cur_y)
        fit_seconds = round(time.time() - t_fit0, 2)

        t_inf0 = time.time()
        val_probs = final_est.predict_proba(X_va_fullset)[:, 1]
        inf_seconds = round(time.time() - t_inf0, 2)

        if model_tag == "rf_balanced":
            perm = permutation_importance(
                final_est, X_va_fullset, y_val, n_repeats=5, random_state=seed, scoring="roc_auc", n_jobs=n_jobs
            )
            imp_df = pd.DataFrame({
                "feature": feat_names,
                "gini_importance": final_est.feature_importances_,
                "perm_auc_mean": perm.importances_mean,
                "perm_auc_std": perm.importances_std,
            }).sort_values("perm_auc_mean", ascending=False)
            imp_df.to_csv(exp_dir / "rf_feature_importance.csv", index=False)

        for w in wrec:
            captured_warnings.append(f"{w.category.__name__}: {w.message}")

    total_seconds = round(time.time() - t_total0, 2)
    m_05 = compute_metrics_at_threshold(y_val, val_probs, threshold=0.50)
    m_oof = compute_metrics_at_threshold(y_val, val_probs, threshold=oof_thr)

    # Diske aninda kaydet
    joblib.dump(final_est, exp_dir / "model.joblib")

    pred_df = meta_va[["file_path", "raw_id", "family_id", "domain", "method", "payload", "width", "height", "label"]].copy()
    pred_df["prob_stego"] = np.round(val_probs, 6)
    pred_df["pred_thr_0.50"] = (val_probs >= 0.50).astype(np.int64)
    pred_df["pred_thr_oof"] = (val_probs >= oof_thr).astype(np.int64)
    pred_df.to_csv(exp_dir / "val_predictions.csv", index=False)

    bd_rows = compute_subgroup_breakdowns(meta_va, y_val, val_probs, 0.50, exp_id, "thr_0.50", feature_set, model_tag)
    bd_rows.extend(compute_subgroup_breakdowns(meta_va, y_val, val_probs, oof_thr, exp_id, "thr_oof", feature_set, model_tag))
    pd.DataFrame(bd_rows).to_csv(exp_dir / "breakdown.csv", index=False)

    _save_single_experiment_plots(exp_dir, exp_id, y_val, val_probs, m_05, m_oof)

    config_payload = {
        "exp_id": exp_id,
        "feature_set": feature_set,
        "n_features": int(cur_X.shape[1]),
        "model_tag": model_tag,
        "train_samples": int(len(cur_y)),
        "train_raw": int((cur_y == 0).sum()),
        "train_stego": int((cur_y == 1).sum()),
        "val_samples": int(len(y_val)),
        "val_raw": int((y_val == 0).sum()),
        "val_stego": int((y_val == 1).sum()),
        "cv_strategy": "StratifiedGroupKFold(n_splits=5, groups=family_id)",
        "scaler_fit_scope": "train_only_inside_pipeline" if "knn" in model_tag else "none",
        "seed": seed,
        "n_jobs": n_jobs,
        "joblib_backend": "threading",
        "best_params": best_params,
        "oof_calibrated_threshold": oof_thr,
        "test_accessed": False,
    }
    (exp_dir / "config.json").write_text(json.dumps(config_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    metrics_payload = {
        "config": config_payload,
        "timings_seconds": {
            "cv_search": cv_seconds,
            "final_fit": fit_seconds,
            "val_inference": inf_seconds,
            "total": total_seconds,
        },
        "metrics_thr_0.50": m_05,
        "metrics_thr_oof": m_oof,
        "cv_candidates": cv_hist,
        "warnings_count": len(captured_warnings),
        "warnings": captured_warnings[:20],
    }
    (exp_dir / "metrics.json").write_text(json.dumps(metrics_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print(
        f"[{exp_id}] Tamamlandı ({total_seconds:.2f} sn) | ROC-AUC={m_05['roc_auc']:.4f} | "
        f"BAcc(0.5)={m_05['balanced_accuracy']:.4f} (RAW_R={m_05['raw_recall']:.4f}, STEGO_R={m_05['stego_recall']:.4f}) | "
        f"BAcc(OOF@{oof_thr:.2f})={m_oof['balanced_accuracy']:.4f} (RAW_R={m_oof['raw_recall']:.4f}, STEGO_R={m_oof['stego_recall']:.4f}) | "
        f"MacroF1(0.5)={m_05['macro_f1']:.4f}",
        flush=True,
    )

    return {
        "exp_id": exp_id,
        "feature_set": feature_set,
        "model_tag": model_tag,
        "config": config_payload,
        "metrics_payload": metrics_payload,
        "breakdown_rows": bd_rows,
        "val_probs": val_probs,
    }


def _comparison_row(res: Dict, thr_key: str) -> Dict:
    m = res["metrics_payload"][thr_key]
    cfg = res["config"]
    tm = res["metrics_payload"]["timings_seconds"]
    return {
        "exp_id": res["exp_id"],
        "feature_set": res["feature_set"],
        "n_features": cfg["n_features"],
        "model_tag": res["model_tag"],
        "train_samples": cfg["train_samples"],
        "threshold_mode": thr_key,
        "threshold": m["threshold"],
        "accuracy": round(m["accuracy"], 6),
        "balanced_accuracy": round(m["balanced_accuracy"], 6),
        "roc_auc": round(m["roc_auc"], 6),
        "macro_precision": round(m["macro_precision"], 6),
        "macro_recall": round(m["macro_recall"], 6),
        "macro_f1": round(m["macro_f1"], 6),
        "raw_precision": round(m["raw_precision"], 6),
        "raw_recall": round(m["raw_recall"], 6),
        "raw_f1": round(m["raw_f1"], 6),
        "stego_precision": round(m["stego_precision"], 6),
        "stego_recall": round(m["stego_recall"], 6),
        "stego_f1": round(m["stego_f1"], 6),
        "pred_stego_rate": round(m["pred_stego_rate"], 6),
        "tn": m["confusion_matrix"][0][0],
        "fp": m["confusion_matrix"][0][1],
        "fn": m["confusion_matrix"][1][0],
        "tp": m["confusion_matrix"][1][1],
        "best_params": json.dumps(cfg["best_params"], ensure_ascii=False),
        "cv_seconds": tm["cv_search"],
        "fit_seconds": tm["final_fit"],
        "val_inference_seconds": tm["val_inference"],
        "total_seconds": tm["total"],
        "warnings_count": res["metrics_payload"]["warnings_count"],
    }


def run_all_six_sequentially(
    cache_dir: Path = DEFAULT_CACHE_DIR,
    out_dir: Path = DEFAULT_OUT_DIR,
    seed: int = 42,
    n_jobs: int = 4,
) -> Dict:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    data = load_cached_features(cache_dir)
    y_val = data["y_val"]

    comp_rows: List[Dict] = []
    all_bd_rows: List[Dict] = []
    probs_by_exp: Dict[str, Tuple[np.ndarray, float]] = {}
    all_summaries: Dict[str, Dict] = {}
    log_lines: List[str] = []

    for exp_id, fset, mtag in EXPERIMENT_PLAN:
        res = run_single_experiment(
            exp_id=exp_id,
            feature_set=fset,
            model_tag=mtag,
            data=data,
            out_dir=out_dir,
            seed=seed,
            n_jobs=n_jobs,
        )
        comp_rows.append(_comparison_row(res, "metrics_thr_0.50"))
        comp_rows.append(_comparison_row(res, "metrics_thr_oof"))
        all_bd_rows.extend(res["breakdown_rows"])
        probs_by_exp[exp_id] = (res["val_probs"], res["metrics_payload"]["metrics_thr_0.50"]["roc_auc"])
        all_summaries[exp_id] = res["metrics_payload"]

        wlist = res["metrics_payload"]["warnings"]
        log_lines.append(f"[{exp_id}] warnings={len(wlist)}")
        for wl in wlist:
            log_lines.append(f"  - {wl}")

        # Her deney sonrasi birlesik karsilastirma CSV ve JSON guncellenir
        pd.DataFrame(comp_rows).to_csv(out_dir / "experiments_comparison.csv", index=False)
        pd.DataFrame(all_bd_rows).to_csv(out_dir / "all_breakdowns.csv", index=False)
        (out_dir / "metrics_summary.json").write_text(
            json.dumps(
                {
                    "experiment": "exp4_rf_knn_steganalysis",
                    "seed": seed,
                    "n_jobs": n_jobs,
                    "test_accessed": False,
                    "experiments": all_summaries,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        (out_dir / "run_warnings_errors.log").write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    _save_combined_comparison_plots(out_dir, y_val, probs_by_exp)
    print("\n=== Tüm 6 EXP4 deneyi sırayla tamamlandı ve outputs/ altına kaydedildi ===", flush=True)
    return all_summaries


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="EXP4 RF ve KNN Sıralı 6 Deney Koşucusu")
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--n-jobs", type=int, default=4)
    args = parser.parse_args()
    run_all_six_sequentially(
        cache_dir=args.cache_dir,
        out_dir=args.out_dir,
        seed=args.seed,
        n_jobs=args.n_jobs,
    )
