# EXP5 – Bağımsız Nihai Test Değerlendirme Raporu

> **Kilitli Test Protokolü:** Bu değerlendirme, kilitli `split=test` kümesi (`1.872` görüntü: `144` RAW + `576` LSB + `576` BPCS + `576` PVD; `49.062` adet `64×64` yama) üzerindeki **ilk ve nihai** EXP5 testidir. Test sonuçları model geliştirme, hiperparametre ayarı veya checkpoint seçimi için kullanılmamıştır.

---

## 1. Değerlendirme Yapılandırması

| Bileşen | Değer |
|---|---|
| Model | `Exp5SRMStegNet` (`srm_mode="groups3"`, `TLU T=3.0`, `num_classes=4`) |
| Sınıflar | `RAW (0)`, `LSB (1)`, `BPCS (2)`, `PVD (3)` |
| Checkpoint | `webapp/backend/weights/best_model_exp5.pt` (Epoch `19`) |
| Yama Çıkarımı | `stride64_edge` (`64×64`, RGB, `[0,1]`, yeniden boyutlandırma yok) |
| MIL Pooling | `norm_lse` (`tau=1.0`) |
| Manifest | `yeni_paket_split_manifest.csv` (`split="test"`, `n=1.872`) |
| Donanım / Süre | `CPU` (chunked inference, `chunk_size=64`), `489.77` saniye |

---

## 2. Genel Test Metrikleri (`n = 1.872`)

| Metrik | Değer |
|---|---|
| **Accuracy** | **%99.09** (`0.990919`, `1.855 / 1.872`) |
| **Balanced Accuracy** | **%99.13** (`0.991319`) |
| **Macro Precision** | **%97.44** (`0.974404`) |
| **Macro Recall** | **%99.13** (`0.991319`) |
| **Macro F1** | **%98.23** (`0.982260`) |
| **OvR Macro ROC-AUC** | **%99.99** (`0.999907`) |
| **Yanlış Sınıflandırılan** | `17 / 1.872` |

---

## 3. Sınıf Bazlı Sonuçlar ve 4×4 Confusion Matrix

### Sınıf Bazlı Metrikler

| Sınıf | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| `RAW` | `0.8994` (`143/159`) | `0.9931` (`143/144`) | `0.9439` | `144` |
| `LSB` | `1.0000` (`567/567`) | `0.9844` (`567/576`) | `0.9921` | `576` |
| `BPCS` | `0.9982` (`569/570`) | `0.9878` (`569/576`) | `0.9930` | `576` |
| `PVD` | `1.0000` (`576/576`) | `1.0000` (`576/576`) | `1.0000` | `576` |

### 4×4 Confusion Matrix

| Gerçek \ Tahmin | `RAW` | `LSB` | `BPCS` | `PVD` |
|---|---|---|---|---|
| **`RAW`** (`144`) | **143** | 0 | 1 | 0 |
| **`LSB`** (`576`) | 9 | **567** | 0 | 0 |
| **`BPCS`** (`576`) | 7 | 0 | **569** | 0 |
| **`PVD`** (`576`) | 0 | 0 | 0 | **576** |

> **Önemli Gözlem:** Steganografi yöntemleri (`LSB`, `BPCS`, `PVD`) kendi aralarında **hiç karıştırılmamıştır** (`0` yöntem-arası hata). 17 hatanın tamamı `STEGO → RAW` (`9` `LSB`, `7` `BPCS`) veya `RAW → BPCS` (`1`) yönündedir.

---

## 4. Domain ve Payload Kırılımı

### Domain Bazında (`n = 468 / domain`)
- `FC_full_color`: **%100.00** Accuracy (`0` hata)
- `SSC_android_icon`: **%100.00** Accuracy (`0` hata)
- `BCC_pokemon`: **%98.29** Accuracy (`Balanced Acc: %98.09`, `Macro F1: %96.73` — `8` hata: `1` `RAW→BPCS`, `7` `BPCS→RAW`)
- `Gray`: **%98.08** Accuracy (`Balanced Acc: %98.44`, `Macro F1: %96.42` — `9` hata: `9` `LSB→RAW`)

### Payload × Yöntem Recall Özeti (`n = 144 / hücre`)
- `1_Plaintext_LoremIpsum`: `LSB %98.61` · `BPCS %97.92` · `PVD %100.00`
- `2_Structured_Binary`: `LSB %96.53` · `BPCS %99.31` · `PVD %100.00`
- `3_Compressed_Zlib`: `LSB %99.31` · `BPCS %99.31` · `PVD %100.00`
- `4_Encrypted_AES256`: `LSB %99.31` · `BPCS %98.61` · `PVD %100.00`

---

## 5. Yanlış Sınıflandırılan 17 Görüntünün Özeti

1. **`BCC_pokemon` (`8` hata):**
   - `raw_id=303` (`FAM_0300`, `063__BCC__267.png`): `RAW → BPCS` (`prob_bpcs=0.866583`)
   - `raw_id=268` (`FAM_0266`, `028__BCC__170.png`): `4` payload'ın tamamında `BPCS → RAW`
   - `raw_id=296` (`FAM_0293`, `056__BCC__25-belle.png`): `1_Plaintext` ve `4_AES256` payloadlarında `BPCS → RAW`
   - `raw_id=366` (`FAM_0358`, `126__BCC__432.png`): `1_Plaintext` payloadında `BPCS → RAW`
2. **`Gray` (`9` hata, tamamı `LSB → RAW`):**
   - `raw_id=557` (`FAM_0546`, `077__Gray__3433.png`): `4` payload'ın tamamında `LSB → RAW`
   - `raw_id=696` (`FAM_0685`, `216__Gray__9039.png`): `1_Plaintext` ve `2_Structured_Binary` payloadlarında `LSB → RAW`
   - `raw_id=581` (`FAM_0570`, `101__Gray__428.png`), `raw_id=698` (`FAM_0687`, `218__Gray__9081.png`), `raw_id=706` (`FAM_0695`, `226__Gray__9436.png`): `2_Structured_Binary` payloadında `LSB → RAW`

---

## 6. Üretilen Çıktı Dosyaları
- `test_metrics.json`
- `test_predictions.csv`
- `test_misclassified.csv`
- `test_breakdowns.csv`
- `confusion_matrix_test.png`
- `EXP5_FINAL_TEST_RAPORU.md`
