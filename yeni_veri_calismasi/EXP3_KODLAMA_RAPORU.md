# DENEY 3 – `SRMStegNet` + MIL KODLAMA VE SMOKE TEST RAPORU (`EXP3_KODLAMA_RAPORU.md`)

**Tarih:** 13 Aralık 2026  
**İzole Klasör:** `yeni_veri_calismasi/exp3_srm_mil/`  
**Sınır Kontrolleri:** Tam eğitim başlatılmamıştır; mevcut `dataset_mil_v2.py`, Deney 1, Deney 2 ve H1–H3 çıktıları değiştirilmemiştir; `test` manifesti ve `test` görselleri okunmamıştır.

---

## 1. Oluşturulan Dosyalar

| Dosya | Açıklama |
| :--- | :--- |
| `exp3_srm_mil/srm_filters.py` | Doğrulanan 30 adet `5×5` SRM yüksek geçirgen çekirdek (`build_srm_30_kernels`) ve `groups=3`, `3 → 90` sabit `SRMFilterBank` (`padding_mode='reflect'`, `requires_grad=False`) |
| `exp3_srm_mil/model_srm_stegnet.py` | `SRMStegNet`: `torch.round(x * 255.0)` → `SRM(3→90)` → `TLU(T=3)` → `BatchNorm2d(90)` → `Conv1×1(90→32)` → 2× `Stride=1` artıklı blok (`MaxPool` yok) → 2× `AvgPool` artıklı blok → `GAP` → `Linear(128→64→2)` |
| `exp3_srm_mil/train_exp3_srm_mil.py` | `dataset_mil_v2.py`'yi değiştirmeden içe aktaran eğitim/değerlendirme modülü (`Max (Top-1)`, `Top-2`, `norm_lse`; seçim ölçütü `0,5 * Balanced Accuracy + 0,5 * ROC-AUC`) |
| `exp3_srm_mil/make_exp3_colab_notebook.py` | Colab defteri üretici betik |
| `exp3_srm_mil/exp3_srm_mil_colab.ipynb` | `11` hücreli, sıfır çıktılı (`outputs: []`) Colab Pro GPU defteri (`RUN_FULL_TRAINING = False`; `YZM365_YENI_VERI_EXP2` ZIP & manifestiyle uyumlu; çıktılar `outputs_exp3_srm_smoke/` altına) |
| `exp3_srm_mil/outputs_exp3_srm_smoke/` | Yerel 2-epoch smoke test çıktıları (`best_model.pt`, `config.json`, `history.csv`, `metrics.json`, `val_predictions.csv`, `loss_accuracy_curves.png`, `confusion_matrix.png`) |

---

## 2. Teknik ve Güvenlik Doğrulamaları

| Kontrol Kalemi | Sonuç | Kanıt / Ayrıntı |
| :--- | :---: | :--- |
| **Sözdizimi (`py_compile`)** | **Başarılı** | `srm_filters.py`, `model_srm_stegnet.py`, `train_exp3_srm_mil.py` hatasız derlendi |
| **30 SRM Çekirdeği & Parametre Sayısı** | **Başarılı** | `30/30` benzersiz, sıfır-toplam, `|center| = 1,0`; dondurulmuş `frozen_srm_params = 2.250`, eğitilebilir `trainable_params = 336.502` (toplam `338.752`) |
| **`dataset_mil_v2.py` Değişmezliği** | **Doğrulandı** | Dosya zaman damgası değişmedi (`13.12.2026 01:35:54`, `12.801` byte); `stride64_edge`, `raw_id` ve bag bütünlüğü korundu |
| **Tensör Boyut İzlemesi (`shape_trace`)** | **Doğrulandı** | `input_01: (4,3,64,64)` → `x_255: (4,3,64,64)` → `srm_90 / tlu_90 / bn_90: (4,90,64,64)` → `reduce_32 / block1 / block2: (4,32,64,64)` → `block3: (4,64,32,32)` → `block4: (4,128,16,16)` → `gap: (4,128)` → `logits: (4,2)` |
| **Test İzolasyonu** | **Doğrulandı** | `yeni_paket_split_manifest.csv` verildiğinde dosya okunmadan `AssertionError` ile reddedildi; `test_accessed = false` |
| **GPU Kontrolü** | **Not Edildi** | Yerel Windows makinede `torch.cuda.is_available() = False` olduğundan yerel smoke test CPU'da (`peak_vram_mb = null`) koşulmuştur; Colab defteri (`exp3_srm_mil_colab.ipynb`) `require_gpu = True` ile T4/GPU kontrolü ve `peak_vram_mb` kaydı içerir |

---

## 3. Yerel 2-Epoch Smoke Test Sonuçları (`outputs_exp3_srm_smoke/`)

> **Uyarı:** Aşağıdaki değerler yalnızca `12` train `raw_id` (`156` bag / `3.159` yama) ve `8` validation `raw_id` (`104` bag / `1.820` yama) üzerinde **2 epoch (`12` adım)** çalıştırılan boru hattı doğrulamasıdır; gerçek model performansı olarak yorumlanamaz.

- **Süre ve Durum:** `2` epoch toplam **`211,72` sn** (Epoch 1: `93,5` sn, Epoch 2: `112,8` sn — CPU); `best_epoch = 1` (`selection_score = 0,5046`), `0` hata.
- **Eğitim İlerlemesi:** Epoch 1 `tr_loss = 0,7048`, Epoch 2 `tr_loss = 0,7196`.
- **Aynı Model Çıktıları Üzerinde Pooling Karşılaştırması (`best_epoch = 1`):**

| Pooling | Accuracy | Balanced Acc | ROC-AUC | Macro F1 | RAW Recall | STEGO Recall | `pred_stego_rate` | `selection_score` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Max (Top-1)`** | `0,9231` | `0,5000` | `0,5091` | `0,4800` | `0,0000` | `1,0000` | `1,0000` | `0,5046` |
| **`Top-2`** | `0,9231` | `0,5000` | `0,5065` | `0,4800` | `0,0000` | `1,0000` | `1,0000` | `0,5033` |
| **`norm_lse`** | `0,8173` | `0,5000` | `0,5026` | `0,4968` | `0,1250` | `0,8750` | `0,8750` | `0,5013` |

- **Kaydedilen Tüm Çıktı Dosyaları (`outputs_exp3_srm_smoke/`):** `best_model.pt`, `config.json`, `history.csv`, `metrics.json`, `val_predictions.csv`, `loss_accuracy_curves.png`, `confusion_matrix.png`.

---

## 4. Colab Pro GPU Smoke Test ve Onay Sonrası Tam Eğitim Adımı

- **Drive Yükleme:** `MyDrive/YZM365_YENI_VERI_EXP3/` (veya mevcut `MyDrive/YZM365_YENI_VERI_EXP2/`) klasörüne şu `4` dosyayı yüklemeniz yeterlidir (`dataset_mil_v2.py`, `yeni_paket_manifest_train_val.csv` ve `Mendeley_Yeni_Verı_Paketi.zip` zaten `EXP2`/`EXP1` içinden otomatik okunur):
  1. `srm_filters.py`
  2. `model_srm_stegnet.py`
  3. `train_exp3_srm_mil.py`
  4. `exp3_srm_mil_colab.ipynb`
- **Tam Eğitim:** Colab defterinde Hücre 4 (`outputs_exp3_srm_smoke/` üzerinde GPU VRAM & hız smoke testi) doğrulandıktan ve onayınız alındıktan sonra Hücre 5'teki `RUN_FULL_TRAINING = True` yapılarak başlatılacaktır.
