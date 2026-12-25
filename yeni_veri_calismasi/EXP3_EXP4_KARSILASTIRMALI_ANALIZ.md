# EXP3-V3 VE EXP4 KARŞILAŞTIRMALI ANALİZ RAPORU (`EXP3_EXP4_KARSILASTIRMALI_ANALIZ.md`)

**Tarih:** 17 Aralık 2026  
**Dayanak Raporlar ve Çıktılar:**
- EXP3-v3 Tam Validation: [EXP3_V3_FULL_VALIDATION_RAPORU.md](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V3_FULL_VALIDATION_RAPORU.md), [full_val_comparison.csv](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V3_FULL_VALIDATION/full_val_comparison.csv), [error_analysis_by_domain_method_payload.csv](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V3_FULL_VALIDATION/error_analysis_by_domain_method_payload.csv)
- EXP3-v3 Denetimi: [EXP3_V3_DENETIM_RAPORU.md](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP3_V3_DENETIM_RAPORU.md)
- EXP4 RF/KNN: [EXP4_RF_KNN_RAPORU.md](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP4_RF_KNN_RAPORU.md), [experiments_comparison.csv](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp4_rf_knn_steganalysis/outputs/experiments_comparison.csv), [all_breakdowns.csv](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp4_rf_knn_steganalysis/outputs/all_breakdowns.csv)

**Sınırlar:** Yeni eğitim başlatılmamıştır, `test` kümesine (`1.872` görüntü) erişilmemiştir ve mevcut deney dosyaları değiştirilmemiştir.

---

## 1. Veri Bölme ve Değerlendirme Protokollerinin Karşılaştırması (Doğrudan Kıyaslama Sınırları)

Her iki deney ailesi de sonunda aynı **`1.872` görüntülük tam validation kümesi** (`144` `raw_id`: `144` RAW + `1.728` STEGO) üzerinde değerlendirilmiş olsa da, **eğitim ve seçim koşulları özdeş değildir**:

| Protokol Boyutu | EXP3-v3 (`SRMStegNet + MIL`) | EXP4 (`RF / KNN`) | Kıyaslama Sınırı |
| :--- | :--- | :--- | :--- |
| **Eğitim Verisi** | `100` `raw_id` = `1.300` görüntü (`domain` başına `25` `raw_id`; `>=64px`) | `672` `raw_id` = `8.736` görüntü (`60×60` `raw_id=195` dahil; `KNN Balanced Paired`: `1.344` görüntü) | EXP3-v3 `~6,7×` daha az kapak ailesiyle eğitilmiştir (`KNN Balanced` hariç) |
| **Özellik / Temsil** | Uçtan uca `64×64` `stride64_edge` yamalar + sabit 30 SRM (`groups=3`) + MIL pooling | Görüntü geneli `135` (`Full`) ve `126` (`Ablation`) el yapımı istatistik | Yerel uzamsal harita vs küresel özet |
| **Model / Eşik Seçimi** | `best_model.pt` (`epoch 8` / `10`) validation içindeki `8` aile (`104` görüntü) üzerinden seçildi; sabit `0.50` eşiği kullanıldı | Hiperparametre ve `OOF` eşiği yalnızca `train` içi `5-fold StratifiedGroupKFold(groups=family_id)` ile seçildi | `EXP3-v3` değerlendirmesi için seçim dışı **`1.768` (`136` aile)** sütunu esas alınmalıdır |
| **Test İzolasyonu** | `test` kümesi tamamen kapalı (`test_accessed = false`) | `test` kümesi tamamen kapalı (`test_accessed = false`) | Her ikisi de validation tabanlıdır |

> **Metodolojik İlke:** Yukarıdaki eğitim miktarı ve seçim farkları nedeniyle iki deneyin ham puanları tek başına "hangi aile daha iyi" şeklinde mutlak kıyaslama olarak değil, **hangi temsil biçiminin (`yerel SRM-CNN` vs `küresel özet RF/KNN`) hangi gömme ve görüntü türlerinde başarılı veya kırılgan olduğunu** anlamak için birlikte değerlendirilmelidir.

---

## 2. `1.872` Görüntülük Tam Validation Sonuç Özeti

