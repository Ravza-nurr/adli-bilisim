# EXP3-V3 TAM VALIDATION DEĞERLENDİRME RAPORU (`EXP3_V3_FULL_VALIDATION_RAPORU.md`)

**Tarih:** 17 Aralık 2026  
**Çıktı Klasörü:** `yeni_veri_calismasi/EXP3_V3_FULL_VALIDATION/`  
**Değerlendirilen Ağırlıklar:**
- **EXP3-A (`Max`):** `outputs_exp3_v3_max/best_model.pt` (`epoch = 8`, `train_pooling = max`)
- **EXP3-B (`Norm-LSE`):** `outputs_exp3_v3_norm_lse/best_model.pt` (`epoch = 10`, `train_pooling = norm_lse`)  
**Sınır Kontrolleri:** Eğitim yapılmadı, ağırlıklar güncellenmedi, `test` kümesine erişilmedi (`test_accessed = false`), mevcut deney dosyaları değiştirilmedi.

---

## 1. Ön Kontroller ve Yüklenen ZIP Dosyalarının Doğrulanması

- **ZIP Bütünlük ve Uyumluluk Kontrolü:** İki ZIP arşivi (`testzip() = None`, `8`'er dosya) `EXP3_V3_FULL_VALIDATION/extracted_v3_runs/` altına açıldı. Her iki `best_model.pt` dosyası `SRMStegNet(tlu_threshold=3.0, num_classes=2)` mimarisine `missing=[]`, `unexpected=[]` ile hatasız yüklendi.
- **ZIP İçindeki `104`-Görüntülük Val Sonuçlarının Doğrulanması:**
  - `EXP3-A (Max)`: `best_epoch = 8`, `Acc = 0,9423`, `ROC-AUC = 0,9818`, `BAcc = 0,9688`, `Macro F1 = 0,8475`, `RAW_R = 1,0000`, `STEGO_R = 0,9375`, `CM = [[8, 0], [6, 90]]` → **Bildirilen değerlerle %100 uyumlu.** (`6` hata: `3` `BCC_pokemon BPCS [rid=381]` + `3` `Gray LSB [rid=494]`).
  - `EXP3-B (Norm-LSE)`: `best_epoch = 10`, `Acc = 0,9519`, `ROC-AUC = 0,9727`, `BAcc = 0,9740`, `Macro F1 = 0,8676`, `RAW_R = 1,0000`, `STEGO_R = 0,9479`, `CM = [[8, 0], [5, 91]]` → **Bildirilen değerlerle %100 uyumlu.** (`5` hata: `1` `BCC_pokemon BPCS [rid=375]` + `4` `BCC_pokemon BPCS [rid=381]`).
- **Tam Validation Manifesti Kontrolü (`yeni_paket_manifest_train_val.csv`):**
  - Toplam **`1.872` görüntü** (`144` benzersiz `raw_id`: **`144` RAW + `1.728` STEGO**, `48.867` `stride64_edge` yaması, `<64px` filtrelenen `0`, `test` satırı `0`).
  - Checkpoint seçiminde kullanılan **`8` `raw_id`** (`[55, 85, 375, 381, 494, 595, 850, 958]` → `104` görüntü) ile bunun dışındaki **`136` görülmemiş validation ailesi** (`1.768` görüntü: `136` RAW + `1.632` STEGO) kesin olarak ayrılmıştır.

---

## 2. Tam Validation (`1.872`) vs `8` Seçim Ailesi (`104`) vs `136` Dışarıdaki Aile (`1.768`) Sonuçları

Aynı `stride64_edge` ön işleme ve birincil pooling (`train_pooling == eval_pooling`) ile elde edilen sonuçlar ([full_val_comparison.csv](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V3_FULL_VALIDATION/full_val_comparison.csv)):

| Model | Küme (`view`) | `N` (`RAW/STEGO`) | Accuracy | **Balanced Acc** | **ROC-AUC** | **Macro F1** | RAW Recall | STEGO Recall | CM (`[TN, FP; FN, TP]`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **EXP3-A (`Max`)** | **Tam Val (`full_1872`)** | `1.872` (`144/1728`) | `0,9193` | `0,9181` | `0,9723` | `0,7954` | `0,9167` | `0,9196` | `[[132, 12], [139, 1589]]` |
| | Seçim `8` Aile (`104`) | `104` (`8/96`) | `0,9423` | `0,9688` | `0,9818` | `0,8475` | `1,0000` | `0,9375` | `[[8, 0], [6, 90]]` |
| | **Dışındaki `136` Aile (`1.768`)** | `1.768` (`136/1632`) | `0,9180` | `0,9151` | `0,9719` | `0,7925` | `0,9118` | `0,9185` | `[[124, 12], [133, 1499]]` |
| **EXP3-B (`Norm-LSE`)** | **Tam Val (`full_1872`)** | `1.872` (`144/1728`) | **`0,9434`** | **`0,9439`** | **`0,9815`** | **`0,8440`** | **`0,9444`** | **`0,9433`** | `[[136, 8], [98, 1630]]` |
| | Seçim `8` Aile (`104`) | `104` (`8/96`) | `0,9519` | `0,9740` | `0,9727` | `0,8676` | `1,0000` | `0,9479` | `[[8, 0], [5, 91]]` |
| | **Dışındaki `136` Aile (`1.768`)** | `1.768` (`136/1632`) | **`0,9429`** | **`0,9421`** | **`0,9821`** | **`0,8427`** | **`0,9412`** | **`0,9430`** | `[[128, 8], [93, 1539]]` |

### Küçük Alt Küme Etkisi Değerlendirmesi
- `8` ailelik seçim alt kümesi (`104`) tahmin edildiği gibi hafif iyimserlik (`RAW_R = 1,0000`, `BAcc ~ +0,03–0,05`) göstermiş olsa da, **hiç görülmemiş `136` ailelik (`1.768` görüntü) kümede dahi genelleme performansı yüksek kalmıştır**:
  - `EXP3-B (Norm-LSE)` için `1.768` görüntüde **`Balanced Accuracy = 0,9421`** ve **`ROC-AUC = 0,9821`** (`104` görüntüdeki `0,9727`'den bile yüksek!).
  - `EXP3-B (Norm-LSE)`, `1.872` ve `1.768` kümelerinin tamamında `EXP3-A (Max)` modelini tüm ana metriklerde geride bırakmıştır.

---

## 3. Kaynak, Yöntem ve Payload Bazında Hata Analizi (`full_1872`)

### A. Kaynak Grubu (`domain`, her biri `36` RAW + `432` STEGO = `468` görüntü)

| Model | `domain` | `BAcc` | `ROC-AUC` | `Macro F1` | `RAW Recall` | `STEGO Recall` | CM (`[TN, FP; FN, TP]`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Max** | `SSC_android_icon` | `0,9722` | `0,9985` | `0,9141` | `0,9722` | `0,9722` | `[[35, 1], [12, 420]]` |
| | `BCC_pokemon` | `0,8356` | `0,9583` | `0,8400` | **`0,6944`** (`11` FP) | `0,9769` | `[[25, 11], [10, 422]]` |
| | `Gray` | `0,8646` | `0,9913` | `0,6122` | `1,0000` | **`0,7292`** (`117` FN) | `[[36, 0], [117, 315]]` |
| | `FC_full_color` | **`1,0000`** | **`1,0000`** | **`1,0000`** | **`1,0000`** | **`1,0000`** | `[[36, 0], [0, 432]]` |
| **Norm-LSE** | `SSC_android_icon` | `0,9340` | `0,9919` | `0,9080` | `0,8889` | `0,9792` | `[[32, 4], [9, 423]]` |
| | `BCC_pokemon` | `0,8981` | `0,9651` | `0,7390` | `0,9167` | **`0,8796`** (`52` FN) | `[[33, 3], [52, 380]]` |
| | `Gray` | `0,9433` | `0,9655` | `0,8011` | `0,9722` | `0,9144` (`37` FN) | `[[35, 1], [37, 395]]` |
| | `FC_full_color` | **`1,0000`** | **`1,0000`** | **`1,0000`** | **`1,0000`** | **`1,0000`** | `[[36, 0], [0, 432]]` |

### B. Yöntem (`RAW_vs_Method`, `144` RAW + `576` STEGO) ve Özel Odak (`BCC_Pokemon BPCS` & `Gray LSB`)

| Model | Yöntem (`RAW_vs_*`) | `BAcc` | `ROC-AUC` | `STEGO Recall` | Öne Çıkan Hata Odağı (`domain × method`) |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Max** | `RAW_vs_LSB` | `0,8950` | `0,9551` | `0,8733` (`73` FN) | **`Gray LSB`: `65` FN (`%54,86` recall, `AUC=0,9761`)**; `SSC LSB`: `8` FN |
| | `RAW_vs_PVD` | `0,9158` | `0,9758` | `0,9149` (`49` FN) | **`Gray PVD`: `49` FN (`%65,97` recall, `AUC=0,9977`)** |
| | `RAW_vs_BPCS` | `0,9436` | `0,9861` | `0,9705` (`17` FN) | `BCC BPCS`: `10` FN (`%93,06`), `SSC BPCS`: `4` FN, `Gray BPCS`: `3` FN |
| **Norm-LSE** | `RAW_vs_LSB` | `0,9436` | `0,9859` | `0,9427` (`33` FN) | **`Gray LSB`: `28` FN (`%80,56` recall, `AUC=0,9149`)**; `SSC LSB`: `5` FN |
| | `RAW_vs_PVD` | **`0,9644`** | **`0,9921`** | **`0,9844`** (`9` FN) | `Gray PVD`: `9` FN (`%93,75` recall) |
| | `RAW_vs_BPCS` | `0,9236` | `0,9666` | `0,9028` (`56` FN) | **`BCC BPCS`: `52` FN (`%63,89` recall, `AUC=0,9070`)**; `SSC BPCS`: `4` FN |

- **Neden `BCC_Pokemon BPCS` (`Norm-LSE`: `52` FN) vs `Max` (`10` FN, ama `11` `BCC` FP)?**
  - `BPCS` gömme, Pokemon sprite'larında yalnızca dokulu/karmaşık birkaç yamayı (`~%1,2–1,4` toplam piksel) değiştirir. `Norm-LSE` tüm `16` yamayı `ln(16)` ile yumuşattığı için seyrek `BPCS` yama skoru seyrelip `52` FN'ye yol açmaktadır (`BCC LSB` ve `BCC PVD` ise `Norm-LSE`'de **`%100,00`** yakalanmıştır). Buna karşılık `Max` en yüksek tek yamayı seçtiği için `BPCS`'de `93,06%` yakalar ama `BCC_pokemon` RAW görüntülerinin keskin sprite kenarlarında **`11` False Positive** (`RAW_R = 0,6944`) üretir.
- **Neden `Gray LSB` (`Max`: `65` FN / `Norm-LSE`: `28` FN)?**
  - `Gray` grubunda `Max` için `AUC = 0,9761` (`LSB`) ve `0,9977` (`PVD`) olmasına rağmen `0.50` eşiğinde çok sayıda FN çıkması, modelin `Gray` stego olasılıklarının sistematik olarak `0.50` sınırının altında kalmasından (eşik/margin kayması) kaynaklanmaktadır.

### C. Payload Kırılımı (`RAW_vs_Payload`, `144` RAW + `432` STEGO)
Her iki modelde de **`2_Structured_Binary`** en düşük yakalama oranını vermiştir (`Max`: `STEGO_R = 0,8542`, `AUC = 0,9473` vs diğer 3 payload `0,9306–0,9491`; `Norm-LSE`: `STEGO_R = 0,8843`, `AUC = 0,9668` vs diğer 3 payload `0,9606–0,9653`), bu da bu yükün daha az piksel değiştirmesiyle tutarlıdır.

---

## 4. EXP4 RGB Kanal Eşitliği Kestirme Yoluyla İlişkinin Değerlendirilmesi

- `EXP4` (`Full RF`) içinde `Gray` (`AUC = 1,0000`) ve `SSC_android_icon` (`0,9763`) yüksek çıkarken doğal renkli **`FC_full_color` (`AUC = 0,6521`)** ve **`BCC_pokemon` (`AUC = 0,6318`)** düşük kalmıştı (`R == G == B` kestirme yolu).
- **Tam validation (`1.872`) üzerindeki EXP3-v3 bulguları ise bunun tersi bir örüntü göstermektedir:**
  1. `R == G == B` kestirme yolunun bulunmadığı **`FC_full_color` (`eqRGB ≈ 0,19–0,24`)** grubunda hem `Max` hem `Norm-LSE` **`%100,00` (`468/468`, `AUC = 1,0000`)** başarı elde etmiştir.
  2. Tersine, `R == G == B` (`eqRGB = 1,000`) özelliğinin mevcut olduğu **`Gray`** grubu her iki modelde de en çok `FN` üreten alanlardan biri olmuştur (`Max` `STEGO_R = 0,7292`; `Norm-LSE` `0,9144`).
- **Temkinli Sonuç:** Kanal-paylaşımlı (`groups=1` veya gri-tonlamalı) bir ablasyon deneyi henüz yapılmadığı için `SRMStegNet`'in `Conv1x1(90→32)` katmanında kanal-arası ipuçlarını sıfır düzeyinde kullandığı **kesin olarak kanıtlanamaz**; ancak `FC_full_color`'daki `%100` ve `Gray`'deki `FN` örüntüsü, EXP3-v3 başarısının yalnızca `EXP4`'teki gibi bir `R == G == B` kestirme yoluna dayanmadığını kuvvetle düşündürmektedir.

---

## 5. Kaydedilen Çıktılar (`EXP3_V3_FULL_VALIDATION/`)

- [full_val_summary.json](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V3_FULL_VALIDATION/full_val_summary.json)
- [full_val_comparison.csv](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V3_FULL_VALIDATION/full_val_comparison.csv)
- [error_analysis_by_domain_method_payload.csv](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V3_FULL_VALIDATION/error_analysis_by_domain_method_payload.csv)
- [max_full_val_predictions.csv](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V3_FULL_VALIDATION/max_full_val_predictions.csv) & [norm_lse_full_val_predictions.csv](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V3_FULL_VALIDATION/norm_lse_full_val_predictions.csv)
- [evaluate_exp3_v3_full_val.py](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V3_FULL_VALIDATION/evaluate_exp3_v3_full_val.py)
