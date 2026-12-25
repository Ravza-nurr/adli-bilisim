"""
make_notebook.py - YZM365 Adli Bilişim Projesi - H3 Aşaması
Güncellenmiş Parametrik Colab Notebook Üretici Betik

Düzeltmeler:
- Merkezi parametreler: META_CSV, LEAK_CSV, OUTPUT_DIR
- USE_COLAB = False varsayılan (Yerel çalıştırılabilir), Colab için yönergeler eklendi
- Çıktılar Colab'da doğrudan Drive altında saklanacak şekilde yapılandırıldı
- Eğitim fonksiyonu sadece eğitimi ve tahmin CSV üretimini yapar
- Raporlama hücresi eğitimden ayrıldı (Tahmin CSV'lerini okuyarak bağımsız çalışır)
- Yama düzeyi Random Forest Baseline hücresi eklendi
- H3'e özel metadata CSV kullanır (Test split satırı içermez)
"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
nb.metadata = {
    'accelerator': 'GPU',
    'colab': {'provenance': []},
    'kernelspec': {'display_name': 'Python 3', 'name': 'python3'},
    'language_info': {'name': 'python'}
}

# Hücre 0: Merkezi Yol Tanımları, Colab Drive Bağlama ve ZIP Çıkarma
c0 = """# 0. Merkezi Parametreler, Google Colab Ortamı ve Drive Bağlama
import os, sys, zipfile, shutil, importlib.util

# =============================================================================
# MERKEZİ ÇALIŞTIRMA MODU VE YOL TANIMLARI
# =============================================================================
# Google Colab ortamında çalışırken USE_COLAB = True yapın!
USE_COLAB = False

if USE_COLAB:
    from google.colab import drive
    drive.mount('/content/drive')
    
    # 1. Drive'daki girdi ZIP dosyasının konumu (İçinde SADECE train, validation, CSV'ler ve H3 .py modülleri olmalı!)
    ZIP_PATH = '/content/drive/MyDrive/AdliB_H3_GUNCEL/H3_Colab_Paketi_YENI.zip'
    
    # 2. Hızlı NVMe yerel disk (görüntüler eğitim sırasında buradan okunur)
    LOCAL_DATA_DIR = '/content/dataset_local'
    
    # 3. Kalıcı Google Drive çıktı dizini (Oturum kapansa bile sonuçlar Drive'da kalır)
    # Eski YZM365_H3_OUTPUT klasörüne kesinlikle yazılmaz; yeni deneyler ayrılmıştır.
    DRIVE_OUTPUT_DIR = '/content/drive/MyDrive/YZM365_H3_CNN_YENI_OUTPUT'
    
    if os.path.exists(ZIP_PATH):
        print(f"ZIP yerel NVMe diske açılıyor: {LOCAL_DATA_DIR} ...")
        os.makedirs(LOCAL_DATA_DIR, exist_ok=True)
        with zipfile.ZipFile(ZIP_PATH, 'r') as zip_ref:
            zip_ref.extractall(LOCAL_DATA_DIR)
        print("Açma tamamlandı. Klasör içeriği:")
        print(os.listdir(LOCAL_DATA_DIR))
        DATASET_SPLIT_PATH = os.path.join(LOCAL_DATA_DIR, 'DATASET_SPLIT') if os.path.exists(os.path.join(LOCAL_DATA_DIR, 'DATASET_SPLIT')) else LOCAL_DATA_DIR
    else:
        print(f"UYARI: {ZIP_PATH} bulunamadı! Lütfen yolu kontrol edin.")
        DATASET_SPLIT_PATH = '/content/drive/MyDrive/DATASET_SPLIT'
        
    OUTPUT_DIR = DRIVE_OUTPUT_DIR
else:
    # Yerel ortam varsayılanı
    DATASET_SPLIT_PATH = '.'
    OUTPUT_DIR = os.path.join(DATASET_SPLIT_PATH, 'cikti_klasoru', 'h3')

# Colab ve yerelde yerel .py modüllerinin (h3_yama_baseline, h3_yama_veri_hatti) sorunsuz import edilmesi için sys.path ayarı
ABS_DATASET_PATH = os.path.abspath(DATASET_SPLIT_PATH)
if ABS_DATASET_PATH not in sys.path:
    sys.path.insert(0, ABS_DATASET_PATH)

assert importlib.util.find_spec('h3_yama_baseline') is not None, (
    f"KRİTİK HATA: h3_yama_baseline.py bulunamadı! Lütfen dosyanın {ABS_DATASET_PATH} veya çalışma dizininde olduğunu doğrulayın."
)
assert importlib.util.find_spec('h3_yama_veri_hatti') is not None, (
    f"KRİTİK HATA: h3_yama_veri_hatti.py bulunamadı! Lütfen dosyanın {ABS_DATASET_PATH} veya çalışma dizininde olduğunu doğrulayın."
)

# Merkezi Dosya Yolları (Parametrik)
# Not: H3 için test satırları içermeyen özel filtrelenmiş CSV kullanılır!
META_CSV = os.path.join(DATASET_SPLIT_PATH, 'çıktı_klasörü', 'h3', 'h3_metadata_train_val.csv')
if not os.path.exists(META_CSV):
    META_CSV = os.path.join(DATASET_SPLIT_PATH, 'cikti_klasoru', 'h3', 'h3_metadata_train_val.csv')
if not os.path.exists(META_CSV):
    META_CSV = os.path.join(DATASET_SPLIT_PATH, 'h3_metadata_train_val.csv')

LEAK_CSV = os.path.join(DATASET_SPLIT_PATH, 'çıktı_klasörü', 'h2', 'train_val_ssim_ve_md5_ayrintili_analiz.csv')
if not os.path.exists(LEAK_CSV):
    LEAK_CSV = os.path.join(DATASET_SPLIT_PATH, 'cikti_klasoru', 'h2', 'train_val_ssim_ve_md5_ayrintili_analiz.csv')
