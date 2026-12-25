# EXP3-V3 DENETİM RAPORU (`EXP3_V3_DENETIM_RAPORU.md`)

**Tarih:** 17 Aralık 2026  
**Kapsam:** EXP3-v3 (`train_exp3_srm_mil_v3.py`, `model_srm_stegnet.py`, `srm_filters.py`, `dataset_mil_v2.py`), EXP4 (`EXP4_RF_KNN_RAPORU.md`, `outputs/`) ve `yeni_paket_manifest_train_val.csv` üzerinde salt okunur denetim.  
**Sınır Kontrolleri:** Yeni eğitim başlatılmadı, `test` kümesine erişilmedi, mevcut kod/sonuçlar değiştirilmedi, dosya silinmedi/taşınmadı.

---

## 0. Kritik Erişim ve Doğrulama Notu (`outputs_exp3_v3_*`)

- **Yerel Disk Durumu:** `outputs_exp3_v3_max/` ve `outputs_exp3_v3_norm_lse/` klasörleri (`metrics.json`, `history.csv`, `pooling_history.csv`, `val_predictions.csv`, `best_model.pt`) bu yerel Windows çalışma alanında **bulunmamaktadır** (Google Drive üzerinde üretilmiş olup yerel diske indirilmemiştir).
- **Doğrulama Sonucu:** Kullanıcı tarafından bildirilen EXP3-A (`Max`) ve EXP3-B (`Norm-LSE`) metrikleri kendi içlerinde aritmetik olarak tutarlıdır (ör. `Max`: `8/8` RAW + `90/96` STEGO → `Acc = 98/104 = 0,9423`, `BAcc = 0,9688`, `Macro F1 = 0,8475`; `Norm-LSE`: `8/8` RAW + `91/96` STEGO → `Acc = 99/104 = 0,9519`, `BAcc = 0,9740`, `Macro F1 = 0,8676`). Ancak **gerçek `metrics.json`, `history.csv`, `pooling_history.csv` ve `val_predictions.csv` dosyaları yerel ortamda okunamadığı için bu sayısal çıktılar ve `5` `BCC_pokemon` BPCS hata satırı yerel dosyalardan doğrudan doğrulanamamıştır (`WARNING`).**

---

## 1. Denetim Özeti Tablosu

| # | Denetim Konusu | Durum | Özet Gerekçe ve Dayanak |
| :-: | :--- | :---: | :--- |
| **1** | Train/Val `raw_id` ve `family_id` sızıntısı | **PASS** | `train` (`100` `raw_id`/`family_id`) ve `val` (`8` `raw_id`/`family_id`) arasında `0` kesişim (`train_exp3_srm_mil_v3.py` L132–137). |
| **2** | RAW + 12 STEGO aynı split bütünlüğü | **PASS** | Her `raw_id` için `13` dosya eksiksiz aynı split'te (`train: 1.300`, `val: 104`, `!=13` sayısı `0`; `L93`). |
| **3** | Validation kümesinin model/pooling seçiminde kullanımı | **WARNING** | Her koşuda `10` kez (`EXP3-A` + `EXP3-B` = `20` geçiş) aynı `8` `raw_id` üzerinde değerlendirme; önceki smoke/v2 koşularıyla birlikte küçük `8`-ailelik val kümesine aşırı uyum riski. |
| **4** | Max ve Norm-LSE karşılaştırmasının adilliği | **PASS / WARNING** | Aynı başlangıç ağırlıkları (`set_seed(42)`), aynı `800`-bag sampler sırası, aynı `lr=5e-4` ve `10` epoch (**PASS**); ancak fark (`90/96` vs `91/96`) tek bir görüntüye dayanıyor ve `Norm-LSE` son epoch'ta (`10`) seçilmiş (**WARNING**). |
| **5** | Shortcut özellikleri riski (kanal eşitliği, kaynak, boyut) | **WARNING** | `K` boyutu RAW=STEGO eşleştiği için doğrudan etiket sızıntısı yapmaz; ancak `groups=3` SRM + `Conv1x1(90→32)` yapısı `Gray` (`eqRGB=1,000`) ve `SSC` (`chg_pix% = %5–40`) kanal-arası farklarını doğrudan sömürebilir. |
| **6** | `BCC_pokemon` (`375`, `381`) BPCS hata analizi | **DOĞRULANDI (Piksel/SRM) / KISMI (CSV)** | `375` ve `381`'de `BPCS` en düşük değişim oranına (`%1,36` / `%1,21`) ve `TLU(T=3)` sonrası `LSB` düzeyinde zayıf kalıntıya (`0,0154` / `0,0141`) sahip; `val_predictions.csv` yerel olmadığı için `5` hatalı payload doğrudan okunamadı. |
| **7** | EXP4 RF kanal bağımlılığı ile EXP3-v3 ilişkisi | **DOĞRULANDI** | EXP4 `Full` RF'nin ilk 9 özelliği `xc_*` kanal-arası özellikleridir (`0,8860 → 0,6363` ablasyon düşüşü); `BPCS + BCC_pokemon` EXP4 ablasyonda da en zor hücredir (`AUC = 0,5249`). |
| **8** | EXP3 vs EXP4 validation kümesi karşılaştırma sınırlaması | **WARNING** | EXP4 `144` `raw_id` (`1.872` görüntü), EXP3-v3 ise yalnızca `8` `raw_id` (`104` görüntü — `18×` küçük) üzerinde ölçülmüştür; doğrudan performans kıyaslaması yanıltıcı olur. |

