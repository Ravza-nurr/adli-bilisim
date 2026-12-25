"""
EXP4 – Görüntü Düzeyinde Steganaliz Özellik Çıkarıcı (features_steganalysis.py)

Özellikler:
- Yeniden boyutlandırma, kırpma veya enterpolasyon yapmaz; kayıpsız uint8 (H, W, 3) RGB üzerinde çalışır.
- Görüntü boyutunu/çözünürlüğünü doğrudan veya dolaylı olarak özellik olarak eklemez; tüm istatistikler
  piksel/komşuluk sayısına göre normalize edilir.
- Tek bir doğruluk kaynağından (FEATURE_SPECS) türetilen:
  1) Tam Özellik Seti ("full"): kanal-arası özellikler dahil
  2) Ablasyon Özellik Seti ("ablation_no_cross_channel"): kanal-arası özellikler hariç
"""

from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image

CHANNELS = ("R", "G", "B")
SRM_FILTERS = ("h1", "h2", "edge3", "kv5")

FEATURE_VERSION = "exp4_imglevel_v1"
CROSS_CHANNEL_GROUP = "cross_channel"


def _build_feature_specs() -> List[Tuple[str, str]]:
    specs: List[Tuple[str, str]] = []

    # A1. Kanal temel istatistikleri (3 * 5)
    for ch in CHANNELS:
        for stat_name in ("mean", "std", "skew", "kurtosis", "entropy"):
            specs.append((f"ch_{ch}_{stat_name}", "channel_stats"))

    # A2. LSB & BPCS bit-duzlemi ozellikleri (3 * 7)
    for ch in CHANNELS:
        for stat_name in (
            "lsb_ones_ratio",
            "lsb_h_trans",
            "lsb_v_trans",
            "lsb_entropy",
            "bit0_bit1_corr",
            "bpcs_cgc_bit1",
            "bpcs_cgc_bit2",
        ):
            specs.append((f"ch_{ch}_{stat_name}", "lsb_bitplane"))

    # A3. Pairs of Values (PoV) / Chi-square (3 * 2)
    for ch in CHANNELS:
        specs.append((f"ch_{ch}_pov_abs_diff", "pov_chi_square"))
        specs.append((f"ch_{ch}_pov_chi2_norm", "pov_chi_square"))

    # B. Histogram puruzlulugu ve dagilim ozetleri (3 * 4)
    for ch in CHANNELS:
        for stat_name in (
            "hist16_roughness",
            "unique_ratio",
            "hist256_roughness",
            "hist256_max_prob",
        ):
            specs.append((f"ch_{ch}_{stat_name}", "histogram_smoothness"))

    # C. Komsu piksel farklari / PVD & LSB fark araliklari (3 * 12)
    for ch in CHANNELS:
        for stat_name in (
            "diff_abs_mean",
            "diff_std",
            "diff_skew",
            "diff_kurtosis",
            "diff_sign_asym",
            "diff_entropy",
            "diff_bin_0",
            "diff_bin_1",
            "diff_bin_2_3",
            "diff_bin_4_7",
            "diff_bin_8_15",
            "diff_bin_ge16",
        ):
            specs.append((f"ch_{ch}_{stat_name}", "pixel_diff_pvd"))

    # D1. Yuksek geciren SRM-tarzi kalinti istatistikleri (3 * 4 * 3)
    for ch in CHANNELS:
        for flt in SRM_FILTERS:
            specs.append((f"ch_{ch}_srm_{flt}_abs_mean", "srm_residuals"))
            specs.append((f"ch_{ch}_srm_{flt}_tlu3_std", "srm_residuals"))
            specs.append((f"ch_{ch}_srm_{flt}_le1_ratio", "srm_residuals"))

    # D2. Kanal-arasi (cross-channel) ozellikler (ablasyonda cikarilir)
    for name in (
        "xc_corr_rg",
        "xc_corr_rb",
        "xc_corr_gb",
        "xc_kv_corr_rg",
        "xc_kv_corr_rb",
        "xc_kv_corr_gb",
        "xc_eq_rgb_ratio",
        "xc_rg_diff_kv_std",
        "xc_gb_diff_kv_std",
    ):
        specs.append((name, CROSS_CHANNEL_GROUP))

    return specs


