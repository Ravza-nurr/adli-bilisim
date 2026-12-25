# EXP3-v4 Tam Veri Eğitimi – Teknik Kontrol ve Hazırlık Raporu

**Tarih:** 2026-12-17  
**Kapsam:** Yalnızca hazırlık, veri/bellek/bütünlük doğrulaması ve Colab defteri oluşturma. **Eğitim başlatılmamıştır (`RUN_TRAINING = False`) ve test kümesine kesinlikle erişilmemiştir.**

---

## 1. Oluşturulan İzole Dosyalar ve Çıktı Yapısı

Mevcut EXP3-v3 (`exp3_srm_mil/`), EXP1, EXP2, EXP4 ve H1–H3 dosyalarına dokunulmamıştır. EXP3-v4 için ayrı klasör oluşturulmuştur:

- [train_exp3_srm_mil_v4.py](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp3_v4_full/train_exp3_srm_mil_v4.py)
- [make_exp3_v4_colab_notebook.py](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp3_v4_full/make_exp3_v4_colab_notebook.py)
- [exp3_srm_mil_colab_v4.ipynb](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp3_v4_full/exp3_srm_mil_colab_v4.ipynb) (`11` hücre, `0` çıktı, `RUN_TRAINING = False`)
- Planlanan Drive çıktı klasörü: `MyDrive/YZM365_YENI_VERI_EXP3_V4/outputs_exp3_v4_norm_lse/`

---

## 2. Mimari ve Eğitim Konfigürasyonu (EXP3-B Norm-LSE Temelli)

İstek doğrultusunda kanal-paylaşımlı SRM (`groups=1`) veya `Top-k` eğitim değişikliği **yapılmamıştır**:

| Parametre | Değer | Açıklama |
|---|---|---|
| Model | `SRMStegNet` (`tlu_threshold=3.0`) | Sabit 30×3 = 90 SRM filtre (`groups=3`), `TLU(T=3)`, `BatchNorm2d(90)`, `Conv1x1(90→32)` |
| Yama modu | `stride64_edge` | `min_size=64` |
| Eğitim pooling | `norm_lse` (`lse_tau=1.0`) | Değerlendirmede `max`, `top2`, `norm_lse` ayrı raporlanır |
| `batch_size` / `grad_accum` | `4` / `4` | Etkin batch = `16` bag |
| `sampler_num_bags` | `4032` | Epoch başına `1008` mikro-batch → `252` optimizer güncellemesi |
| `lr` / `weight_decay` / `clip` | `5e-4` / `1e-4` / `1.0` | `AdamW` + `ReduceLROnPlateau(mode='max', factor=0.5, patience=3, min_lr=1e-5)` |
| `max_epochs` / `patience` | `25` / `7` (`epoch >= 6`) | Her epoch sonunda `history.csv` ve `pooling_history.csv` diske yazılır |
| `use_amp` | `False` | `±1/255` LSB/PVD kalıntıları ve TLU sayısal kararlılığı için FP32 korunur |

---

## 3. Validation Seçim Protokolü (Aşırı Uyum Riskini Azaltma)

Aynı `144` ailelik (`1.872` görüntülük) validation kümesini hem epoch/checkpoint seçimi hem LR düşürme hem de erken durdurma için tekrarlı kullanmak, validation kümesine aşırı uyum (selection overfitting) riski doğurur. Bunu azaltmak için `split_validation_select_holdout(..., select_per_domain=12, seed=42)` fonksiyonu eklenmiştir:

1. **`val_select` (`48` `raw_id`, `48` `family_id`, `624` görüntü):** Her 4 domainden `12`'şer `raw_id` (`156` görüntü/domain). Yalnızca `selection_score = 0.5 * balanced_accuracy + 0.5 * roc_auc` ile `best_model.pt` seçimi, `ReduceLROnPlateau` ve early stopping için kullanılır.
2. **`val_eval` (`96` `raw_id`, `93` `family_id`, `1.248` görüntü):** Her 4 domainden `24`'er `raw_id` (`312` görüntü/domain). Eğitim ve epoch seçimi boyunca **hiçbir şekilde görülmez**; yalnızca eğitim bitiminde `best_model.pt` üzerinde tek seferde tarafsız doğrulama metriği olarak değerlendirilir.
3. **`val_full` (`144` `raw_id`, `1.872` görüntü):** Önceki EXP3-v3 tam validation sonuçlarıyla karşılaştırma bütünlüğü için sonda ek olarak raporlanır.