if not os.path.exists(LEAK_CSV):
    LEAK_CSV = os.path.join(DATASET_SPLIT_PATH, 'train_val_ssim_ve_md5_ayrintili_analiz.csv')

# Dosya Varlık Doğrulaması (Assert)
assert os.path.exists(META_CSV), f"KRİTİK HATA: META_CSV bulunamadı: {META_CSV}. Lütfen ZIP içeriğini veya dosya yolunu kontrol edin!"
assert os.path.exists(LEAK_CSV), f"KRİTİK HATA: LEAK_CSV bulunamadı: {LEAK_CSV}. Lütfen ZIP içeriğini veya dosya yolunu kontrol edin!"

assert os.path.basename(os.path.normpath(OUTPUT_DIR)) != 'YZM365_H3_OUTPUT', (
    "KRİTİK HATA: Eski YZM365_H3_OUTPUT çıktı klasörü korunmalıdır, üzerine yazılamaz!"
)
if USE_COLAB:
    assert os.path.normpath(OUTPUT_DIR) == os.path.normpath('/content/drive/MyDrive/YZM365_H3_CNN_YENI_OUTPUT'), (
        f"Beklenen Drive çıktı yolu uyuşmuyor: {OUTPUT_DIR}"
    )

CHECKPOINT_DIR = os.path.join(OUTPUT_DIR, 'checkpoints')
LOG_DIR = os.path.join(OUTPUT_DIR, 'logs')
PRED_DIR = os.path.join(OUTPUT_DIR, 'predictions')

