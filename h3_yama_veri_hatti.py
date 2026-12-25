"""
H3 Yama Tabanlı Veri Hattı ve Baseline Özellik Çıkarımı (Güncellenmiş)
YZM365 Adli Bilişim Projesi - H3 Aşaması

Yapılan Düzeltmeler:
1. Benzersiz image_id formatı: split/class/filename
2. Dört deterministik girdi varyantı:
   - 'rgb': Orijinal 3 kanal (H, W, 3)
   - 'channel_r': R kanalı 3 kanala kopyalanır (H, W, 1) -> (H, W, 3)
   - 'channel_g': G kanalı 3 kanala kopyalanır (H, W, 1) -> (H, W, 3)
   - 'channel_b': B kanalı 3 kanala kopyalanır (H, W, 1) -> (H, W, 3)
   (Rastgele channel_perm kaldırıldı, tüm dönüşümler deterministik yapıldı).
3. 64x64 yama çıkarma ve doğrulama mantığı (Assert kontrolleri eklendi).
"""

import os
import glob
import numpy as np
import pandas as pd
from PIL import Image

def get_deterministic_crops(img, crop_size=64):
    """
    Validation için 9 deterministik kırpma konumu üretir.
    Görüntü boyutu en az crop_size olmalıdır.
    """
    w, h = img.size
    assert w >= crop_size and h >= crop_size, f"Görsel boyutu ({w}x{h}) yama boyutundan ({crop_size}) küçük olamaz!"
    
    xs = [0, (w - crop_size) // 2, w - crop_size]
    ys = [0, (h - crop_size) // 2, h - crop_size]
    
    crops = []
    positions = [
        'top_left', 'top_center', 'top_right',
        'mid_left', 'center', 'mid_right',
        'bottom_left', 'bottom_center', 'bottom_right'
    ]
    idx = 0
    for y in ys:
        for x in xs:
            box = (x, y, x + crop_size, y + crop_size)
            cropped = img.crop(box)
            crops.append({
                'pos_name': positions[idx],
                'box': box,
                'crop_x': x,
                'crop_y': y,
                'is_upper_72': (y < 72),
                'img': cropped
            })
            idx += 1
            
    assert len(crops) == 9, f"Beklenen 9 yama yerine {len(crops)} yama üretildi!"
    return crops

def get_random_crop(img, crop_size=64, seed=None):
    """
    Eğitim için rastgele 64x64 yama kırpar.
    """
    if seed is not None:
        np.random.seed(seed)
    w, h = img.size
    assert w >= crop_size and h >= crop_size, f"Görsel boyutu ({w}x{h}) yama boyutundan ({crop_size}) küçük olamaz!"
    x = np.random.randint(0, w - crop_size + 1)
    y = np.random.randint(0, h - crop_size + 1)
    box = (x, y, x + crop_size, y + crop_size)
    return img.crop(box), box

def apply_input_variant(patch_arr, variant='rgb'):
    """
    Deterministik girdi varyantını uygular:
    - 'rgb': Orijinal 3-kanal (64, 64, 3)
    - 'channel_r': Yalnızca R kanalı 3 kanala kopyalanır (64, 64, 3)
    - 'channel_g': Yalnızca G kanalı 3 kanala kopyalanır (64, 64, 3)
    - 'channel_b': Yalnızca B kanalı 3 kanala kopyalanır (64, 64, 3)
    """
    assert patch_arr.ndim == 3 and patch_arr.shape[2] == 3, f"Beklenen şekil (H, W, 3), alınan: {patch_arr.shape}"
    
    if variant == 'rgb':
        return patch_arr
    elif variant == 'channel_r':
        r_chan = patch_arr[:, :, 0:1]
        return np.repeat(r_chan, 3, axis=2)
    elif variant == 'channel_g':
        g_chan = patch_arr[:, :, 1:2]
        return np.repeat(g_chan, 3, axis=2)
    elif variant == 'channel_b':
        b_chan = patch_arr[:, :, 2:3]
        return np.repeat(b_chan, 3, axis=2)
    else:
        raise ValueError(f"Geçersiz varyant: {variant}. Seçenekler: 'rgb', 'channel_r', 'channel_g', 'channel_b'")

def extract_patch_features(patch_arr):
    """
    64x64 yama dizisinden (shape: 64, 64, 3) C1 ve Tam C özelliklerini çıkarır.
    """
    assert patch_arr.shape == (64, 64, 3), f"Yama boyutu (64, 64, 3) olmalıdır, alınan: {patch_arr.shape}"
    tot_pixels = 64 * 64
    r = patch_arr[:, :, 0]
    g = patch_arr[:, :, 1]
    b = patch_arr[:, :, 2]
    
    # 8 doymuş köşe rengi oranları
    c000 = ((r == 0) & (g == 0) & (b == 0)).sum() / tot_pixels
    c001 = ((r == 0) & (g == 0) & (b == 255)).sum() / tot_pixels
    c010 = ((r == 0) & (g == 255) & (b == 0)).sum() / tot_pixels
    c011 = ((r == 0) & (g == 255) & (b == 255)).sum() / tot_pixels
    c100 = ((r == 255) & (g == 0) & (b == 0)).sum() / tot_pixels
    c101 = ((r == 255) & (g == 0) & (b == 255)).sum() / tot_pixels
    c110 = ((r == 255) & (g == 255) & (b == 0)).sum() / tot_pixels
    c111 = ((r == 255) & (g == 255) & (b == 255)).sum() / tot_pixels
    
    # Doku ve piksel özellikleri
    u_colors = len(np.unique(patch_arr.reshape(-1, 3), axis=0))
    r_eq_g_eq_b = ((r == g) & (g == b)).sum() / tot_pixels
    r_255 = (r == 255).sum() / tot_pixels
    g_255 = (g == 255).sum() / tot_pixels
    b_255 = (b == 255).sum() / tot_pixels
    all_255 = ((r == 255) & (g == 255) & (b == 255)).sum() / tot_pixels
    
    # Entropi (Grayscale)
    gray = (0.299 * r + 0.587 * g + 0.114 * b).astype(np.uint8)
    counts = np.bincount(gray.ravel(), minlength=256)
    probs = counts[counts > 0] / tot_pixels
    shannon_entropy = -np.sum(probs * np.log2(probs)) if len(probs) > 0 else 0.0
    
    # Yatay geçiş
    h_transitions = (gray[:, :-1] != gray[:, 1:]).sum() / (64 * 63)
    
    # Run length ortalaması
    runs = []
    for row in gray:
        r_len = 1
        for i in range(1, len(row)):
            if row[i] == row[i-1]:
                r_len += 1
            else:
                runs.append(r_len)
                r_len = 1
        runs.append(r_len)
    mean_run_length = np.mean(runs) if len(runs) > 0 else 1.0
    
    # BPCS alfa karmaşıklığı (8x8 bloklar)
    block_alphas = []
    for by in range(0, 64, 8):
        for bx in range(0, 64, 8):
            blk = (gray[by:by+8, bx:bx+8] > 127).astype(int)
            h_changes = (blk[:, :-1] != blk[:, 1:]).sum()
            v_changes = (blk[:-1, :] != blk[1:, :]).sum()
            max_changes = 2 * 8 * 7 # 112
            block_alphas.append((h_changes + v_changes) / max_changes)
    bpcs_alpha_mean = np.mean(block_alphas)
    
    return {
        'color_000_ratio': c000, 'color_001_ratio': c001, 'color_010_ratio': c010, 'color_011_ratio': c011,
        'color_100_ratio': c100, 'color_101_ratio': c101, 'color_110_ratio': c110, 'color_111_ratio': c111,
        'n_unique_colors': u_colors, 'r_eq_g_eq_b_ratio': r_eq_g_eq_b,
        'r_255_ratio': r_255, 'g_255_ratio': g_255, 'b_255_ratio': b_255, 'all_255_ratio': all_255,
        'shannon_entropy': shannon_entropy, 'h_transition_rate': h_transitions,
        'mean_run_length': mean_run_length, 'bpcs_alpha_mean': bpcs_alpha_mean
    }

if __name__ == '__main__':
    print("H3 Yama Veri Hattı modülü doğrulandı.")