FEATURE_SPECS: List[Tuple[str, str]] = _build_feature_specs()
FEATURE_NAMES: List[str] = [name for name, _ in FEATURE_SPECS]
FEATURE_GROUPS: List[str] = [grp for _, grp in FEATURE_SPECS]
ABLATION_INDICES: List[int] = [i for i, (_, grp) in enumerate(FEATURE_SPECS) if grp != CROSS_CHANNEL_GROUP]
CROSS_CHANNEL_INDICES: List[int] = [i for i, (_, grp) in enumerate(FEATURE_SPECS) if grp == CROSS_CHANNEL_GROUP]
ABLATION_FEATURE_NAMES: List[str] = [FEATURE_NAMES[i] for i in ABLATION_INDICES]


def get_feature_schema(extra_meta: Dict = None) -> Dict:
    group_counts: Dict[str, int] = {}
    for _, grp in FEATURE_SPECS:
        group_counts[grp] = group_counts.get(grp, 0) + 1

    schema = {
        "feature_version": FEATURE_VERSION,
        "total_features_full": len(FEATURE_NAMES),
        "total_features_ablation_no_cross_channel": len(ABLATION_FEATURE_NAMES),
        "cross_channel_feature_count": len(CROSS_CHANNEL_INDICES),
        "group_counts": group_counts,
        "full_feature_names": FEATURE_NAMES,
        "full_feature_groups": FEATURE_GROUPS,
        "ablation_no_cross_channel_indices": ABLATION_INDICES,
        "ablation_no_cross_channel_names": ABLATION_FEATURE_NAMES,
        "cross_channel_indices": CROSS_CHANNEL_INDICES,
        "cross_channel_names": [FEATURE_NAMES[i] for i in CROSS_CHANNEL_INDICES],
    }
    assert schema["total_features_full"] == sum(group_counts.values())
    assert (
        schema["total_features_ablation_no_cross_channel"] + schema["cross_channel_feature_count"]
        == schema["total_features_full"]
    )
    if extra_meta:
        schema.update(extra_meta)
    return schema


def select_feature_matrix(X: np.ndarray, feature_set: str = "full") -> Tuple[np.ndarray, List[str]]:
    if feature_set == "full":
        assert X.shape[1] == len(FEATURE_NAMES)
        return X, FEATURE_NAMES
    if feature_set == "ablation_no_cross_channel":
        assert X.shape[1] == len(FEATURE_NAMES)
        return X[:, ABLATION_INDICES], ABLATION_FEATURE_NAMES
    raise ValueError(f"Geçersiz feature_set: {feature_set}. Beklenen: 'full' veya 'ablation_no_cross_channel'.")


def _safe_moments(x: np.ndarray) -> Tuple[float, float, float, float]:
    xf = x.astype(np.float64, copy=False)
    mean = float(xf.mean())
    diff = xf - mean
    var = float(np.mean(diff * diff))
    if var < 1e-18:
        return mean, 0.0, 0.0, 0.0
    std = float(np.sqrt(var))
    z = diff / std
    z2 = z * z
    skew = float(np.mean(z2 * z))
    kurt = float(np.mean(z2 * z2) - 3.0)
    return mean, std, skew, kurt


def _safe_corr(a: np.ndarray, b: np.ndarray) -> float:
    af = a.ravel().astype(np.float64, copy=False)
    bf = b.ravel().astype(np.float64, copy=False)
    da = af - af.mean()
    db = bf - bf.mean()
    denom = float(np.sqrt(np.dot(da, da) * np.dot(db, db)))
    if denom < 1e-12:
        return 0.0
    val = float(np.dot(da, db) / denom)
    return float(np.clip(val, -1.0, 1.0))


def _binary_entropy(p1: float) -> float:
    if p1 <= 0.0 or p1 >= 1.0:
        return 0.0
    p0 = 1.0 - p1
    return float(-(p1 * np.log2(p1) + p0 * np.log2(p0)))


def _bpcs_cgc_complexity(bit_plane: np.ndarray) -> float:
    h, w = bit_plane.shape
    denom = h * (w - 1) + (h - 1) * w
    if denom <= 0:
        return 0.0
    flips_h = int(np.count_nonzero(bit_plane[:, 1:] != bit_plane[:, :-1]))
    flips_v = int(np.count_nonzero(bit_plane[1:, :] != bit_plane[:-1, :]))
    return float((flips_h + flips_v) / denom)


