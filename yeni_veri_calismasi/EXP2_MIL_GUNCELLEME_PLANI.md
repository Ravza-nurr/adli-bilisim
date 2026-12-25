# DENEY 2 (AŞAMA 2) – MIL GÜNCELLEME VE DENEY PLANI (`EXP2_MIL_GUNCELLEME_PLANI.md`)

**Tarih:** 13 Aralık 2026  
**Kapsam:** `yeni_veri_calismasi/exp2_mil_raw_vs_stego/` altında eklenen Aşama 2 modülleri (`dataset_mil_v2.py`, `train_exp2_mil_v2.py`, `exp2_mil_v2_colab.ipynb`).  
**Korunan Dosyalar:** Mevcut Deney 2 v1 dosyaları (`dataset_mil_loader.py`, `train_exp2_mil.py`, `exp2_mil_raw_vs_stego_colab.ipynb`, `smoke_test_outputs/`), Deney 1 (`exp1_raw_vs_stego/`, `colab_exp1/`) ve H1–H3 çıktıları hiçbir şekilde değiştirilmemiştir. Test manifesti (`yeni_paket_split_manifest.csv`) ve `test` görselleri okunmamıştır.

---

## 1. Yapılan Güncellemeler ve Teknik Değişiklikler

1. **Çoklu Yama Çıkarım Modları (`dataset_mil_v2.py`):**
   - `get_patch_coords(w, h, mode, patch_size=64)` fonksiyonu ile hem `train` hem `validation` için birebir aynı deterministik koordinat mantığı sağlandı:
     - `det9`: `64×64` görsellerde `1` yama `(0,0,64,64)`; `>64×64` görsellerde `3×3 = 9` deterministik yama.
     - `stride64`: `range(0, dim - 64 + 1, 64)` ile örtüşmesiz sıkı `64×64` ızgara.
     - `stride64_edge`: sağ ve alt kenarları %100 kapsamak için son konumu `dim - 64`'e hizalayan yoğun `64×64` ızgara.
   - `load_train_val_manifest`: Yalnızca `yeni_paket_manifest_train_val.csv` dosyasını kabul eder (`split_manifest` adı veya `test` satırı görürse hata fırlatır); her `raw_id` için `13` dosyanın aynı split'te ve aynı koordinatlarda olduğunu `assert` ile doğrular.
   - `audit_patch_visibility`: Her STEGO görselinin seçilen yamalarda karşılık gelen RAW'a göre en az 1 piksel değişimi taşıyıp taşımadığını yöntem, payload ve kaynak grubu bazında raporlar.

2. **Aynı Model Çıktıları Üzerinde Çoklu Pooling Karşılaştırması (`train_exp2_mil_v2.py`):**
   - `MiniStegNet` (`102.082` parametre) mimarisi **değiştirilmemiştir** (henüz SRM / high-pass filtresi eklenmemiştir).
   - `evaluate_all_poolings`, tek bir ileri beslemeden elde edilen ham yama log-odds skorları ($s_k = z_{k,1} - z_{k,0}$) üzerinde dört pooling yöntemini eşzamanlı değerlendirir:
     - `max` ($\max_k s_k$)
     - `top1` (en yüksek `1` skor; `max` ile eşdeğer referans)
     - `top2` (en yüksek $\min(2, K)$ yamanın ortalaması)
     - `norm_lse` (bag uzunluğuna göre normalize LogSumExp: $\tau (\text{logsumexp}(s/\tau) - \ln K)$, $\tau = 1,0$)
   - Her pooling için `n_patches_eq_1` (`64×64`) ve `n_patches_gt_1` (`>64×64`) alt grupları ayrı ayrı hesaplanarak bag boyutu yanlılığı ölçülür.

3. **Zengin Metrikler ve Dengeli Seçim Ölçütü:**
   - Kaydedilen metrikler: `accuracy`, `balanced_accuracy`, `roc_auc`, `macro_precision`, `macro_recall`, `macro_f1`, `raw_recall`, `stego_recall`, `pred_stego_rate` ve `confusion_matrix`.
   - Model seçim ölçütü olarak yalnızca `Accuracy` veya `Macro F1` kullanılmaz; bunun yerine **`selection_score = 0.5 * Balanced Accuracy + 0.5 * ROC-AUC`** kullanılır (`val_predictions.csv` içine 4 pooling için tahmin ve olasılıklar ayrı sütunlarda yazılır).

---

## 2. Doğrulanan Yama Sayıları, RAM Maliyeti ve Yama Görünürlüğü

### A. Çıkarım Modlarına Göre Yama Sayıları ve RAM (`train`: `8.723`, `val`: `1.872` görsel)

