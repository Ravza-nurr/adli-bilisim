# Google Colab Ortamında Çalıştırma Kılavuzu (README_COLAB.md)
**YZM365 Adli Bilişim Projesi - H3 Aşaması**

Bu kılavuz, `h3_cnn_steganalysis.ipynb` dosyasının Google Colab ortamında T4 GPU hızlandırması ile sorunsuz çalıştırılması için gerekli adımları ve kuralları içerir.

---

### 1. Google Drive Hazırlığı ve ZIP İçeriği (Tam Uyuşma)

Notebook, veri yükleme ve etiketleme için **`h3_metadata_train_val.csv`** ve sızıntı analizi için **`train_val_ssim_ve_md5_ayrintili_analiz.csv`** dosyalarını beklemektedir. H2 özellik matrisi (`h2_ozellik_matrisi.csv`) test satırları içerdiğinden H3'te kesinlikle kullanılmaz ve ZIP içine eklenmesi gerekmez.

> [!CAUTION]
> **TEST KLASÖRÜ ZIP İÇİNE KESİNLİKLE EKLENMEMELİDİR!**  
> Test seti H3 aşamasında tamamen kilitli tutulmaktadır. ZIP dosyasında test klasörünün bulunması kabul edilemez.

#### ZIP Dosyası Kök Dizin Yapısı:
ZIP dosyasını oluştururken klasörleri doğrudan arşivleyin (gereksiz iç içe klasör oluşmasını önlemek için):
```text
H3_Colab_Paketi_YENI.zip
├── h3_cnn_steganalysis.ipynb                   (Colab çalıştırma defteri)
├── h3_yama_baseline.py                         (Yama düzeyi RF baseline modülü)
├── h3_yama_veri_hatti.py                       (Yama çıkarma ve 18 özellik modülü)
├── train/                                      (2.656 görsel)
├── validation/                                 (570 görsel)
├── h3_metadata_train_val.csv                   (3.206 satır: 2.640 train + 566 validation)
└── train_val_ssim_ve_md5_ayrintili_analiz.csv  (train-validation MD5 ve SSIM sızıntı analizi)
```
*(Hazırlanan `çıktı_klasörü/h3/H3_Colab_Paketi_YENI.zip` dosyasını Google Drive'da mevcut **`AdliB_H3_GUNCEL`** klasörünün içine yükleyin; yeni bir klasör oluşturmayın.)*

Google Drive'daki tam hedef konum:
`MyDrive/AdliB_H3_GUNCEL/H3_Colab_Paketi_YENI.zip` (Colab içinde `/content/drive/MyDrive/AdliB_H3_GUNCEL/H3_Colab_Paketi_YENI.zip`).

Güncel `h3_cnn_steganalysis.ipynb` dosyasını da aynı `AdliB_H3_GUNCEL` klasörüne yükleyerek Colab'da açın (eski `H3_Colab_Paketi.zip` dosyasına dokunulmamıştır).

---

### 2. Colab Çalışma Zamanı (Runtime) Ayarları

1. Google Colab menüsünden: **Runtime (Çalışma Zamanı) -> Change runtime type (Çalışma zamanı türünü değiştir)** seçeneğine tıklayın.
2. Donanım hızlandırıcı (Hardware accelerator) olarak **T4 GPU** seçin ve kaydedin.
3. Notebook'un **Hücre 0** (`# 0. Merkezi Parametreler...`, 1. sıradaki kod hücresi) içinde çalışma modunu aktif edin:
   ```python
   USE_COLAB = True
   ```

---

### 3. ZIP Açma ve Doğrulama Kontrolleri

Notebook'un 0. hücresi Google Drive'ınızı bağlar, ZIP dosyasını Colab'ın hızlı yerel NVMe SSD diskine (`/content/dataset_local`) açar, modül dizinini otomatik olarak `sys.path` içine ekler ve şu kritik doğrulamaları yapar:
```python
assert importlib.util.find_spec('h3_yama_baseline') is not None
assert importlib.util.find_spec('h3_yama_veri_hatti') is not None
assert os.path.exists(META_CSV), f"KRİTİK HATA: META_CSV bulunamadı: {META_CSV}"
assert os.path.exists(LEAK_CSV), f"KRİTİK HATA: LEAK_CSV bulunamadı: {LEAK_CSV}"
```

Açma işlemi tamamlandıktan sonra bir kod hücresi açarak klasör içeriğini doğrulayın:
```bash
!ls -la /content/dataset_local
```
**Beklenen Çıktı:**
```text
drwxr-xr-x train
drwxr-xr-x validation
-rw-r--r-- h3_yama_baseline.py
-rw-r--r-- h3_yama_veri_hatti.py
-rw-r--r-- h3_metadata_train_val.csv
-rw-r--r-- train_val_ssim_ve_md5_ayrintili_analiz.csv
```
*(Klasör listesinde kesinlikle `test` klasörü yer almamalıdır!)*

---

### 4. Çalıştırma Modları: QUICK_TEST vs. TAM DENEY

Notebook'un **Hücre 8** (`# 7. H3 Deney Koşucusu`, 9. sıradaki hücre) içinde `QUICK_TEST` parametresi yer alır:

#### A. Hızlı Test Modu (`QUICK_TEST = True` - Varsayılan):
- Yalnızca **1 tohum (`seed=42`)**, **3 epoch** ve **`rgb` varyantı** ile MiniStegNet CNN modelini 1-2 dakikada test eder.
- **DİKKAT:** `QUICK_TEST = True` modunda **Yama Düzeyi Random Forest Baseline ÇALIŞMAZ**. Bu mod yalnızca Colab ortamında kodun ve GPU'nun hata vermediğini doğrulamak içindir.

#### B. Tam Deney Protokolü (`QUICK_TEST = False`):
- Tam deneyi çalıştırmak için **Hücre 8** (`# 7. H3 Deney Koşucusu`) içindeki değişkeni şu şekilde değiştirin:
  ```python
  QUICK_TEST = False
  ```
- **Neler Çalışır:**
  1. **Yama Düzeyi Random Forest Baseline:** Tüm train yamalarında eğitilir ve validation yamaları üzerinde Soft Voting Pooling ile değerlendirilir.
  2. **MiniStegNet CNN (12 Koşul):** 4 Deterministik Varyant (`rgb`, `channel_r`, `channel_g`, `channel_b`) $\times$ 3 Tohum (`42, 100, 2024`) $\times$ 30 Epoch (Early stopping ile).
  3. **Tahmini Çalışma Süresi:** T4 GPU ile yaklaşık **25 - 40 dakika**.

---

### 5. Sonuçların Kalıcı Google Drive Kaydı

Notebook parametrik olarak tüm yeni çıktıları doğrudan ayrı bir Google Drive klasörüne yazacak şekilde yapılandırılmıştır (eski `YZM365_H3_OUTPUT` klasörüne kesinlikle dokunulmaz):
- **Yeni Kalıcı Çıktı Yolu:** `/content/drive/MyDrive/YZM365_H3_CNN_YENI_OUTPUT/`
- Oturum kapansa bile şu dosyalar Drive'da kalıcı olarak saklanır:
  - `checkpoints/` (`best_model_*.pt` en iyi model ağırlıkları)
  - `predictions/` (Yama ve görüntü düzeyinde `class` sütunlu CSV tahmin dosyaları)
  - `logs/` (Eğitim kaybı geçmişleri)
  - `h3_rf_baseline_sonuclari_seed_42.csv` (Yama düzeyi Random Forest baseline sonuçları; `all`, `md5_clean`, `clean20` ve 9 konum doğruluğu dahil)
  - `h3_cnn_tum_deney_sonuclari.csv` (Nihai CNN metrik karşılaştırma tablosu; `all`, `md5_clean`, `clean20`, `8color` gerçek görüntü sayıları ve 9 konum doğruluğu dahil)
  - `h3_cnn_altkume_karsilastirma.csv` (`all`, `md5_clean`, `clean20`, `8color` alt kümeleri için uzun biçimli karşılaştırma tablosu)