| Deney / Model | Eğitim Kümesi | Değerlendirme Kümesi | `ROC-AUC` | `Balanced Acc` | `Macro F1` | `RAW Recall` | `STEGO Recall` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **EXP3-B (`Norm-LSE`)** | `100` `raw_id` | Tam Val (`1.872`) | **`0,9815`** | **`0,9439`** | **`0,8440`** | **`0,9444`** | **`0,9433`** |
| **EXP3-B (`Norm-LSE`)** | `100` `raw_id` | Seçim Dışı (`1.768`) | **`0,9821`** | **`0,9421`** | **`0,8427`** | **`0,9412`** | **`0,9430`** |
| **EXP3-A (`Max`)** | `100` `raw_id` | Tam Val (`1.872`) | `0,9723` | `0,9181` | `0,7954` | `0,9167` | `0,9196` |
| **EXP3-A (`Max`)** | `100` `raw_id` | Seçim Dışı (`1.768`) | `0,9719` | `0,9151` | `0,7925` | `0,9118` | `0,9185` |
| **EXP4 `01_full_rf_balanced`** (`D=135`) | `672` `raw_id` | Tam Val (`1.872`, `@0.50`) | `0,8860` | `0,7078` | `0,7791` | `0,4167` | `0,9988` |
| **EXP4 `01_full_rf_balanced`** (`D=135`) | `672` `raw_id` | Tam Val (`1.872`, `@OOF 0.79`) | `0,8860` | `0,7786` | `0,5974` | `0,7986` | `0,7587` |
| **EXP4 `04_ablation_rf_balanced`** (`D=126`) | `672` `raw_id` | Tam Val (`1.872`, `@OOF 0.81`) | `0,6363` | `0,5909` | `0,4377` | `0,6319` | `0,5498` |
| **EXP4 KNN (`Full` / `Ablation`, en iyi `OOF`)** | `672` `raw_id` | Tam Val (`1.872`) | `0,6899` / `0,5929` | `0,6308` / `0,5631` | `0,5059` / `0,4432` | — | — |

---

## 3. Güçlü ve Zayıf Yönlerin Karşılaştırmalı Analizi

### A. Doğal Çok Renkli Fotoğraflar (`FC_full_color`, `468` görüntü)
- **EXP4 (Zayıf):** `Full RF` yalnızca `AUC = 0,6521` (`BAcc = 0,6285`) ve `Ablation RF` `AUC = 0,6369` (`BAcc = 0,5856`) elde etmiştir. `590×445` boyutlu bu görüntülerde gömme yalnızca `%0,24–0,65` piksel değiştirdiği için görüntü geneli ortalama istatistikler sinyal/gürültü oranında zayıf kalmaktadır.
- **EXP3-v3 (Çok Güçlü):** Hem `Max` hem `Norm-LSE` **`%100,00` (`468/468`, `AUC = 1,0000`, `BAcc = 1,0000`)** başarı sağlamıştır. `64×64` yerel yamalar (`K=70`) üzerinde `SRM` yüksek-geçiren haritalarının uzamsal konvolüsyonla işlenmesi, küresel özetlerin kaçırdığı zayıf uzamsal stego izlerini yakalamıştır.

### B. `Gray` Grubu ve Kanal Eşitliği Kestirme Yolu (`468` görüntü)
- **EXP4 (`Full` vs `Ablation`):** `01_full_rf_balanced` içinde ilk **9 en önemli özelliğin tamamı** `cross_channel` (`xc_*`) özellikleridir (`xc_eq_rgb_ratio` birinci sırada) ve `Gray` grubunda `AUC = 1,0000` alınmıştır. `xc_*` çıkarıldığında (`04_ablation_rf_balanced`) genel `ROC-AUC` `0,8860 → 0,6363`'e, `Gray` ise **`1,0000 → 0,5905`**'e çökmüştür. Bu durum EXP4 `Full RF`'nin veri setindeki "RAW `Gray`'de `R == G == B` iken stego'da 3 kanala bağımsız gömme yapılması" kestirme izine ağır biçimde dayandığını **kanıtlamıştır**.
- **EXP3-v3 (`Gray LSB` hataları):** `EXP3-v3` ise `R == G == B` kestirmesinin bulunmadığı `FC_full_color`'da `%100,00` alırken, **`Gray`** grubunda hata yapmıştır: `Max` **`117` FN** (`Gray LSB`: `65` FN / `%54,86` recall, `Gray PVD`: `49` FN), `Norm-LSE` **`37` FN** (`Gray LSB`: `28` FN / `%80,56` recall, `Gray PVD`: `9` FN). Buna karşın `Gray` `ROC-AUC` değerleri yüksek kalmıştır (`Max`: `0,9913`, `Norm-LSE`: `0,9655`), yani sorun sıralama yokluğundan ziyade `0.50` eşiğindeki olasılık kalibrasyonu/marj darlığındadır.