| Yama Modu | `train` Yamaları | `validation` Yamaları | Toplam Yama | Bellek (`uint8` RAM) |
| :--- | :---: | :---: | :---: | :---: |
| `det9` | `69.771` | `14.872` | `84.643` | **`0,97 GB`** |
| `stride64` | `193.453` | `41.379` | `234.832` | **`2,69 GB`** |
| `stride64_edge` | `228.644` | `48.867` | `277.511` | **`3,18 GB`** |

### B. Doğrulanan Validation Yama Görünürlüğü (`1.728` STEGO Görseli = `576` / Yöntem)

| Mod | `LSB` Görünür | `PVD` Görünür | `BPCS` Görünür | Görünmez (`0` Fark) |
| :--- | :---: | :---: | :---: | :---: |
| `det9` | `576 / 576` (`%100,00`) | `576 / 576` (`%100,00`) | **`516 / 576` (`%89,58`)** | **`60` BPCS** (`0` LSB, `0` PVD) |
| `stride64_edge` | `576 / 576` (`%100,00`) | `576 / 576` (`%100,00`) | **`576 / 576` (`%100,00`)** | **`0`** |

- **`norm_lse` Uzunluk Değişmezliği Doğrulaması:** Sabit yama skoru (`0.3`) için `K=1` ve `K=9` bag'lerinin eşit çıktı verdiği (`0.3000 == 0.3000`) birim kontrolüyle doğrulanmıştır.

---

## 3. Karşılaştırılacak Konfigürasyonlar ve Beklenen Hesaplama Maliyeti

Tüm koşular sabit `seed=42`, `MiniStegNet`, bag düzeyinde `WeightedRandomSampler(num_samples=4032)`, `batch_size=16` bag, `max_epochs=20`, `patience=6` ile planlanmaktadır:

| Aşama / Konfigürasyon | `patch_mode` | `train_pooling` | `val` Değerlendirmesi | Tahmini Süre (Colab Pro GPU — çıkarım) |
| :--- | :---: | :---: | :---: | :--- |
| **2A-1 (Referans)** | `det9` | `max` | 4 pooling eşzamanlı | ~`2–3` dk (`1 GB` RAM) *(tahmini)* |
| **2A-2** | `stride64` | `max` | 4 pooling eşzamanlı | ~`4–6` dk (`2,7 GB` RAM) *(tahmini)* |
| **2A-3** | `stride64_edge` | `max` | 4 pooling eşzamanlı | ~`5–7` dk (`3,2 GB` RAM) *(tahmini)* |
| **2B-1** | `stride64_edge` | `top2` | 4 pooling eşzamanlı | ~`5–7` dk (`3,2 GB` RAM) *(tahmini)* |
| **2B-2** | `stride64_edge` | `norm_lse` | 4 pooling eşzamanlı | ~`5–7` dk (`3,2 GB` RAM) *(tahmini)* |

> **Pooling Seçimi Politikası:** Aşama 2A ve 2B koşularında `ROC-AUC`, `Balanced Accuracy`, `RAW/STEGO Recall`, `pred_stego_rate` ve `n_patches_eq_1` vs `n_patches_gt_1` yanlılık farkları görülmeden hiçbir pooling yöntemi kesin olarak seçilmeyecektir.

---

## 4. Bir Sonraki Adım (Öneri)

1. Google Colab Pro (GPU) ortamında `exp2_mil_v2_colab.ipynb` dosyasını (`dataset_mil_v2.py` ve `train_exp2_mil_v2.py` ile birlikte) açıp ilk olarak **`PATCH_MODE = 'stride64_edge'`**, **`TRAIN_POOLING = 'max'`** (ve karşılaştırma için `PATCH_MODE = 'det9'`, `TRAIN_POOLING = 'max'`) tam eğitimini çalıştırmak.
2. Elde edilecek `metrics.json` ve `history.csv` çıktılarını inceleyip:
   - Eğer `MiniStegNet` yoğun yamalar + MIL ile sinyal öğrenebiliyorsa (`val_roc_auc` ve `val_balanced_accuracy` şans düzeyinin anlamlı biçimde üzerine çıkıyorsa) Aşama 2B pooling (`top2`, `norm_lse`) karşılaştırmasını tamamlamak;
   - Eğer `MiniStegNet` ham `[0, 1]` piksel uzayında yine `ROC-AUC ≈ 0,50` bandında kalırsa, bu durumu kanıtlayıp **Aşama 3** olarak **SRM / KV yüksek geçirgen ön filtreli** yeni bir mimari deneyine geçmek.