os.makedirs(CHECKPOINT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(PRED_DIR, exist_ok=True)

print(f"Aktif Veri Yolu: {ABS_DATASET_PATH}")
print(f"Yerel Modül Yolları Doğrulandı: h3_yama_baseline & h3_yama_veri_hatti")
print(f"Aktif Metadata CSV: {os.path.abspath(META_CSV)} (Doğrulandı)")
print(f"Aktif Sızıntı Analiz CSV: {os.path.abspath(LEAK_CSV)} (Doğrulandı)")
print(f"Kalıcı Çıktı Dizini: {os.path.abspath(OUTPUT_DIR)}")
"""

# Hücre 1: Başlık, Araştırmacı Bilgisi ve Kısıtlar
c1 = """# YZM365 Adli Bilişim Projesi - H3 CNN Steganaliz ve Yama Tabanlı Baseline
**Araştırmacı:** Ravza (Samsun Üniversitesi, Yazılım Mühendisliği)  
**Tarih:** 2026  
**Amaç:** Piksel tensörlerini doğrudan girdi alan hafif bir CNN modelinin (MiniStegNet), H2 aşamasında tespit edilen renk ve kaynak kestirmelerini mi yoksa gerçek steganografik manipülasyonları mı öğrendiğini sınamak.

### Kesin Metodolojik Kısıtlar:
1. **TEST SETİ BU NOTEBOOK İÇERİSİNDE ASLA YÜKLENMEZ, OKUNMAZ VEYA DEĞERLENDİRİLMEZ.**
2. Kullanılan `h3_metadata_train_val.csv` dosyası test satırlarından tamamen arındırılmıştır (Test satırları fiziksel olarak CSV'de yoktur).
3. 64 pikselden küçük 24 görsel ana akıştan filtrelenmiştir (zero-padding ile boyut kestirmesi oluşturulmaz).
4. Resize, interpolasyon ve veri artırma (flip, rotate, noise) KESİNLİKLE YOKTUR.
5. Değerlendirme 9 deterministik doğrulama yamasının görüntü düzeyinde ortalama olasılığı (Soft Voting Pooling) ile yapılır.
"""

# Hücre 2: Kütüphaneler ve Donanım Bilgisi
c2 = """# 1. Ortam ve Donanım Bilgisi
import os, sys, time, glob, random
import numpy as np
import pandas as pd
from PIL import Image

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, balanced_accuracy_score, roc_auc_score, confusion_matrix, recall_score

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"Kullanılan Cihaz: {device}")
gpu_info = "CPU"
if torch.cuda.is_available():
    gpu_info = torch.cuda.get_device_name(0)
    print(f"GPU: {gpu_info}")
"""

# Hücre 3: Dataset Sınıfları
c3 = """# 2. Yama Tabanlı PyTorch Veri Kümesi Sınıfları (Deterministik 4 Varyant)
class StegoPatchTrainDataset(Dataset):
    def __init__(self, meta_df, dataset_root, crop_size=64, variant='rgb'):
        self.meta_df = meta_df.reset_index(drop=True)
        self.dataset_root = dataset_root
        self.crop_size = crop_size
        self.variant = variant
        assert variant in ['rgb', 'channel_r', 'channel_g', 'channel_b'], f"Geçersiz varyant: {variant}"

    def __len__(self):
        return len(self.meta_df)

    def __getitem__(self, idx):
        row = self.meta_df.iloc[idx]
        full_path = os.path.join(self.dataset_root, row['split'], row['class'], row['filename'])
        label = int(row['label_binary'])
        
        with Image.open(full_path) as img:
            img = img.convert('RGB')
            w, h = img.size
            assert w >= self.crop_size and h >= self.crop_size, f"Görsel {w}x{h} yama boyutundan küçük!"
            # Rastgele 64x64 kırpma
            x = np.random.randint(0, w - self.crop_size + 1)
            y = np.random.randint(0, h - self.crop_size + 1)
            patch = img.crop((x, y, x + self.crop_size, y + self.crop_size))
            arr = np.array(patch, dtype=np.float32) / 255.0

        # Deterministik Kanal Dönüşümü
        if self.variant == 'rgb':
            pass
        elif self.variant == 'channel_r':
            arr = np.repeat(arr[:, :, 0:1], 3, axis=2)
        elif self.variant == 'channel_g':
            arr = np.repeat(arr[:, :, 1:2], 3, axis=2)
        elif self.variant == 'channel_b':
            arr = np.repeat(arr[:, :, 2:3], 3, axis=2)

        # HWC -> CHW (3 x 64 x 64)
        tensor = torch.tensor(arr, dtype=torch.float32).permute(2, 0, 1)
        return tensor, torch.tensor(label, dtype=torch.long)

class StegoPatchValDataset(Dataset):
    def __init__(self, val_meta_df, dataset_root, crop_size=64, variant='rgb'):
        self.samples = []
        self.crop_size = crop_size
        self.variant = variant
        assert variant in ['rgb', 'channel_r', 'channel_g', 'channel_b'], f"Geçersiz varyant: {variant}"
        
        positions = [
            'top_left', 'top_center', 'top_right',
            'mid_left', 'center', 'mid_right',
            'bottom_left', 'bottom_center', 'bottom_right'
        ]
        
        for _, row in val_meta_df.iterrows():
            full_path = os.path.join(dataset_root, row['split'], row['class'], row['filename'])
            lbl = int(row['label_binary'])
            # BENZERSİZ IMAGE_ID: split/class/filename
            img_id = f"{row['split']}/{row['class']}/{row['filename']}"
            
            with Image.open(full_path) as img:
                img = img.convert('RGB')
                w, h = img.size
                assert w >= crop_size and h >= crop_size, f"Görsel {w}x{h} yama boyutundan küçük!"
                xs = [0, (w - crop_size) // 2, w - crop_size]
                ys = [0, (h - crop_size) // 2, h - crop_size]
                pos_idx = 0
                for y in ys:
                    for x in xs:
                        patch = img.crop((x, y, x + crop_size, y + crop_size))
                        self.samples.append({
                            'image_id': img_id,
                            'path': full_path,
                            'label': lbl,
                            'class_name': row['class'],
                            'pos_name': positions[pos_idx],
                            'crop_y': y,
                            'crop_x': x,
                            'is_upper_72': (y < 72),
                            'patch': patch,
                            'prefix': row['prefix'],
                            'n_colors': int(row['n_unique_colors'])
                        })
                        pos_idx += 1

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        item = self.samples[idx]
        arr = np.array(item['patch'], dtype=np.float32) / 255.0
        
        if self.variant == 'rgb':
            pass
        elif self.variant == 'channel_r':
            arr = np.repeat(arr[:, :, 0:1], 3, axis=2)
        elif self.variant == 'channel_g':
            arr = np.repeat(arr[:, :, 1:2], 3, axis=2)
        elif self.variant == 'channel_b':
            arr = np.repeat(arr[:, :, 2:3], 3, axis=2)
            
        tensor = torch.tensor(arr, dtype=torch.float32).permute(2, 0, 1)
        return (tensor, 
                torch.tensor(item['label'], dtype=torch.long), 
                item['image_id'], 
                item['pos_name'], 
                item['prefix'], 
                int(item['is_upper_72']), 
                item['n_colors'],
                item['class_name'])
"""

# Hücre 4: MiniStegNet Mimarisi
c4 = """# 3. MiniStegNet Mimarisi (102.082 Parametre)
class MiniStegNet(nn.Module):
    def __init__(self, in_channels=3, num_classes=2):
        super().__init__()
        self.features = nn.Sequential(
            # Blok 1: 3 -> 32, 64x64 -> 32x32
            nn.Conv2d(in_channels, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            
            # Blok 2: 32 -> 64, 32x32 -> 16x16
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            
            # Blok 3: 64 -> 128, 16x16 -> 8x8
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            
            # Global Average Pooling: 128 x 1 x 1
            nn.AdaptiveAvgPool2d((1, 1))
        )
        self.classifier = nn.Sequential(
            nn.Linear(128, 64),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(64, num_classes)
        )
        
    def forward(self, x):
        feat = self.features(x)
        feat = feat.view(feat.size(0), -1)
        return self.classifier(feat)

model_test = MiniStegNet()
n_params = sum(p.numel() for p in model_test.parameters() if p.requires_grad)
print(f"MiniStegNet Eğitilebilir Parametre Sayısı: {n_params} (Hedef: 102.082)")
assert n_params == 102082, f"Beklenmeyen parametre sayısı: {n_params}"
"""

# Hücre 5: Eğitim Fonksiyonu (Yalnızca Model Eğitir ve Tahmin CSV'lerini Yazar)
c5 = """# 4. Model Eğitimi ve Tahmin Üretimi (Raporlamadan Tamamen İzole)
def train_and_eval_cnn(train_meta, val_meta, dataset_root, variant='rgb', seed=42, epochs=30, batch_size=64):
    \"\"\"
    Yalnızca modeli eğitir, en iyi checkpoint'i validation loss ile seçer,
    en iyi ağırlıkları yükler ve tahmin CSV'lerini kaydeder.
    Raporlama bu fonksiyondan tamamen ayrılmıştır!
    \"\"\"
    torch.manual_seed(seed)
    np.random.seed(seed)
    random.seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False

    def seed_worker(worker_id):
        worker_seed = (torch.initial_seed() + worker_id) % 2**32
        np.random.seed(worker_seed)
        random.seed(worker_seed)

    g = torch.Generator()
    g.manual_seed(seed)
    
    train_ds = StegoPatchTrainDataset(train_meta, dataset_root, variant=variant)
    val_ds = StegoPatchValDataset(val_meta, dataset_root, variant=variant)
    
    expected_val_patches = len(val_meta) * 9
    assert len(val_ds) == expected_val_patches, f"Beklenen {expected_val_patches} yama yerine {len(val_ds)}!"
    
    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, num_workers=2, worker_init_fn=seed_worker, generator=g)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, num_workers=2, worker_init_fn=seed_worker)
    
    model = MiniStegNet(in_channels=3, num_classes=2).to(device)
    
    n_clean = (train_meta['label_binary'] == 0).sum()
    n_stego = (train_meta['label_binary'] == 1).sum()
    weights = torch.tensor([n_stego / (n_clean + n_stego), n_clean / (n_clean + n_stego)], dtype=torch.float32).to(device)
    criterion = nn.CrossEntropyLoss(weight=weights)
    optimizer = optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    
    best_val_loss = float('inf')
    best_epoch = -1
    best_checkpoint_path = os.path.join(CHECKPOINT_DIR, f'best_model_{variant}_seed_{seed}.pt')
    patience = 7
    patience_cnt = 0
    history = []
    
    start_time = time.time()
    for ep in range(epochs):
        model.train()
        train_loss = 0.0
        for x_b, y_b in train_loader:
            x_b, y_b = x_b.to(device), y_b.to(device)
            optimizer.zero_grad()
            out = model(x_b)
            loss = criterion(out, y_b)
            loss.backward()
            optimizer.step()
            train_loss += loss.item() * len(y_b)
        train_loss /= len(train_ds)
        
        # Validation Değerlendirmesi
        model.eval()
        val_loss = 0.0
        with torch.no_grad():
            for x_b, y_b, _, _, _, _, _, _ in val_loader:
                x_b, y_b = x_b.to(device), y_b.to(device)
                out = model(x_b)
                loss = criterion(out, y_b)
                val_loss += loss.item() * len(y_b)
        val_loss /= len(val_ds)
        
        history.append({
            'epoch': ep+1, 
            'train_loss': train_loss, 
            'val_loss': val_loss,
            'is_best': (val_loss < best_val_loss)
        })
        
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_epoch = ep + 1
            torch.save(model.state_dict(), best_checkpoint_path)
            patience_cnt = 0
        else:
            patience_cnt += 1
            if patience_cnt >= patience:
                print(f"[{variant.upper()} - Seed {seed}] Erken Durdurma Tetiklendi (Epoch {ep+1}, En İyi Epoch: {best_epoch})")
                break
                
    total_time = time.time() - start_time
    
    # EN İYİ CHECKPOINT YÜKLENİR VE TAHMİNLER ÜRETİLİR
    print(f"En iyi ağırlıklar yükleniyor: {best_checkpoint_path} (En İyi Epoch: {best_epoch}) ...")
    model.load_state_dict(torch.load(best_checkpoint_path, weights_only=True))
    model.eval()
    
    final_val_preds = []
    with torch.no_grad():
        for x_b, y_b, img_ids, pos_names, prfs, is_u72, n_cols, cls_names in val_loader:
            x_b, y_b = x_b.to(device), y_b.to(device)
            out = model(x_b)
            probs = torch.softmax(out, dim=1)[:, 1].cpu().numpy()
            for i in range(len(y_b)):
                final_val_preds.append({
                    'seed': seed,
                    'variant': variant,
                    'image_id': img_ids[i],
                    'class': cls_names[i],
                    'y_true': int(y_b[i].item()),
                    'prob_stego': float(probs[i]),
                    'y_pred_patch': int(probs[i] >= 0.5),
                    'pos_name': pos_names[i],
                    'prefix': prfs[i],
                    'is_upper_72': bool(is_u72[i].item()),
                    'n_unique_colors': int(n_cols[i].item())
                })
                
    # 1. Yama Düzeyi Tahmin CSV
    patch_csv = os.path.join(PRED_DIR, f'patch_predictions_{variant}_seed_{seed}.csv')
    df_patch_preds = pd.DataFrame(final_val_preds)
    assert len(df_patch_preds) == expected_val_patches, "Yama tahmin sayısı uyuşmuyor!"
    df_patch_preds.to_csv(patch_csv, index=False)
    
    # 2. Görüntü Düzeyinde Havuzlama (Soft Voting Pooling) CSV
    img_csv = os.path.join(PRED_DIR, f'image_predictions_{variant}_seed_{seed}.csv')
    df_img_eval = df_patch_preds.groupby('image_id').agg({
        'class': 'first',
        'y_true': 'first',
        'prob_stego': 'mean',
        'prefix': 'first',
        'n_unique_colors': 'first'
    }).reset_index()
    assert len(df_img_eval) == len(val_meta), "Görüntü tahmin sayısı uyuşmuyor!"
    df_img_eval['y_pred'] = (df_img_eval['prob_stego'] >= 0.5).astype(int)
    df_img_eval['seed'] = seed
    df_img_eval['variant'] = variant
    df_img_eval.to_csv(img_csv, index=False)
    
    # 3. Eğitim Geçmişi CSV
    hist_csv = os.path.join(LOG_DIR, f'history_{variant}_seed_{seed}.csv')
    df_hist = pd.DataFrame(history)
    df_hist['best_epoch'] = best_epoch
    df_hist['best_val_loss'] = best_val_loss
    df_hist['train_time_sec'] = total_time
    df_hist['gpu_info'] = gpu_info
    df_hist.to_csv(hist_csv, index=False)
    
    print(f"Eğitim tamamlandı. Çıktılar kaydedildi:")
    print(f" - Yama CSV: {patch_csv}")
    print(f" - Görüntü CSV: {img_csv}")
    print(f" - Geçmiş CSV: {hist_csv}")
    
    return {
        'seed': seed,
        'variant': variant,
        'best_epoch': best_epoch,
        'best_val_loss': best_val_loss,
        'train_time_sec': total_time,
        'patch_csv': patch_csv,
        'img_csv': img_csv
    }
"""

# Hücre 6: Ayrı Raporlama Fonksiyonu (Yalnızca CSV'leri Okuyarak Çalışır)
c6 = """# 5. Bağımsız Değerlendirme ve Raporlama Modülü
def compute_validation_report(img_csv, patch_csv, leak_csv=LEAK_CSV):
    \"\"\"
    Eğitimden bağımsız çalışır. Tahmin CSV'lerini okuyarak:
    - Tüm validation (N=566)
    - Birebir MD5 kopyalarından arındırılmış validation (md5_clean, N=559)
    - MD5 + yüksek SSIM (>=0.90) sızıntı görsellerinden arındırılmış validation (clean20, N=546)
    - 8 renkli alt küme
    - Sınıf bazlı Precision ve Recall
    - 9 deterministik yama konumu ve full-color y < 72 analizlerini hesaplar.
    \"\"\"
    df_img = pd.read_csv(img_csv)
    df_patch = pd.read_csv(patch_csv)
    
    def calc_metrics(sub_df):
        if len(sub_df) == 0:
            return {'n_images': 0, 'accuracy': np.nan, 'balanced_accuracy': np.nan, 'macro_f1': np.nan, 'roc_auc': np.nan, 'cm': [], 'clean_recall': np.nan, 'stego_recall': np.nan}
        yt = sub_df['y_true'].values
        yp = sub_df['y_pred'].values
        ypr = sub_df['prob_stego'].values
        
        has_two_classes = (len(np.unique(yt)) >= 2)
        rec_clean = recall_score(yt, yp, pos_label=0, zero_division=0)
        rec_stego = recall_score(yt, yp, pos_label=1, zero_division=0)
        
        return {
            'n_images': int(len(sub_df)),
            'accuracy': round(accuracy_score(yt, yp), 4),
            'balanced_accuracy': round(balanced_accuracy_score(yt, yp), 4) if has_two_classes else np.nan,
            'macro_f1': round(f1_score(yt, yp, average='macro', zero_division=0), 4),
            'roc_auc': round(roc_auc_score(yt, ypr), 4) if has_two_classes else np.nan,
            'clean_recall': round(rec_clean, 4),
            'stego_recall': round(rec_stego, 4),
            'cm': confusion_matrix(yt, yp, labels=[0, 1]).tolist()
        }
        
    # A. Tüm Validation (Normal)
    m_all = calc_metrics(df_img)
    
    # B. Birebir MD5 Kopyalarından Arındırılmış (md5_clean) ve MD5 + SSIM (>=0.90) (clean20)
    m_md5_clean = m_all
    m_clean20 = m_all
    if os.path.exists(leak_csv):
        df_leak = pd.read_csv(leak_csv)
        if {'is_exact_md5', 'ssim_256', 'val_class', 'val_filename'}.issubset(df_leak.columns):
            is_md5 = df_leak['is_exact_md5'].astype(str).str.lower() == 'true'
            md5_sub = df_leak[is_md5]
            md5_ids = set('validation/' + md5_sub['val_class'] + '/' + md5_sub['val_filename'])
            assert len(md5_ids) == 7, f"Beklenen 7 benzersiz MD5 kopya görseli yerine {len(md5_ids)} bulundu!"
            df_img_md5_clean = df_img[~df_img['image_id'].isin(md5_ids)]
            m_md5_clean = calc_metrics(df_img_md5_clean)

            # Set birleşimi sayesinde MD5 + SSIM eşleşmelerinde aynı görsel iki kez çıkarılmaz
            leak_sub = df_leak[is_md5 | (df_leak['ssim_256'] >= 0.90)]
            leak_ids = set('validation/' + leak_sub['val_class'] + '/' + leak_sub['val_filename'])
            assert len(leak_ids) == 20, f"Beklenen 20 benzersiz sızıntı görseli yerine {len(leak_ids)} bulundu!"
            df_img_clean20 = df_img[~df_img['image_id'].isin(leak_ids)]
            m_clean20 = calc_metrics(df_img_clean20)
    
    # C. 8 Renkli Alt Küme (Daima görüntü düzeyindeki renk sayısı kullanılır)
    color_col = 'image_n_unique_colors' if 'image_n_unique_colors' in df_img.columns else 'n_unique_colors'
    df_8c = df_img[df_img[color_col] == 8]
    m_8c = calc_metrics(df_8c)
    
    # D. 9 Yama Konumu Doğrulukları
    pos_accs = {
        pos: round(accuracy_score(g['y_true'], g['y_pred_patch']), 4)
        for pos, g in df_patch.groupby('pos_name')
    }
    
    # E. full-color_ y < 72 Başlangıç Koordinatı Analizi
    fc_patches = df_patch[df_patch['prefix'] == 'full-color_']
    fc_u72 = fc_patches[fc_patches['is_upper_72']]
    fc_oth = fc_patches[~fc_patches['is_upper_72']]
    u72_acc = round(accuracy_score(fc_u72['y_true'], fc_u72['y_pred_patch']), 4) if len(fc_u72) > 0 else np.nan
    oth_acc = round(accuracy_score(fc_oth['y_true'], fc_oth['y_pred_patch']), 4) if len(fc_oth) > 0 else np.nan
    
    return {
        'all': m_all,
        'md5_clean': m_md5_clean,
        'clean20': m_clean20,
        '8color': m_8c,
        'pos_accs': pos_accs,
        'fc_u72_acc': u72_acc,
        'fc_oth_acc': oth_acc
    }

print("Bağımsız raporlama modülü hazırlandı.")
"""

# Hücre 7: H3 Yama Düzeyi Random Forest Baseline Hücresi
c7 = """# 6. H3 Yama Düzeyi Random Forest Baseline Modeli
# CNN ile birebir aynı 64x64 yamalar üzerinde 18 piksel istatistiğiyle
# eğitilir ve 9 yama olasılık ortalamasıyla (Soft Voting Pooling) değerlendirilir.

def run_patch_rf_baseline(train_meta, val_meta, dataset_root, seed=42, strict_full_counts=True):
    print("\\n=== YAMA DÜZEYİ RANDOM FOREST BASELINE BAŞLATILIYOR ===")
    abs_root = os.path.abspath(dataset_root)
    if abs_root not in sys.path:
        sys.path.insert(0, abs_root)
    from h3_yama_baseline import build_patch_dataset
    
    if strict_full_counts:
        assert len(train_meta) == 2640, f"RF için beklenen 2640 train görüntüsü yerine {len(train_meta)}!"
        assert len(val_meta) == 566, f"RF için beklenen 566 validation görüntüsü yerine {len(val_meta)}!"
    
    df_train_p, df_val_p = build_patch_dataset(
        pd.concat([train_meta, val_meta], ignore_index=True),
        dataset_root=dataset_root,
        crop_size=64,
        seed=seed
    )
    
    if strict_full_counts:
        assert df_train_p['image_id'].nunique() == 2640, f"RF Train görsel sayısı 2640 değil: {df_train_p['image_id'].nunique()}"
        assert len(df_train_p) == 2640, f"RF Train yama sayısı 2640 değil: {len(df_train_p)}"
        assert df_val_p['image_id'].nunique() == 566, f"RF Validation görsel sayısı 566 değil: {df_val_p['image_id'].nunique()}"
        assert len(df_val_p) == 5094, f"RF Validation yama sayısı 5094 (566x9) değil: {len(df_val_p)}"
        
    # CNN ile birebir aynı validation görüntüleri ve 9 deterministik yama konumu kontrolü
    expected_val_ids = set('validation/' + val_meta['class'] + '/' + val_meta['filename'])
    assert set(df_val_p['image_id'].unique()) == expected_val_ids, "RF ve CNN validation görüntü kümesi uyuşmuyor!"
    expected_positions = {
        'top_left', 'top_center', 'top_right',
        'mid_left', 'center', 'mid_right',
        'bottom_left', 'bottom_center', 'bottom_right'
    }
    assert set(df_val_p['pos_name'].unique()) == expected_positions, "RF validation yama konumları CNN ile uyuşmuyor!"
    
    # 18 özellik listesi (yama düzeyindeki n_unique_colors değiştirilmez)
    feat_cols = [
        'color_000_ratio', 'color_001_ratio', 'color_010_ratio', 'color_011_ratio',
        'color_100_ratio', 'color_101_ratio', 'color_110_ratio', 'color_111_ratio',
        'n_unique_colors', 'r_eq_g_eq_b_ratio', 'r_255_ratio', 'g_255_ratio',
        'b_255_ratio', 'all_255_ratio', 'shannon_entropy', 'h_transition_rate',
        'mean_run_length', 'bpcs_alpha_mean'
    ]
    assert len(feat_cols) == 18, "Özellik sayısı 18 olmalıdır!"
    
    X_train = df_train_p[feat_cols].values
    y_train = df_train_p['label_binary'].values
    X_val = df_val_p[feat_cols].values
    
    rf = RandomForestClassifier(n_estimators=100, class_weight='balanced', random_state=seed, n_jobs=-1)
    rf.fit(X_train, y_train)
    
    val_probs = rf.predict_proba(X_val)[:, 1]
    df_val_p['y_true'] = df_val_p['label_binary'].astype(int)
    df_val_p['prob_stego'] = val_probs
    df_val_p['y_pred_patch'] = (val_probs >= 0.5).astype(int)
    
    # Yama düzeyi CSV'yi kaydet (y_true ve image_n_unique_colors dahildir)
    rf_patch_csv = os.path.join(PRED_DIR, f'patch_predictions_rf_baseline_seed_{seed}.csv')
    df_val_p.to_csv(rf_patch_csv, index=False)
    
    # Görüntü düzeyi havuzlama: 8 renkli alt küme raporlaması için görüntü düzeyindeki image_n_unique_colors kullanılır
    df_rf_img = df_val_p.groupby('image_id').agg({
        'class': 'first',
        'y_true': 'first',
        'prob_stego': 'mean',
        'prefix': 'first',
        'image_n_unique_colors': 'first'
    }).reset_index()
    assert len(df_rf_img) == len(val_meta), f"RF görüntü sayısı ({len(df_rf_img)}) validation sayısına ({len(val_meta)}) eşit değil!"
    df_rf_img['y_pred'] = (df_rf_img['prob_stego'] >= 0.5).astype(int)
    df_rf_img['seed'] = seed
    df_rf_img['variant'] = 'rf_baseline'
    
    rf_img_csv = os.path.join(PRED_DIR, f'image_predictions_rf_baseline_seed_{seed}.csv')
    df_rf_img.to_csv(rf_img_csv, index=False)
    
    # Bağımsız raporlama modülü ile hesapla
    rep = compute_validation_report(rf_img_csv, rf_patch_csv)
    
    # RF Baseline özet sonuçlarını ayrı CSV dosyasına kaydet
    rf_summary_row = {
        'model': 'RF_Patch_Baseline',
        'variant': 'rgb',
        'seed': seed,
        'n_train_images': int(df_train_p['image_id'].nunique()),
        'n_train_patches': int(len(df_train_p)),
        'n_val_images': int(df_val_p['image_id'].nunique()),
        'n_val_patches': int(len(df_val_p)),
        'n_all': rep['all']['n_images'],
        'all_acc': rep['all']['accuracy'],
        'all_bacc': rep['all']['balanced_accuracy'],
        'all_f1': rep['all']['macro_f1'],
        'all_auc': rep['all']['roc_auc'],
        'all_clean_rec': rep['all']['clean_recall'],
        'all_stego_rec': rep['all']['stego_recall'],
        'all_cm': str(rep['all']['cm']),
        'n_md5_clean': rep['md5_clean']['n_images'],
        'md5_clean_acc': rep['md5_clean']['accuracy'],
        'md5_clean_bacc': rep['md5_clean']['balanced_accuracy'],
        'md5_clean_f1': rep['md5_clean']['macro_f1'],
        'md5_clean_auc': rep['md5_clean']['roc_auc'],
        'md5_clean_clean_rec': rep['md5_clean']['clean_recall'],
        'md5_clean_stego_rec': rep['md5_clean']['stego_recall'],
        'n_clean20': rep['clean20']['n_images'],
        'clean20_acc': rep['clean20']['accuracy'],
        'clean20_bacc': rep['clean20']['balanced_accuracy'],
        'clean20_f1': rep['clean20']['macro_f1'],
        'clean20_auc': rep['clean20']['roc_auc'],
        'clean20_clean_rec': rep['clean20']['clean_recall'],
        'clean20_stego_rec': rep['clean20']['stego_recall'],
        'n_8c': rep['8color']['n_images'],
        '8c_acc': rep['8color']['accuracy'],
        '8c_bacc': rep['8color']['balanced_accuracy'],
        '8c_f1': rep['8color']['macro_f1'],
        '8c_auc': rep['8color']['roc_auc'],
        'fc_u72_acc': rep['fc_u72_acc'],
        'fc_oth_acc': rep['fc_oth_acc'],
        'pos_top_left_acc': rep['pos_accs'].get('top_left', np.nan),
        'pos_top_center_acc': rep['pos_accs'].get('top_center', np.nan),
        'pos_top_right_acc': rep['pos_accs'].get('top_right', np.nan),
        'pos_mid_left_acc': rep['pos_accs'].get('mid_left', np.nan),
        'pos_center_acc': rep['pos_accs'].get('center', np.nan),
        'pos_mid_right_acc': rep['pos_accs'].get('mid_right', np.nan),
        'pos_bottom_left_acc': rep['pos_accs'].get('bottom_left', np.nan),
        'pos_bottom_center_acc': rep['pos_accs'].get('bottom_center', np.nan),
        'pos_bottom_right_acc': rep['pos_accs'].get('bottom_right', np.nan)
    }
    rf_summary_csv = os.path.join(OUTPUT_DIR, f'h3_rf_baseline_sonuclari_seed_{seed}.csv')
    pd.DataFrame([rf_summary_row]).to_csv(rf_summary_csv, index=False)
    
    print("RF Yama Baseline Sonuçları (Görüntü Düzeyi Soft Voting):")
    print(f" - Tüm Validation (N={rep['all']['n_images']}) Macro F1: {rep['all']['macro_f1']}, Balanced Acc: {rep['all']['balanced_accuracy']}")
    print(f" - MD5-Clean Validation (N={rep['md5_clean']['n_images']}) Macro F1: {rep['md5_clean']['macro_f1']}, Balanced Acc: {rep['md5_clean']['balanced_accuracy']}")
    print(f" - Clean20 Validation (N={rep['clean20']['n_images']}) Macro F1: {rep['clean20']['macro_f1']}, Balanced Acc: {rep['clean20']['balanced_accuracy']}")
    print(f" - 8-Renk Alt Küme (N={rep['8color']['n_images']}) Macro F1: {rep['8color']['macro_f1']}, Balanced Acc: {rep['8color']['balanced_accuracy']}")
    print(f" - RF Özet CSV kaydedildi: {rf_summary_csv}")
    return rep

print("Yama düzeyi RF Baseline hazırlandı.")
"""

# Hücre 8: Deney Koşucusu
c8 = """# 7. H3 Deney Koşucusu (QUICK_TEST = True Varsayılan)
# Metadata yükleme ve kısıt kontrolü
assert os.path.exists(META_CSV), f"Metadata dosyası bulunamadı: {META_CSV}"
meta_df = pd.read_csv(META_CSV)

# Assert kontrolleri: Test split'i kesinlikle olmamalıdır!
assert 'test' not in meta_df['split'].unique(), "HATA: Metadata içinde test verisi tespit edildi!"
train_meta = meta_df[meta_df['split'] == 'train'].copy()
val_meta = meta_df[meta_df['split'] == 'validation'].copy()

assert len(train_meta) == 2640, f"Beklenen 2640 train yerine {len(train_meta)}!"
assert len(val_meta) == 566, f"Beklenen 566 val yerine {len(val_meta)}!"

print(f"Yüklenen Eğitim Görselleri (Train): {len(train_meta)}")
print(f"Yüklenen Doğrulama Görselleri (Val): {len(val_meta)}")

# ÇALIŞTIRMA MODU (VARSAYILAN: QUICK_TEST = True)
QUICK_TEST = True

if QUICK_TEST:
    print("\\n>>> HIZLI TEST MODU (1 Seed, 3 Epoch, RGB) <<<")
    res_run = train_and_eval_cnn(train_meta, val_meta, DATASET_SPLIT_PATH, variant='rgb', seed=42, epochs=3)
    rep_quick = compute_validation_report(res_run['img_csv'], res_run['patch_csv'])
    print(f"\\n--- HIZLI TEST RAPORU ---")
    print(f"Tüm Validation (N={rep_quick['all']['n_images']}) Macro F1: {rep_quick['all']['macro_f1']}, Balanced Acc: {rep_quick['all']['balanced_accuracy']}")
    print(f"MD5-Clean (N={rep_quick['md5_clean']['n_images']}) Macro F1: {rep_quick['md5_clean']['macro_f1']}, Balanced Acc: {rep_quick['md5_clean']['balanced_accuracy']}")
    print(f"Clean20 (N={rep_quick['clean20']['n_images']}) Macro F1: {rep_quick['clean20']['macro_f1']}, Balanced Acc: {rep_quick['clean20']['balanced_accuracy']}")
    print(f"8-Renk (N={rep_quick['8color']['n_images']}) Macro F1: {rep_quick['8color']['macro_f1']}, Balanced Acc: {rep_quick['8color']['balanced_accuracy']}")
else:
    print("\\n>>> TAM DENEY PROTOKOLÜ (3 Seed x 4 Varyant = 12 Koşul + RF Baseline) <<<")
    # Önce RF Baseline çalıştır
    rf_res = run_patch_rf_baseline(train_meta, val_meta, DATASET_SPLIT_PATH, seed=42)
    
    variants = ['rgb', 'channel_r', 'channel_g', 'channel_b']
    seeds = [42, 100, 2024]
    
    all_summary = []
    subset_rows = []
    for var in variants:
        for s in seeds:
            print(f"\\n=======================================================")
            print(f"  Çalıştırılıyor: Varyant={var.upper()} | Seed={s}")
            print(f"=======================================================")
            run_info = train_and_eval_cnn(train_meta, val_meta, DATASET_SPLIT_PATH, variant=var, seed=s, epochs=30)
            rep = compute_validation_report(run_info['img_csv'], run_info['patch_csv'])
            all_summary.append({
                'model': 'MiniStegNet',
                'variant': var,
                'seed': s,
                'best_epoch': run_info['best_epoch'],
                'best_val_loss': run_info['best_val_loss'],
                'time_sec': run_info['train_time_sec'],
                'n_all': rep['all']['n_images'],
                'all_acc': rep['all']['accuracy'],
                'all_bacc': rep['all']['balanced_accuracy'],
                'all_f1': rep['all']['macro_f1'],
                'all_auc': rep['all']['roc_auc'],
                'all_clean_rec': rep['all']['clean_recall'],
                'all_stego_rec': rep['all']['stego_recall'],
                'n_md5_clean': rep['md5_clean']['n_images'],
                'md5_clean_acc': rep['md5_clean']['accuracy'],
                'md5_clean_bacc': rep['md5_clean']['balanced_accuracy'],
                'md5_clean_f1': rep['md5_clean']['macro_f1'],
                'md5_clean_auc': rep['md5_clean']['roc_auc'],
                'md5_clean_clean_rec': rep['md5_clean']['clean_recall'],
                'md5_clean_stego_rec': rep['md5_clean']['stego_recall'],
                'n_clean20': rep['clean20']['n_images'],
                'clean20_acc': rep['clean20']['accuracy'],
                'clean20_bacc': rep['clean20']['balanced_accuracy'],
                'clean20_f1': rep['clean20']['macro_f1'],
                'clean20_auc': rep['clean20']['roc_auc'],
                'clean20_clean_rec': rep['clean20']['clean_recall'],
                'clean20_stego_rec': rep['clean20']['stego_recall'],
                'n_8c': rep['8color']['n_images'],
                '8c_acc': rep['8color']['accuracy'],
                '8c_bacc': rep['8color']['balanced_accuracy'],
                '8c_f1': rep['8color']['macro_f1'],
                '8c_auc': rep['8color']['roc_auc'],
                'fc_u72_acc': rep['fc_u72_acc'],
                'fc_oth_acc': rep['fc_oth_acc'],
                'pos_top_left_acc': rep['pos_accs'].get('top_left', np.nan),
                'pos_top_center_acc': rep['pos_accs'].get('top_center', np.nan),
                'pos_top_right_acc': rep['pos_accs'].get('top_right', np.nan),
                'pos_mid_left_acc': rep['pos_accs'].get('mid_left', np.nan),
                'pos_center_acc': rep['pos_accs'].get('center', np.nan),
                'pos_mid_right_acc': rep['pos_accs'].get('mid_right', np.nan),
                'pos_bottom_left_acc': rep['pos_accs'].get('bottom_left', np.nan),
                'pos_bottom_center_acc': rep['pos_accs'].get('bottom_center', np.nan),
                'pos_bottom_right_acc': rep['pos_accs'].get('bottom_right', np.nan)
            })
            for sub_name in ['all', 'md5_clean', 'clean20', '8color']:
                m_sub = rep[sub_name]
                subset_rows.append({
                    'model': 'MiniStegNet',
                    'variant': var,
                    'seed': s,
                    'subset': sub_name,
                    'n_images': m_sub['n_images'],
                    'accuracy': m_sub['accuracy'],
                    'balanced_accuracy': m_sub['balanced_accuracy'],
                    'macro_f1': m_sub['macro_f1'],
                    'roc_auc': m_sub['roc_auc'],
                    'clean_recall': m_sub['clean_recall'],
                    'stego_recall': m_sub['stego_recall'],
                    'cm': str(m_sub['cm'])
                })
            
    df_summary = pd.DataFrame(all_summary)
    final_csv = os.path.join(OUTPUT_DIR, 'h3_cnn_tum_deney_sonuclari.csv')
    df_summary.to_csv(final_csv, index=False)
    subset_csv = os.path.join(OUTPUT_DIR, 'h3_cnn_altkume_karsilastirma.csv')
    pd.DataFrame(subset_rows).to_csv(subset_csv, index=False)
    print(f"\\nNihai özet kaydedildi: {final_csv}")
    print(f"Alt küme karşılaştırma CSV kaydedildi: {subset_csv}")
    print(df_summary.to_string(index=False))
"""

# Hücre 9: Çok Sınıflı Deney Taslağı (Şimdilik çalıştırılmaz)
c9 = """# 8. Çok Sınıflı Deney Taslağı (3-Sınıflı STEGO: BPCS, LSB, PVD)
# [İLERİ AŞAMA TASLAĞI - ŞİMDİLİK ÇALIŞTIRILMAZ]
def build_multiclass_model(num_classes=3):
    model = MiniStegNet(in_channels=3, num_classes=num_classes)
    return model

print("Çok sınıflı deney taslağı hazırlandı (Çalıştırılmadı).")
"""

nb.cells = [
    nbf.v4.new_code_cell(c0),
    nbf.v4.new_markdown_cell(c1),
    nbf.v4.new_code_cell(c2),
    nbf.v4.new_code_cell(c3),
    nbf.v4.new_code_cell(c4),
    nbf.v4.new_code_cell(c5),
    nbf.v4.new_code_cell(c6),
    nbf.v4.new_code_cell(c7),
    nbf.v4.new_code_cell(c8),
    nbf.v4.new_code_cell(c9)
]

out_nb_path = 'h3_cnn_steganalysis.ipynb'
with open(out_nb_path, 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print(f"make_notebook.py başarıyla güncellendi ve {out_nb_path} üretildi.")
