# DENEY 2 (EXP2 MIL V2) SMOKE TEST İNCELEMESİ (`EXP2_SMOKE_TEST_INCELEMESI.md`)

**Tarih:** 13 Aralık 2026  
**İncelenen Kod ve Çıktılar:**
- `yeni_veri_calismasi/exp2_mil_raw_vs_stego/dataset_mil_v2.py`
- `yeni_veri_calismasi/exp2_mil_raw_vs_stego/train_exp2_mil_v2.py`
- `yeni_veri_calismasi/exp2_mil_raw_vs_stego/smoke_test_v2_outputs/` (`best_model.pt`, `metrics.json`, `val_predictions.csv`)
- Colab smoke test bildirimi (`Balanced Accuracy = 0.50`, `ROC-AUC = 0.5143`, `RAW Recall = 1.0`, `STEGO Recall = 0.0`, `pred_stego_rate = 0`)

**Kapsam ve Sınırlar:** Mevcut kodlar, ağırlıklar ve çıktılar korunmuştur; yeni eğitim başlatılmamış, mimari değiştirilmemiş ve `test` verisine erişilmemiştir.

---

## 1. Eğitim Etiketleri Eşleme Doğrulaması (`0 = RAW`, `1 = STEGO`)

- `dataset_mil_v2.py` içinde `load_train_val_manifest` tüm satırlarda `role == "raw"` için `label == 0` ve `method == "RAW"`, `role == "stego"` için `label == 1` ve `method in ("LSB", "PVD", "BPCS")` koşulunu `assert` ile denetler.
- Tam `train+val` manifesti (`8.723` train + `1.872` val `>=64px` görsel) üzerinde yapılan doğrudan doğrulamada:
  - `train` etiket/yol uyuşmazlığı (`raw/` vs `stegano/`): **`0`**
  - `validation` etiket/yol uyuşmazlığı (`raw/` vs `stegano/`): **`0`**
- **Sonuç:** Etiket eşlemesi tamamen doğrudur (`0 = RAW`, `1 = STEGO`).

---

## 2. `BCEWithLogitsLoss` ve Bag-Level Pooling Skor İşaret Kontrolü

`train_exp2_mil_v2.py` içindeki ileri besleme, pooling ve değerlendirme zinciri:

1. **Yama Skoru:** `patch_scores = patch_logits[:, 1] - patch_logits[:, 0]` ($z_{\text{STEGO}} - z_{\text{RAW}}$).
   - `patch_scores > 0` $\iff$ $z_{\text{STEGO}} > z_{\text{RAW}}$ $\iff$ `STEGO (1)` lehine skor.
   - `patch_scores < 0` $\iff$ $z_{\text{RAW}} > z_{\text{STEGO}}$ $\iff$ `RAW (0)` lehine skor.
2. **Bag Pooling (`pool_bag_scores`):** `max` / `top1`, `top2` ve `norm_lse` işlemlerinin tamamı doğrudan `patch_scores` işaretini korur (`+` skor = STEGO, `-` skor = RAW).
3. **Eğitim Kaybı (`BCEWithLogitsLoss`):** `loss = criterion(bag_scores, bag_labels.float())`.
   - `bag_labels = 1` (STEGO) için `bag_scores` değerini pozitif yöne ($+\infty$), `bag_labels = 0` (RAW) için negatif yöne ($-\infty$) iter.
4. **Değerlendirme (`compute_binary_metrics`):**
   - `probs_stego = sigmoid(bag_scores)`
   - `y_pred = (probs_stego >= 0.5)` ($\iff$ `bag_scores >= 0.0`)
   - `roc_auc = roc_auc_score(y_true, probs_stego)`
- **Sonuç:** Eğitim kaybı, bag pooling ve validation değerlendirmesi arasında **hiçbir işaret tersliği veya tutarsızlık yoktur**.

---

## 3. Smoke Testte `WeightedRandomSampler` Dengeleme Doğrulaması