### C. `BCC_pokemon` ve `BPCS` Ortak Zayıf Halka
- **EXP4:** `Ablation RF`'de `BCC_pokemon BPCS` `AUC = 0,5249` (`BAcc = 0,5104`), `Full RF`'de bile `AUC = 0,5835` (`BAcc = 0,5451`) ile en düşük performanslı hücrelerdendir.
- **EXP3-v3:**
  - `EXP3-B (Norm-LSE)` toplam `98` FN hatasının **`52`'sini (`%53,1`) `BCC_pokemon BPCS`** (`STEGO_R = 0,6389`, `AUC = 0,9070`) üzerinde yapmıştır; buna karşılık aynı model `BCC_pokemon LSB` ve `PVD`'de `%100,00` (`144/144`) yakalamıştır.
  - `EXP3-A (Max)` ise `BCC_pokemon BPCS`'de `%93,06` (`10` FN) yakalamasına rağmen `BCC_pokemon RAW`'da **`11` False Positive** (`RAW_R = 0,6944`) vermiştir.
  - **Ortak Mekanizma:** `BPCS` Pokemon sprite'larında yalnızca dokulu/karmaşık az sayıda yamayı (`~%1,2–1,4` toplam piksel) değiştirir; `TLU(T=3)` bu dokulu kenarlarda yüksek genlikli farkları kırpar ve `Norm-LSE` (`ln(16)` ortalaması) az sayıdaki aktif yamanın skorunu seyreltir. `Max` ise tek aktif yamayı yakalar ama RAW sprite kenar gürültüsünde FP üretir.

### D. Payload Hassasiyeti (`2_Structured_Binary`)
- Hem EXP3-v3 (`Max` `STEGO_R = 0,8542`, `Norm-LSE` `0,8843`) hem EXP4 (`01_full_rf_balanced` `AUC = 0,8715`, `03_full_knn_balanced_paired` `0,6176`) genelinde **`2_Structured_Binary`** tutarlı biçimde en düşük yakalama/ayrım skorunu vermiştir.

---

## 4. Veri Setine Özgü Kestirme Öğrenme (Shortcut) Riskleri ve Eksik Veriler

1. **Kanıtlanmış Kestirme (`EXP4`):** `EXP4 Full RF` başarısının büyük kısmı evrensel steganalizden ziyade `Gray` (`R==G==B`) ve `SSC_android_icon` ikonlarındaki kanal-arası farklara dayanmaktadır.
2. **EXP3-v3 İçin Açık Risk ve Eksik Veri:**
   - `SRMStegNet` `groups=3` SRM + `Conv1x1(90→32)` kullandığı için kanal-arası farklara erişebilir; ancak `FC_full_color = %100` ve `Gray LSB FN` bulguları modelin yalnızca `R==G==B` kuralına dayanmadığını göstermektedir. Yine de **EXP3-v3 için kanal-paylaşımlı (`groups=1`) veya gri-tonlamalı bir ablasyon deneyi henüz yapılmadığından** kanal-arası kestirme katkısının kesin oranı **doğrulanamamıştır (eksik veri)**.
   - Diğer eksik veriler: EXP3-v3 henüz tam `671` train `raw_id` (`8.723` bag) üzerinde eğitilmemiştir; ayrıca `test` kümesi (`1.872` görüntü) protokol gereği kapalıdır.

---

## 5. Bir Sonraki Deney İçin Bilimsel Gerekçeli Öneri

1. **Tam Eğitim (`EXP3-v4` — `671` train `raw_id` / `8.723` bag):** `EXP3-B (Norm-LSE)` `100` aileyle dahi görülmemiş `1.768` validation görüntüsünde `AUC = 0,9821`, `BAcc = 0,9421` yakaladığı için `batch_size=4, gradient_accumulation_steps=4` düzeniyle tam eğitim kümesine geçmek bilimsel olarak öncelikli adımdır (model seçimi için sabit `8` aile yerine tam `1.872` validation kümesi veya ayrı bir doğrulama dilimi kullanılmalıdır).
2. **Kontrollü Kanal-Paylaşımlı Ablasyon (`groups=1` / Ortak Kanal SRM):** `EXP3` başarısında kanal-arası kestirme katkısını net ayırmak için `groups=3` yerine tek kanallı/kanal-paylaşımlı SRM girişiyle paralel bir kontrol koşusu yapılmalıdır.
3. **`BCC_pokemon BPCS` ve `Gray LSB` Odaklı İyileştirme:** `Norm-LSE`'nin seyrek `BPCS` sinyallerini seyreltmesini (`52` FN) ve `Max`'ın `BCC RAW` FP sorununu (`11` FP) dengelemek amacıyla sıcaklık parametreli `Norm-LSE` (`tau < 1.0`, ör. `0.5`) veya `Top-k` (`k=2` / `3`) ile `train_pooling` denemesi ve `Gray LSB` marj kalibrasyonu önerilir.