---

## 2. Madde Bazında Ayrıntılı Bulgular

### 1. Train ve Validation Ayrımında `raw_id` ve `family_id` Sızıntısı — **PASS**
- **Kod Kanıtı:** [`select_exp3_v3_subsets`](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp3_srm_mil/train_exp3_srm_mil_v3.py#L117-L150) yalnızca `yeni_paket_manifest_train_val.csv` dosyasını yükleyen [`load_train_val_manifest`](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp2_mil_raw_vs_stego/dataset_mil_v2.py#L99-L190) fonksiyonunu çağırır (`split_manifest` adı veya `test` satırı `AssertionError` ile engellenir) ve `L136–L137` satırlarında `tr_rids & va_rids == 0` ile `tr_fams & va_fams == 0` kontrolünü zorlar.
- **Doğrudan Ölçüm:** `train` kümesinde `100` benzersiz `raw_id` ve `100` benzersiz `family_id`, `validation` kümesinde `8` benzersiz `raw_id` (`55, 85, 375, 381, 494, 595, 850, 958`) ve `8` benzersiz `family_id` vardır; kesişim **`0`**'dır.

### 2. RAW + 12 STEGO Varyantlarının Aynı Split'te Tutulması — **PASS**
- **Kod Kanıtı:** [`select_domain_balanced_subset`](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp3_srm_mil/train_exp3_srm_mil_v3.py#L75-L95) (`L91–L94`) her seçilen `raw_id` için `assert len(items) == 13` koşulunu denetler.
- **Doğrudan Ölçüm:** Hem `train` (`1.300` bag = `100 × 13`) hem `validation` (`104` bag = `8 × 13`) içinde eksik/parçalı aile sayısı **`0`**'dır.

### 3. Validation Örneklerinin Model ve Pooling Seçiminde Kullanımı — **WARNING**
- **Kod Kanıtı:** `train_exp3_srm_mil_v3.py` (`L431–L592`) her `10` epoch'un sonunda `evaluate_all_poolings` (`L507–L509`) çağırıp `selection_score = 0.5 * balanced_accuracy + 0.5 * roc_auc` (`L202`, `L569`) üzerinden `best_model.pt` seçmektedir.
- **Risk:** `EXP3-A` ve `EXP3-B` boyunca bu **`8` validation ailesi (`104` görüntü)** toplam `20` kez checkpoint/epoch değerlendirmesinde kullanılmıştır (önceki 5-epoch dengeli smoke ve 2-epoch v2 koşularıyla `27` değerlendirme). `8` RAW örnekli bir kümede `best_epoch` seçimi doğrulama gürültüsüne aşırı uyum (*validation overfitting*) riski taşır.

### 4. `Max` ve `Norm-LSE` Karşılaştırmasının Adilliği — **PASS (Koşullar) / WARNING (İstatistiksel Fark)**
- **Adil Tasarım (`L368–L417`):** Her iki koşu bağımsız model başlatır (`set_seed(42)`), aynı `800`-bag `WeightedRandomSampler(generator=seed=42)` çekim sırasını ve aynı `batch_size=4, accum=4, lr=5e-4, grad_clip=1.0, 10 epoch` ayarlarını paylaşır.
- **Sınırlama:** Bildirilen sonuçlarda `EXP3-A` (`90/96` STEGO, `AUC=0,9818`) ile `EXP3-B` (`91/96` STEGO, `AUC=0,9727`) arasındaki fark yalnızca **`1` tek görüntüdür**; ayrıca `EXP3-B`'nin en iyi epoch'u son epoch (`10`) olduğundan eğitimin doygunluğa ulaşıp ulaşmadığı `10` epoch ile sınırlıdır.

### 5. Shortcut Özellikleri Riski (Kaynak, Kanal Eşitliği, Payload, Boyut) — **WARNING**
- **Görüntü boyutu / bag uzunluğu (`K`):** Her `raw_id`'nin `1` RAW ve `12` STEGO görüntüsü aynı çözünürlüğe ve aynı `K` değerine sahip olduğu için `K` tek başına RAW/STEGO ayırıcı değildir (`SSC: K=1,4`, `BCC/Gray: K=16`, `FC: K=70`).
- **Kanal Eşitliği (`R == G == B`) ve `groups=3` SRM Shortcut Riski:**
  - [`SRMFilterBank`](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp3_srm_mil/srm_filters.py#L98-L124) (`groups=3`) R, G ve B kanallarının kalıntılarını ayrı tutup [`model_srm_stegnet.py`](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp3_srm_mil/model_srm_stegnet.py#L56-L62) `Conv1x1(90 → 32)` katmanına verir.
  - Doğrudan ölçülen validation ailelerinde:
    - **`Gray` (`494, 595`) ve `SSC_android_icon` (`85`)** RAW görsellerinde **`eqRGB = 1,000`** (`R == G == B`) iken stego gömme 3 kanala bağımsız yapıldığı için `srm(R) - srm(G)` sıfırdan sapar; `Conv1x1(90 → 32)` bunu doğrudan kanal farkı kestirmesi olarak öğrenebilir.
    - **`SSC_android_icon` (`rid=55`)** `chg_pix% = %11,53–40,70` ve `mean|SRM_TLU_diff| = 0,1769–0,3215` ile doğal görsellerden **`10–60×` daha yüksek** sinyal verir.
    - **`FC_full_color` (`850, 958`)** ise `eqRGB = 0,191–0,240`, `chg_pix% = %0,24–0,65` ve `mean|SRM_TLU_diff| = 0,0043–0,0091` ile en düşük kalıntı yoğunluğuna sahiptir. *(Yerel `val_predictions.csv` bulunmadığından EXP3-v3'ün `FC_full_color` doğruluk oranı doğrulanamamıştır.)*

### 6. `BCC_pokemon` (`raw_id = 375` ve `381`) BPCS Hata Analizi
Doğrudan piksel ve `SRM + TLU(T=3)` ölçümleri:

| `raw_id` (`BCC_pokemon`) | Yöntem | `eqRGB` (RAW) | Değişen Piksel % (`max_patch`) | `mean\|pix_diff\|` | `mean\|SRM_TLU_diff\|` |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`375`** (`256×256, K=16`) | `LSB` | `0,593` | `%2,40` (`%9,97`) | `0,0134` | `0,01449` |
| **`375`** (`256×256, K=16`) | `PVD` | `0,593` | `%1,37` (`%5,89`) | `0,0198` | **`0,03428`** |
| **`375`** (`256×256, K=16`) | **`BPCS`** | `0,593` | **`%1,36`** (`%11,47`) | `0,0383` | **`0,01544`** |
| **`381`** (`256×256, K=16`) | `LSB` | `0,515` | `%2,32` (`%9,51`) | `0,0130` | `0,01566` |
| **`381`** (`256×256, K=16`) | `PVD` | `0,515` | `%1,33` (`%5,95`) | `0,0216` | **`0,03070`** |
| **`381`** (`256×256, K=16`) | **`BPCS`** | `0,515` | **`%1,21`** (`%14,73`) | `0,0486` | **`0,01412`** |

- **Olası Teknik Nedenler:**
  1. **TLU(`T=3.0`) Kırpması:** `BPCS` piksel farkı (`0,038–0,049`) `LSB`'den `~3×` büyük olsa da gömme yalnızca yüksek karmaşıklıklı/dokulu kenar bölgelerine yapıldığı için `TLU(T=3)` bu bölgelerdeki güçlü kenar kalıntılarını kırpar ve `mean|SRM_TLU_diff|` değerini `PVD`'nin (`0,031–0,034`) yarısından aza (`0,014–0,015`) düşürür.
  2. **Seyrek Yama Dağılımı (`K=16`):** `BPCS` tüm görselde yalnızca `%1,21–1,36` pikseli değiştirirken en yoğun yamada `%11,5–14,7`'ye çıkar; düz beyaz/tek-renkli sprite arka planına gömme yapılmaz, bu da `Norm-LSE` altında seyrelme riski doğurur.
  3. *(Doğrulanamayan nokta: `5` hatanın hangi payload türlerine denk geldiği yerel `val_predictions.csv` olmadığı için doğrulanamamıştır.)*

### 7. EXP4 RF Kanal Bağımlılığı ile EXP3-v3 İlişkisi
- [EXP4_RF_KNN_RAPORU.md](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/EXP4_RF_KNN_RAPORU.md) raporuna göre `01_full_rf_balanced` (`ROC-AUC = 0,8860`) ilk 9 en önemli özelliğinin tamamını `cross_channel` (`xc_*`) özelliklerinden almış; bunlar çıkarıldığında (`04_ablation_rf_balanced`) genel AUC `0,6363`'e düşmüş ve **`BCC_pokemon` + `BPCS` (`AUC = 0,5249`)** en zor alt grup olmuştur.
- **İlişki:** `SRMStegNet` de (`groups=3` → `Conv1x1`) kanal-arası farkları öğrenebilmekte, ancak konvolüsyonel uzamsal katmanlarıyla `LSB` ve `PVD` artıklarını EXP4'ün global özet istatistiklerinden daha güçlü yakalamaktadır. Buna rağmen her iki yaklaşımda da **ortak başarısızlık odağı `BCC_pokemon` + `BPCS`** olmuştur.

### 8. EXP3 vs EXP4 Validation Kümeleri Karşılaştırma Sınırlaması — **WARNING**
- `EXP4` tüm doğrulama kümesinde (**`144` `raw_id` = `1.872` görüntü**, domain başına `36` `raw_id`), `EXP3-v3` ise yalnızca **`8` `raw_id` = `104` görüntü** (domain başına `2` `raw_id`) üzerinde ölçülmüştür.
- `104` görüntüde tek bir örnek `%0,96` doğruluk ve tek bir `RAW` `%12,5` `RAW Recall` ağırlığına sahip olduğundan, iki deneyin ham skorları istatistiksel olarak doğrudan kıyaslanamaz.

---

## 3. Henüz Cevaplanamayan Sorular ve Sonraki Deneyler İçin Öneriler

1. **Doğrulama Boşluğunun Kapatılması:** Colab Drive'daki `outputs_exp3_v3_max/` ve `outputs_exp3_v3_norm_lse/` dosyalarını (`metrics.json`, `history.csv`, `pooling_history.csv`, `val_predictions.csv`) yerel workspace'e indirerek bildirilen metriklerin ve `5` `BPCS` hata satırının dosya üzerinden kesin doğrulanması.
2. **Tam `144`-Ailelik Validation Değerlendirmesi (`test`'e dokunmadan):** Mevcut eğitilmiş `EXP3-A` ve `EXP3-B` `best_model.pt` ağırlıklarının, `EXP4` ile birebir aynı **`1.872` görüntülük tam validation kümesi** üzerinde yalnızca ileri geçişle (`torch.inference_mode()`) değerlendirilmesi.
3. **Kanal-Arası Shortcut Ablasyonu:** `SRMStegNet` girişinde `groups=3` yerine **ortak/kanal-paylaşımlı SRM** veya `Gray` grubunun çıkarıldığı/kanal-karıştırılmış bir ablasyon koşusuyla modelin `xc_*` kestirme yoluna ne kadar dayandığının ölçülmesi.
4. **Tam Veri Setinde (`671` train `raw_id`) Eğitim:** `batch_size=4, gradient_accumulation_steps=4` yapısının T4'te bellek-güvenli çalıştığı doğrulandıktan sonra tüm `train` (`8.723` bag) + tam `validation` (`1.872` bag) üzerinde tam eğitim koşusunun planlanması.