---

## 4. Doğrulanan Veri Dağılımı, Sınıf Dengesi ve Sızıntı Kontrolleri

Tüm kontroller SALT OKUNUR olarak `yeni_paket_manifest_train_val.csv` üzerinde çalıştırılmıştır (`test` manifesti açılmamıştır):

| Bölüm | Görüntü | `raw_id` | `family_id` | RAW | STEGO | Domain Dağılımı (`BCC / FC / Gray / SSC`) | Yöntem (`BPCS / LSB / PVD`) |
|---|---:|---:|---:|---:|---:|---|---|
| `train` | 8.723 | 671 | 663 | 671 | 8.052 | `2184 / 2184 / 2184 / 2171` (`13` adet `<64px` elendi) | `2684 / 2684 / 2684` |
| `val_select` | 624 | 48 | 48 | 48 | 576 | `156 / 156 / 156 / 156` | `192 / 192 / 192` |
| `val_eval` | 1.248 | 96 | 93 | 96 | 1.152 | `312 / 312 / 312 / 312` | `384 / 384 / 384` |
| `val_full` | 1.872 | 144 | 141 | 144 | 1.728 | `468 / 468 / 468 / 468` | `576 / 576 / 576` |

- **Sızıntı kontrolü (`train` / `val_select` / `val_eval`):** `raw_id` kesişimi = **`0`**, `family_id` kesişimi = **`0`**.
- **Test izolasyonu:** `load_train_val_manifest` `split_manifest` adını reddedecek şekilde doğrulandı (`PASS`).
- **`WeightedRandomSampler` (`num_samples=4032`, `seed=42`):** Örneklenen `4032` bag'in **`2010` RAW (`%49.85`)** ve **`2022` STEGO (`%50.15`)** olduğu doğrulandı.

---

## 5. Bellek Gereksinimi Analizi (Colab T4 GPU)

- **Yama sayıları (`stride64_edge`):**
  - `train`: `228.644` yama → **`2.617 GB`** (`uint8`, `(228644, 3, 64, 64)`)
  - `val_select`: `16.263` yama | `val_eval`: `32.604` yama | `val_full`: `48.867` yama → **`0.559 GB`** (`uint8`)
  - Toplam `uint8` yama belleği: `277.511` yama = **`3.176 GB`** (Colab sistem RAM'inde güvenli).
- **GPU VRAM (`T4 15 GB`):**
  - Eğitimde her mikro-batch `batch_size=4` bag içerir (`K_min=1`, `K_max=70`, yani tek mikro-batch'te en fazla `4 × 70 = 280` yama).
  - `gradient_accumulation_steps=4` ile `batch_size=4` korunduğu için FP32 aktivasyon/gradyan belleği T4 `15 GB` sınırının altında kalır; doğrulama `torch.inference_mode()` ile çalıştırılır ve epoch sonlarında `torch.cuda.empty_cache()` çağrılır.

---

## 6. Colab'a Yükleme ve Çalıştırma Adımları

1. Google Drive'da `MyDrive/YZM365_YENI_VERI_EXP3_V4/` klasörünü oluşturun ve içine şu dosyaları yükleyin:
   - `train_exp3_srm_mil_v4.py`
   - `exp3_srm_mil_colab_v4.ipynb`
2. Notebook, `srm_filters.py` ve `model_srm_stegnet.py` dosyalarını `YZM365_YENI_VERI_EXP3_V4` veya mevcut `YZM365_YENI_VERI_EXP3_V2` klasöründen; `dataset_mil_v2.py`, `yeni_paket_manifest_train_val.csv` ve veri ZIP dosyasını mevcut `YZM365_YENI_VERI_EXP2` klasöründen otomatik yükler.
3. Notebook'u **T4 GPU** runtime ile açın, ilk 3 hücreyi çalıştırıp yol/CRC/dağılım çıktılarını kontrol edin.
4. Onay verdiğinizde 4. hücrede `RUN_TRAINING = True` yaparak eğitimi başlatın.
