# EXP3-v4 Nihai Test Değerlendirmesi Raporu

**Tarih:** 2026-12-18  
**Durum:** Nihai tek seferlik test değerlendirmesi (`eval()` + `torch.inference_mode()`). Ağırlıklar değiştirilmemiştir, eğitim/fine-tuning yapılmamıştır, eşik `0.5` sabit tutulmuştur ve test sonuçlarına göre model seçimi yapılmamıştır.

---

## 1. Değerlendirme Yapılandırması ve Kaynak Dosyalar

| Bileşen | Değer |
|---|---|
| Checkpoint | `c:\Users\ravza\Downloads\best_model (1).pt` (`epoch = 19`, `train_pooling = norm_lse`, `val_select_score = 0.999078`) |
| Mimari | `SRMStegNet` (`groups=3`, `tlu_threshold=3.0`, `num_classes=2`) |
| Pooling / Karar Eşiği | `norm_lse` (`lse_tau = 1.0`) / sabit `0.5` |
| Ön işleme / Yama | `stride64_edge` (`64×64`, `[0, 1]` → `SRMStegNet` içinde `round(x * 255)`) |
| Manifest | [yeni_paket_split_manifest.csv](file:///C:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_paket_split_manifest.csv) (`split == "test"`) |
| Örnek / Yama Sayısı | `1.872` görüntü (`144` RAW + `1.728` STEGO), `49.062` yama |
| Çalışma Süresi / Cihaz | `468.42 s` / `cpu` |

### Üretilen Çıktı Dosyaları (`EXP3_V4_FINAL_TEST/`)
- [evaluate_exp3_v4_test.py](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V4_FINAL_TEST/evaluate_exp3_v4_test.py)
- [test_metrics.json](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V4_FINAL_TEST/test_metrics.json)
- [test_predictions.csv](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V4_FINAL_TEST/test_predictions.csv) (`1.872` tahmin)
- [test_misclassified.csv](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V4_FINAL_TEST/test_misclassified.csv) (`11` yanlış sınıflandırılan görüntü)
- [test_breakdowns.csv](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V4_FINAL_TEST/test_breakdowns.csv)
- [confusion_matrix_test.png](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V4_FINAL_TEST/confusion_matrix_test.png)

---

## 2. Genel Nihai Test Metrikleri (`norm_lse`, Eşik = `0.5`)

| Metrik | Değer |
|---|---:|
| **Accuracy** | **0.994124** (`%99.41`) |
| **ROC-AUC** | **0.999470** |
| **Balanced Accuracy** | **0.993634** |
| **Macro Precision** | **0.967029** |
| **Macro Recall** | **0.993634** |
| **Macro F1** | **0.979886** |
| **RAW Recall** | **0.993056** (`143 / 144`) |
| **STEGO Recall** | **0.994213** (`1.718 / 1.728`) |
| **Confusion Matrix** | `[[143, 1], [10, 1718]]` (`1` FP, `10` FN) |

---

## 3. Domain, Yöntem ve Payload Kırılımları

### Domain Bazında Sonuçlar (her biri `36` RAW + `432` STEGO = `468` görüntü)

| Domain | Accuracy | Balanced Acc | ROC-AUC | Macro F1 | RAW Recall | STEGO Recall | FP / FN |
|---|---:|---:|---:|---:|---:|---:|---:|
| `BCC_pokemon` | 0.989316 | 0.981481 | 0.997749 | 0.963763 | 0.972222 | 0.990741 | `1` / `4` |
| `FC_full_color` | 1.000000 | 1.000000 | 1.000000 | 1.000000 | 1.000000 | 1.000000 | `0` / `0` |
| `Gray` | 0.989316 | 0.994213 | 0.999871 | 0.964622 | 1.000000 | 0.988426 | `0` / `5` |
| `SSC_android_icon` | 0.997863 | 0.998843 | 1.000000 | 0.992571 | 1.000000 | 0.997685 | `0` / `1` |

### Yöntem Bazında Sonuçlar (`576`'şar STEGO görüntüsü)

| Yöntem | STEGO Recall | TP / FN | Ortalama `prob_norm_lse` | En Düşük `prob_norm_lse` |
|---|---:|---:|---:|---:|
| `BPCS` | 0.993056 | `572` / `4` | 0.992984 | 0.002681 |
| `LSB` | 0.989583 | `570` / `6` | 0.987132 | 0.023641 |
| `PVD` | 1.000000 | `576` / `0` | 0.999929 | 0.980783 |

### Payload Türüne Göre Sonuçlar (`432`'şer STEGO görüntüsü)

| Payload Türü | STEGO Recall | TP / FN | Ortalama `prob_norm_lse` | En Düşük `prob_norm_lse` |
|---|---:|---:|---:|---:|
| `1_Plaintext_LoremIpsum` | 0.995370 | `430` / `2` | 0.995367 | 0.067694 |
| `2_Structured_Binary` | 0.983796 | `425` / `7` | 0.983699 | 0.002681 |
| `3_Compressed_Zlib` | 1.000000 | `432` / `0` | 0.998241 | 0.561820 |
| `4_Encrypted_AES256` | 0.997685 | `431` / `1` | 0.996087 | 0.299824 |

---

## 4. Yanlış Sınıflandırılan `11` Görüntü (`test_misclassified.csv`)

| `raw_id` | Domain | Yöntem | Payload | Boyut (`K`) | Gerçek → Tahmin | `prob_norm_lse` |
|---:|---|---|---|---:|---|---:|
| 366 | `BCC_pokemon` | `RAW` | `NONE` | `256×256` (`16`) | `0 → 1` | `0.999979` |
| 123 | `SSC_android_icon` | `LSB` | `1_Plaintext_LoremIpsum` | `128×128` (`4`) | `1 → 0` | `0.301881` |
| 268 | `BCC_pokemon` | `BPCS` | `2_Structured_Binary` | `256×256` (`16`) | `1 → 0` | `0.002681` |
| 296 | `BCC_pokemon` | `BPCS` | `1_Plaintext_LoremIpsum` | `256×256` (`16`) | `1 → 0` | `0.067694` |
| 296 | `BCC_pokemon` | `BPCS` | `4_Encrypted_AES256` | `256×256` (`16`) | `1 → 0` | `0.299824` |
| 299 | `BCC_pokemon` | `BPCS` | `2_Structured_Binary` | `256×256` (`16`) | `1 → 0` | `0.363032` |
| 557 | `Gray` | `LSB` | `2_Structured_Binary` | `256×256` (`16`) | `1 → 0` | `0.023641` |
| 649 | `Gray` | `LSB` | `2_Structured_Binary` | `256×256` (`16`) | `1 → 0` | `0.442660` |
| 696 | `Gray` | `LSB` | `2_Structured_Binary` | `256×256` (`16`) | `1 → 0` | `0.057388` |
| 705 | `Gray` | `LSB` | `2_Structured_Binary` | `256×256` (`16`) | `1 → 0` | `0.300049` |
| 706 | `Gray` | `LSB` | `2_Structured_Binary` | `256×256` (`16`) | `1 → 0` | `0.026662` |