def _kv5_map(ch_f: np.ndarray) -> np.ndarray:
    """5x5 Square/KV yüksek geçiren filtre (bölen = 12, geçerli iç bölge)."""
    center = -12.0 * ch_f[2:-2, 2:-2]
    ring1_orth = 8.0 * (ch_f[1:-3, 2:-2] + ch_f[3:-1, 2:-2] + ch_f[2:-2, 1:-3] + ch_f[2:-2, 3:-1])
    ring1_diag = -6.0 * (ch_f[1:-3, 1:-3] + ch_f[1:-3, 3:-1] + ch_f[3:-1, 1:-3] + ch_f[3:-1, 3:-1])
    ring2_orth = -2.0 * (ch_f[0:-4, 2:-2] + ch_f[4:, 2:-2] + ch_f[2:-2, 0:-4] + ch_f[2:-2, 4:])
    ring2_knight = 2.0 * (
        ch_f[0:-4, 1:-3] + ch_f[0:-4, 3:-1] + ch_f[4:, 1:-3] + ch_f[4:, 3:-1]
        + ch_f[1:-3, 0:-4] + ch_f[3:-1, 0:-4] + ch_f[1:-3, 4:] + ch_f[3:-1, 4:]
    )
    ring2_corner = -1.0 * (ch_f[0:-4, 0:-4] + ch_f[0:-4, 4:] + ch_f[4:, 0:-4] + ch_f[4:, 4:])
    return (center + ring1_orth + ring1_diag + ring2_orth + ring2_knight + ring2_corner) / 12.0