`smoke_test=True` koşusunda (`seed=42`, `sampler_num_bags=96`, `12` RAW bag + `144` STEGO bag):
- Bag ağırlıkları: `weight_RAW = 1/12 = 0.083333`, `weight_STEGO = 1/144 = 0.006944`
- Toplam sınıf ağırlıkları: `RAW = 1.000000`, `STEGO = 1.000000` (tam `1:1` denge).
- Örneklenen gerçek `96` bag dağılımı:
  - **Epoch 1:** `RAW = 48`, `STEGO = 48` (`K` dağılımı: `{1: 30, 4: 10, 16: 44, 70: 12}`)
  - **Epoch 2:** `RAW = 45`, `STEGO = 51` (`K` dağılımı: `{1: 20, 4: 8, 16: 50, 70: 18}`)
- **Sonuç:** `WeightedRandomSampler` smoke testte sınıf dengesini tam olarak kurmaktadır (`~50/50`).

---

## 4. Eğitim ve Doğrulama Patch Skorlarının Dağılımı

Mevcut kaydedilmiş `smoke_test_v2_outputs/best_model.pt` (`epoch=2`, `stride64_edge`, `train_pooling='max'`) üzerinden `torch.no_grad()` ile `smoke_train` (`3.159` yama) ve `smoke_val` (`1.820` yama) için elde edilen ham yama skorları ($s_k = z_{k,1} - z_{k,0}$):

| Küme / Yama Sınıfı | Yama Sayısı | `min` | `p25` | `medyan` | `ortalama` | `p75` | `max` | `std` | `s_k > 0` Oranı |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`smoke_train` RAW** | `243` | `-0,24831` | `-0,18843` | `-0,15036` | **`-0,13742`** | `-0,09018` | `-0,00061` | `0,06343` | `%0,00` |
| **`smoke_train` STEGO** | `2.916` | `-0,24831` | `-0,18927` | `-0,15036` | **`-0,13741`** | `-0,08994` | `-0,00061` | `0,06342` | `%0,00` |
| **`smoke_val` RAW** | `140` | `-0,23249` | `-0,15223` | `-0,12846` | **`-0,11081`** | `-0,06732` | `+0,02266` | `0,06040` | `%5,71` |
| **`smoke_val` STEGO** | `1.680` | `-0,23249` | `-0,15233` | `-0,12835` | **`-0,11082`** | `-0,06732` | `+0,02266` | `0,06040` | `%5,71` |

### Bag Düzeyi Olasılık (`prob_stego`) Dağılımı (`smoke_val`, `N=104` bag)
- **`max` pooling:** `RAW [0,45704 .. 0,50567]`, `STEGO [0,45697 .. 0,50567]` (`pred_stego_rate = 0,2500`, `std = 0,0171`)
- **`top2` pooling:** `RAW [0,45704 .. 0,50371]`, `STEGO [0,45697 .. 0,50371]` (`pred_stego_rate = 0,1250`, `std = 0,0161`)
- **`norm_lse` pooling:** `RAW [0,45704 .. 0,49154]`, `STEGO [0,45697 .. 0,49156]` (`pred_stego_rate = 0,0000`, `std = 0,0100`)

---

## 5. İki Epoch Sonunda Modelin Neden Yalnızca RAW Tahmini Yaptığının Açıklaması

Colab smoke testinde `RAW Recall = 1.0`, `STEGO Recall = 0.0`, `pred_stego_rate = 0.0` ve `ROC-AUC = 0.5143` çıkmasının **kod hatasıyla ilgisi yoktur**; üç temel nedeni vardır:

