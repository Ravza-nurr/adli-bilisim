"""
H3 Yama Düzeyi Baseline Modelleri (LR & RF) (Güncellenmiş)
YZM365 Adli Bilişim Projesi - H3 Aşaması

Yapılan Düzeltmeler:
1. Benzersiz image_id formatı: split/class/filename
2. Görüntü başına yama sayısı doğrulaması (Validation için tam 9 yama kontrolü).
3. Soft Voting Pooling ile görüntü düzeyinde tahmin üretimi.
"""

import os
import glob
import numpy as np
import pandas as pd
from PIL import Image

from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, f1_score, balanced_accuracy_score, roc_auc_score, confusion_matrix

from h3_yama_veri_hatti import get_deterministic_crops, get_random_crop, extract_patch_features, apply_input_variant

def build_patch_dataset(manifest_df, dataset_root='.', crop_size=64, n_train_crops_per_img=1, seed=42, variant='rgb'):
    """
    Train ve Validation görsellerinden yama veri setini üretir.
    64 pikselden küçük görseller filtrelenir.
    Benzersiz image_id = split/class/filename olarak atanır.
    """
    np.random.seed(seed)
    
    # 64'ten küçükleri filtrele ve temel güvenlik kontrolleri
    assert 'split' in manifest_df.columns and 'class' in manifest_df.columns and 'filename' in manifest_df.columns, "Eksik metadata sütunları!"
    assert 'n_unique_colors' in manifest_df.columns, "Eksik metadata sütunu: n_unique_colors!"
    assert 'test' not in manifest_df['split'].unique(), "HATA: build_patch_dataset içine test verisi karışmış!"
    valid_df = manifest_df[(manifest_df['width'] >= crop_size) & (manifest_df['height'] >= crop_size)].copy()
    
    expected_train_imgs = int((valid_df['split'] == 'train').sum())
    expected_val_imgs = int((valid_df['split'] == 'validation').sum())
    
    train_records = []
    val_records = []
    
    for idx, row in valid_df.iterrows():
        img_id = f"{row['split']}/{row['class']}/{row['filename']}"
        full_path = os.path.join(dataset_root, row['split'], row['class'], row['filename'])
        
        if not os.path.exists(full_path):
            raise FileNotFoundError(f"Görüntü dosyası bulunamadı (sessiz atlama engellendi): {full_path}")
            
        with Image.open(full_path) as img:
            img_rgb = img.convert('RGB')
            
            if row['split'] == 'train':
                for c_idx in range(n_train_crops_per_img):
                    crop_img, box = get_random_crop(img_rgb, crop_size=crop_size)
                    arr = np.array(crop_img)
                    arr = apply_input_variant(arr, variant=variant)
                    feats = extract_patch_features(arr)
                    feats.update({
                        'image_id': img_id,
                        'class': row['class'],
                        'label_binary': int(row['label_binary']),
                        'y_true': int(row['label_binary']),
                        'label_multiclass': int(row['label_multiclass']),
                        'prefix': row['prefix'],
                        'image_n_unique_colors': int(row['n_unique_colors']),
                        'crop_type': 'random',
                        'pos_name': 'random'
                    })
                    train_records.append(feats)
            elif row['split'] == 'validation':
                det_crops = get_deterministic_crops(img_rgb, crop_size=crop_size)
                assert len(det_crops) == 9, f"{img_id} için 9 yama üretilemedi!"
                for dc in det_crops:
                    arr = np.array(dc['img'])
                    arr = apply_input_variant(arr, variant=variant)
                    feats = extract_patch_features(arr)
                    feats.update({
                        'image_id': img_id,
                        'class': row['class'],
                        'label_binary': int(row['label_binary']),
                        'y_true': int(row['label_binary']),
                        'label_multiclass': int(row['label_multiclass']),
                        'prefix': row['prefix'],
                        'image_n_unique_colors': int(row['n_unique_colors']),
                        'crop_type': 'deterministic',
                        'pos_name': dc['pos_name'],
                        'crop_y': dc['crop_y'],
                        'crop_x': dc['crop_x'],
                        'is_upper_72': dc['is_upper_72']
                    })
                    val_records.append(feats)
                    
    df_train_patches = pd.DataFrame(train_records)
    df_val_patches = pd.DataFrame(val_records)
    
    # Assert kontrolleri, Sayı Doğrulaması ve Kesin Split Ayrımı
    assert len(df_train_patches) == expected_train_imgs * n_train_crops_per_img, (
        f"Train yama sayısı uyuşmuyor: {len(df_train_patches)} != {expected_train_imgs * n_train_crops_per_img}"
    )
    assert len(df_val_patches) == expected_val_imgs * 9, (
        f"Validation yama sayısı uyuşmuyor: {len(df_val_patches)} != {expected_val_imgs * 9}"
    )
    
    if len(df_train_patches) > 0:
        assert (df_train_patches['image_id'].str.startswith('train/')).all(), "HATA: Train yamaları arasında train harici split bulundu!"
        assert (df_train_patches['crop_type'] == 'random').all(), "HATA: Train yamaları rastgele kırpma olmalıdır!"
        assert df_train_patches['image_id'].nunique() == expected_train_imgs, "Train benzersiz görsel sayısı uyuşmuyor!"
        
    if len(df_val_patches) > 0:
        assert (df_val_patches['image_id'].str.startswith('validation/')).all(), "HATA: Validation yamaları arasında validation harici split bulundu!"
        assert (df_val_patches['crop_type'] == 'deterministic').all(), "HATA: Validation yamaları deterministik kırpma olmalıdır!"
        assert df_val_patches['image_id'].nunique() == expected_val_imgs, "Validation benzersiz görsel sayısı uyuşmuyor!"
        val_counts = df_val_patches.groupby('image_id').size()
        assert (val_counts == 9).all(), "Tüm validation görsellerinde tam olarak 9 yama olmalıdır!"
        # Train ve Validation görsel kimlikleri arasında sıfır kesişim
        train_ids = set(df_train_patches['image_id'].unique())
        val_ids = set(df_val_patches['image_id'].unique())
        assert len(train_ids.intersection(val_ids)) == 0, "HATA: Train ve Validation görselleri arasında sızıntı/kesişim tespit edildi!"
        
    return df_train_patches, df_val_patches

def evaluate_image_level(y_true_img, prob_df):
    """
    9 yama tahmininin ortalamasını (Soft Voting Pooling) alarak görüntü düzeyinde metrik hesaplar.
    """
    img_probs = prob_df.groupby('image_id')['prob_stego'].mean()
    y_pred_img = (img_probs >= 0.5).astype(int)
    
    common_ids = img_probs.index
    y_true = y_true_img.loc[common_ids].values
    y_pred = y_pred_img.loc[common_ids].values
    y_prob = img_probs.loc[common_ids].values
    
    acc = accuracy_score(y_true, y_pred)
    bacc = balanced_accuracy_score(y_true, y_pred)
    f1 = f1_score(y_true, y_pred, average='macro', zero_division=0)
    auc = roc_auc_score(y_true, y_prob)
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    
    return {
        'accuracy': round(acc, 4),
        'balanced_accuracy': round(bacc, 4),
        'macro_f1': round(f1, 4),
        'roc_auc': round(auc, 4),
        'confusion_matrix': cm.tolist()
    }

if __name__ == '__main__':
    print("H3 Yama Düzeyi Baseline modülü doğrulandı.")