def _srm_maps(ch_f: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    # 1) 1st-order horizontal (K01, bolen=1)
    h1 = ch_f[:, 1:] - ch_f[:, :-1]
    # 2) 2nd-order horizontal (K09, bolen=2)
    h2 = (2.0 * ch_f[:, 1:-1] - ch_f[:, :-2] - ch_f[:, 2:]) / 2.0
    # 3) EDGE 3x3 top (K21, bolen=4)
    edge3 = (
        -ch_f[:-2, :-2] + 2.0 * ch_f[:-2, 1:-1] - ch_f[:-2, 2:]
        + 2.0 * ch_f[1:-1, :-2] - 4.0 * ch_f[1:-1, 1:-1] + 2.0 * ch_f[1:-1, 2:]
    ) / 4.0
    # 4) KV 5x5 (K30, bolen=12)
    kv5 = _kv5_map(ch_f)
    return h1, h2, edge3, kv5


def extract_features_from_rgb_array(arr: np.ndarray) -> np.ndarray:
    """
    (H, W, 3) uint8 RGB dizisinden sabit uzunluklu float32 özellik vektörü üretir.
    """
    assert arr.ndim == 3 and arr.shape[2] == 3 and arr.dtype == np.uint8, (
        f"Beklenen (H, W, 3) uint8 RGB dizi, alınan shape={arr.shape}, dtype={arr.dtype}"
    )

    ch_stats: List[float] = []
    lsb_feats: List[float] = []
    pov_feats: List[float] = []
    hist_feats: List[float] = []
    diff_feats: List[float] = []
    srm_feats: List[float] = []

    kv_maps: List[np.ndarray] = []
    ch_floats: List[np.ndarray] = []

    n_pix = float(arr.shape[0] * arr.shape[1])

    for c_idx in range(3):
        ch_u8 = arr[:, :, c_idx]
        ch_f = ch_u8.astype(np.float32)
        ch_floats.append(ch_f)

        # Histogram (tek geciste bincount)
        hist = np.bincount(ch_u8.ravel(), minlength=256).astype(np.float64)
        prob = hist / n_pix
        nz_prob = prob[prob > 0.0]
        entropy = float(-np.sum(nz_prob * np.log2(nz_prob)))

        # A1. Kanal temel istatistikleri (5)
        mean_c, std_c, skew_c, kurt_c = _safe_moments(ch_f)
        ch_stats.extend([mean_c, std_c, skew_c, kurt_c, entropy])

        # A2. LSB & BPCS bit-duzlemi (7)
        b0 = ch_u8 & 1
        b1 = (ch_u8 >> 1) & 1
        b2 = (ch_u8 >> 2) & 1
        lsb_ones = float(b0.mean())
        lsb_h_trans = float(np.mean(b0[:, 1:] != b0[:, :-1]))
        lsb_v_trans = float(np.mean(b0[1:, :] != b0[:-1, :]))
        lsb_ent = _binary_entropy(lsb_ones)
        b0_b1_corr = _safe_corr(b0, b1)
        cgc_b1 = _bpcs_cgc_complexity(b1)
        cgc_b2 = _bpcs_cgc_complexity(b2)
        lsb_feats.extend([lsb_ones, lsb_h_trans, lsb_v_trans, lsb_ent, b0_b1_corr, cgc_b1, cgc_b2])

        # A3. PoV / normalize chi2 (2)
        even_h = hist[0::2]
        odd_h = hist[1::2]
        pair_sum = even_h + odd_h
        pov_abs_diff = float(np.sum(np.abs(even_h - odd_h)) / n_pix)
        valid_pairs = pair_sum > 0.0
        if np.any(valid_pairs):
            chi2_num = np.sum(((even_h[valid_pairs] - odd_h[valid_pairs]) ** 2) / pair_sum[valid_pairs])
            pov_chi2_norm = float(chi2_num / n_pix)
        else:
            pov_chi2_norm = 0.0
        pov_feats.extend([pov_abs_diff, pov_chi2_norm])

        # B. Histogram puruzlulugu & ozetleri (4)
        prob16 = prob.reshape(16, 16).sum(axis=1)
        hist16_rough = float(np.mean(np.abs(prob16[1:] - prob16[:-1])))
        unique_ratio = float(np.count_nonzero(hist) / 256.0)
        hist256_rough = float(np.mean(np.abs(prob[1:] - prob[:-1])))
        hist256_max = float(np.max(prob))
        hist_feats.extend([hist16_rough, unique_ratio, hist256_rough, hist256_max])

        # C. Piksel farklari / PVD araliklari (12)
        ch_i16 = ch_u8.astype(np.int16)
        dx = (ch_i16[:, 1:] - ch_i16[:, :-1]).ravel()
        dy = (ch_i16[1:, :] - ch_i16[:-1, :]).ravel()
        diffs = np.concatenate((dx, dy))
        abs_d = np.abs(diffs)

        _, d_std, d_skew, d_kurt = _safe_moments(diffs)
        d_abs_mean = float(np.mean(abs_d))
        d_sign_asym = float(np.mean(diffs > 0) - np.mean(diffs < 0))

        d_clip = np.clip(diffs, -16, 16) + 16
        d_hist = np.bincount(d_clip, minlength=33).astype(np.float64)
        d_prob = d_hist / float(diffs.size)
        d_nz = d_prob[d_prob > 0.0]
        d_ent = float(-np.sum(d_nz * np.log2(d_nz)))

        bin_0 = float(np.mean(abs_d == 0))
        bin_1 = float(np.mean(abs_d == 1))
        bin_2_3 = float(np.mean((abs_d >= 2) & (abs_d <= 3)))
        bin_4_7 = float(np.mean((abs_d >= 4) & (abs_d <= 7)))
        bin_8_15 = float(np.mean((abs_d >= 8) & (abs_d <= 15)))
        bin_ge16 = float(np.mean(abs_d >= 16))
        diff_feats.extend([
            d_abs_mean, d_std, d_skew, d_kurt, d_sign_asym, d_ent,
            bin_0, bin_1, bin_2_3, bin_4_7, bin_8_15, bin_ge16,
        ])

        # D1. SRM yuksek geciren kalintilar (4 * 3 = 12)
        h1, h2, edge3, kv5 = _srm_maps(ch_f)
        kv_maps.append(kv5)
        for r_map in (h1, h2, edge3, kv5):
            r_abs = np.abs(r_map)
            r_tlu3 = np.clip(r_map, -3.0, 3.0)
            srm_feats.extend([
                float(np.mean(r_abs)),
                float(np.std(r_tlu3)),
                float(np.mean(r_abs <= 1.0)),
            ])

    # D2. Kanal-arasi (cross-channel) ozellikler (9)
    r_f, g_f, b_f = ch_floats
    r_kv, g_kv, b_kv = kv_maps
    xc_feats = [
        _safe_corr(r_f, g_f),
        _safe_corr(r_f, b_f),
        _safe_corr(g_f, b_f),
        _safe_corr(r_kv, g_kv),
        _safe_corr(r_kv, b_kv),
        _safe_corr(g_kv, b_kv),
        float(np.mean((arr[:, :, 0] == arr[:, :, 1]) & (arr[:, :, 1] == arr[:, :, 2]))),
        float(np.std(_kv5_map(r_f - g_f))),
        float(np.std(_kv5_map(g_f - b_f))),
    ]

    vec = np.array(
        ch_stats + lsb_feats + pov_feats + hist_feats + diff_feats + srm_feats + xc_feats,
        dtype=np.float32,
    )
    assert vec.shape == (len(FEATURE_NAMES),), (
        f"Özellik vektör uzunluğu uyuşmazlığı: {vec.shape} vs beklenen ({len(FEATURE_NAMES)},)"
    )
    assert np.all(np.isfinite(vec)), f"NaN veya Inf özellik değeri tespit edildi: {vec}"
    return vec


def extract_features_from_image_path(image_path: Path) -> np.ndarray:
    with Image.open(image_path) as im:
        if im.mode != "RGB":
            im = im.convert("RGB")
        arr = np.asarray(im, dtype=np.uint8)
    return extract_features_from_rgb_array(arr)