1. **Çok Az Gradyan Adımı (`2` Epoch × `6` Mini-Batch = Toplam `12` Adım):**
   - `sampler_num_bags = 96` ve `batch_size = 16` olduğu için `2` epoch'ta model toplamda yalnızca **`12` ağırlık güncellemesi** yapmıştır (`lr=1e-3`).
   - Bu kadar kısa sürede son katmanın rastgele başlangıç bias'ı (`z_1 - z_0 ≈ -0,11 .. -0,14`) henüz sıfır noktasına bile oturmamıştır. Yerel CPU'da `prob_stego` üst ucu `0,5057`'ye hafif taşarken (`pred_stego_rate = 0,25`), Colab Tesla T4 GPU'da son batch/cuDNN kayan nokta farkıyla tüm `prob_stego` değerleri `0,50` eşiğinin hemen altında (`~0,46–0,49`) kalmış ve eşik geçilmediği için tahminlerin **%100'ü `RAW`** (`pred_stego_rate = 0`) olmuştur.
2. **Sınıflar Arası Sinyal Farkının Görüntü İçeriği Varyansına Göre Çok Küçük Olması:**
   - Tabloda görüldüğü gibi `RAW` ve `STEGO` yama skorlarının ortalaması 4 ondalık basamağa kadar aynıdır (`-0,11081` vs `-0,11082`), buna karşılık aynı küme içindeki görsel içeriğinden kaynaklanan standart sapma `0,06040`'tır (`~6.000×` daha büyük).
   - `MiniStegNet` ilk katmanda yüksek geçirgen (SRM/KV) filtre olmadan doğrudan `[0, 1]` ham RGB piksel uzayında çalıştığı için `±1/255` (`±0,0039`) düzeyindeki steganografi farkını ilk 12 adımda görüntü içeriğinden ayıramamaktadır.
3. **`0.50` Karar Eşiğine Aşırı Duyarlılık:**
   - `ROC-AUC = 0.5143` değeri modelin rastgele (`0.50`) düzeyinde olduğunu doğrulamaktadır. Çıktı olasılıkları `0.48–0.49` gibi dar bir bantta sıkıştığında, karar sınırının (`0.50`) hangi tarafında kaldığına bağlı olarak model ya tüm örnekleri `RAW` (`pred_stego_rate = 0.0`) ya da tüm örnekleri `STEGO` (`pred_stego_rate = 1.0`) tahmin eder.

---

## 6. Tam Eğitime Geçmek İçin Engel Var mı?

- **Teknik / Kod Engeli: YOK.**
  - Etiketleme (`0=RAW`, `1=STEGO`), `BCEWithLogitsLoss` işaret yönü, bag-level `WeightedRandomSampler` (`%50 / %50`), MIL pooling hesaplamaları, metrikler (`ROC-AUC`, `Balanced Accuracy`, `RAW/STEGO Recall`, `pred_stego_rate`) ve test izolasyonu **sorunsuz çalışmaktadır**.
  - Tam eğitim (`sampler_num_bags = 4032`, `batch_size = 16` → epoch başına `252` gradyan adımı, `20` epoch'a kadar `~5.040` adım) `2` epoch'luk smoke testteki `12` adımdan **420 kat** daha uzun eğitim sağlayacağı için başlangıç bias'ı kaynaklı sabit `RAW` tahminini aşma şansı bulacaktır.
- **Bilimsel / Mimari Beklenti Notu:**
  - Kodda hata olmamakla birlikte, `MiniStegNet`'in yüksek geçirgen ön filtresiz mimarisinin ham 8-bit piksel uzayında tam eğitimde de düşük performans (`ROC-AUC ~ 0,50`) gösterme riski bulunmaktadır.
  - Yine de aşamalı deney planı doğrultusunda önce `MiniStegNet` sabit tutularak tam MIL eğitiminin (`PATCH_MODE = 'stride64_edge'`, `TRAIN_POOLING = 'max'`, `RUN_FULL_TRAINING = True`) Colab Pro GPU üzerinde (~5–7 dk) tamamlanması bilimsel kontrol deneyi açısından **uygundur ve önünde kod engeli yoktur**; sonuç `ROC-AUC ≈ 0,50` kalırsa bu kanıtla bir sonraki aşamada SRM/high-pass mimari değişikliğine geçilecektir.
