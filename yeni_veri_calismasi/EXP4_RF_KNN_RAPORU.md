# EXP4 – YENİ MENDELEY VERİ SETİNDE RANDOM FOREST VE KNN KARŞILAŞTIRMA RAPORU (`EXP4_RF_KNN_RAPORU.md`)

**Tarih:** 14 Aralık 2026  
**Çalışma Klasörü:** `yeni_veri_calismasi/exp4_rf_knn_steganalysis/`  
**Çıktı Klasörü:** `yeni_veri_calismasi/exp4_rf_knn_steganalysis/outputs/`  
**Önceki Çıktılar & İzolasyon:** `yeni_paket_manifest_train_val.csv` (`8.736` eğitim + `1.872` doğrulama = `10.608` görüntü) kullanılmıştır. `test` kümesine (`1.872` görüntü) **kesinlikle erişilmemiştir** (`test_accessed = false`). EXP1, EXP2, EXP3 ve H1–H3 dosyaları değiştirilmemiştir.

---

## 1. Yerel Sistem Kapasitesi ve Çalıştırma Doğrulaması

Eğitim öncesinde yapılan yerel donanım ve cache kontrolü:

| Ölçüt | Doğrulanan Değer | Değerlendirme |
| :--- | :--- | :--- |
| **İşletim Sistemi / CPU** | `Windows 11 (AMD64)`, `Intel64 Family 6 Model 140`, **`8` mantıksal CPU** | Yeterli |
| **Fiziksel RAM** | Toplam **`15,75 GB`**, kullanılabilir **`3,93 GB`** (`%75` yük) | Kontrollü çalışma için yeterli |
| **Disk Alanı (`C:`)** | **`438,60 GB`** boş | Yeterli |
| **Cache Boyutları** | `features_train.npz`: `3,83 MB` (`(8736, 135)` `float32` = `4,50 MB`), `features_val.npz`: `0,82 MB` (`(1872, 135)` `float32` = `0,96 MB`) | RAM üzerinde çok hafif |
| **KNN Bellek / Hız Ölçümü** | Tek fold (`working_memory=256 MB`, `n_jobs=4`): `0,07–0,38` sn, izlenen tepe bellek `~8,26 MB` | Yerelde sorunsuz |
| **Paralel Arka Uç Notu** | İlk denemede (`task-394`) `loky` alt-süreç başlatımı Windows sandbox içinde yanıt vermediğinden `joblib.parallel_backend("threading", n_jobs=4)` ile çalıştırıldı (`300` ağaç RF tek eğitim: `9,09` sn). Tüm `6` deneyde **`0` hata / `0` uyarı** (`run_warnings_errors.log`). | Tamamlandı |

---

## 2. Altı Deneyin Ana Karşılaştırma Tablosu (`validation`, N = `1.872`: `144` RAW + `1.728` STEGO)

Her deney için hem varsayılan **`0.50` olasılık eşiği** hem de yalnızca `train` verisi üzerinde `StratifiedGroupKFold(n_splits=5, groups=family_id)` OOF tahminleriyle belirlenen **kalibreli karar eşiği (`thr_oof`)** ayrı ayrı raporlanmıştır (validation kümesine bakılarak eşik seçilmemiştir).

| Deney (`exp_id`) | Özellik (`D`) | Model / Eğitim (`N_tr`) | Seçilen En İyi Hiperparametreler | Süre (sn) | **ROC-AUC** | Eşik | Acc | **BAcc** | Macro P | Macro R | **Macro F1** | RAW Recall | STEGO Recall | `pred_STEGO%` | CM (`[TN, FP; FN, TP]`) |
| :--- | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`01_full_rf_balanced`** | `full` (`135`) | RF Balanced (`8.736`) | `n_est=500, depth=None, leaf=2, max_feat=0.3, cw=balanced` | `436,85` | **`0,8860`** | `0.50` | `0,9541` | `0,7078` | `0,9607` | `0,7078` | **`0,7791`** | `0,4167` | `0,9988` | `%96,69` | `[60, 84; 2, 1726]` |
| | | | | | | `0.79` (OOF) | `0,7618` | **`0,7786`** | `0,5973` | `0,7786` | `0,5974` | **`0,7986`** | `0,7587` | `%71,58` | `[115, 29; 417, 1311]` |
| **`02_full_knn_natural`** | `full` (`135`) | KNN Natural (`8.736`) | `k=11, weights=distance, metric=manhattan` | `49,40` | `0,6899` | `0.50` | `0,9231` | `0,5000` | `0,4615` | `0,5000` | `0,4800` | `0,0000` | `1,0000` | `%100,00` | `[0, 144; 0, 1728]` |
| | | | | | | `0.91` (OOF) | `0,5198` | `0,6157` | `0,5329` | `0,6157` | `0,4241` | `0,7292` | `0,5023` | `%48,45` | `[105, 39; 860, 868]` |
| **`03_full_knn_balanced_paired`** | `full` (`135`) | KNN Paired `1:1` (`1.344`) | `k=11, weights=distance, metric=manhattan` | `4,23` | `0,6775` | `0.50` | `0,5443` | `0,6068` | `0,5304` | `0,6068` | `0,4352` | `0,6806` | `0,5330` | `%51,66` | `[98, 46; 807, 921]` |
| | | | | | | `0.46` (OOF) | `0,6768` | `0,6308` | `0,5417` | `0,6308` | `0,5059` | `0,5764` | `0,6852` | `%66,51` | `[83, 61; 544, 1184]` |
| **`04_ablation_rf_balanced`** | `ablation` (`126`) | RF Balanced (`8.736`) | `n_est=500, depth=None, leaf=2, max_feat=0.3, cw=balanced` | `467,62` | **`0,6363`** | `0.50` | `0,9231` | `0,5000` | `0,4615` | `0,5000` | `0,4800` | `0,0000` | `1,0000` | `%100,00` | `[0, 144; 0, 1728]` |
| | | | | | | `0.81` (OOF) | `0,5561` | **`0,5909`** | `0,5259` | `0,5909` | `0,4377` | `0,6319` | `0,5498` | `%53,58` | `[91, 53; 778, 950]` |
| **`05_ablation_knn_natural`** | `ablation` (`126`) | KNN Natural (`8.736`) | `k=21, weights=distance, metric=manhattan` | `44,63` | `0,5884` | `0.50` | `0,9231` | `0,5000` | `0,4615` | `0,5000` | `0,4800` | `0,0000` | `1,0000` | `%100,00` | `[0, 144; 0, 1728]` |
| | | | | | | `0.91` (OOF) | `0,5630` | `0,5564` | `0,5162` | `0,5564` | `0,4332` | `0,5486` | `0,5642` | `%55,56` | `[79, 65; 753, 975]` |
| **`06_ablation_knn_balanced_paired`** | `ablation` (`126`) | KNN Paired `1:1` (`1.344`) | `k=7, weights=distance, metric=manhattan` | `3,91` | `0,5929` | `0.50` | `0,5518` | `0,5567` | `0,5162` | `0,5567` | `0,4280` | `0,5625` | `0,5509` | `%54,22` | `[81, 63; 776, 952]` |
| | | | | | | `0.45` (OOF) | `0,5812` | `0,5631` | `0,5183` | `0,5631` | `0,4432` | `0,5417` | `0,5845` | `%57,48` | `[78, 66; 718, 1010]` |

> **Önemli Eşik Notu:** `1:12` sınıf dengesizliği nedeniyle `KNN Natural` (`02` ve `05`) ile `Ablation RF Balanced` (`04`) modellerinde `0.50` karar eşiğinde tüm validation örnekleri çoğunluk/yüksek önsel sınıf olan `STEGO` olarak etiketlenmiştir (`RAW_R = 0,0000`, `Balanced Accuracy = 0,5000`). Ancak `ROC-AUC` (`0,6899`, `0,6363`, `0,5884`) ve `OOF` eşiği altında gerçek sıralama/ayrım gücü görülebilmektedir.

---

## 3. Alt Grup Kırılımları ve Eşleştirme Kuralı

> **RAW Eşleştirme Doğruluğu:** Her `raw_id` `1` RAW + `12` STEGO (`3` yöntem × `4` payload) ürettiğinden, yalnızca tek yöntem (`576` STEGO, `0` RAW) veya tek payload (`432` STEGO, `0` RAW) satırlarında **`ROC-AUC`, `Balanced Accuracy` ve `Macro-F1` hesaplanamaz (`tek sınıf`)** — bu hücrelerde yalnızca `STEGO Recall` ve ortalama `prob_stego` anlamlıdır. Anlamlı ikili ayrım için ilgili STEGO alt kümesi, **aynı `144` `raw_id`'nin `RAW` örnekleriyle (`RAW_vs_*`)** eşleştirilerek ölçülmüştür.

### A. Kaynak Grubu (`domain`, her biri `36` RAW + `432` STEGO = `468`, `thr_oof` üzerinden `BAcc`)

| Deney | `SSC_android_icon` (AUC / BAcc) | `BCC_pokemon` (AUC / BAcc) | `Gray` (AUC / BAcc) | `FC_full_color` (AUC / BAcc) |
| :--- | :---: | :---: | :---: | :---: |
| **`01_full_rf_balanced`** | **`0,9763`** / `0,9167` | `0,6318` / `0,5694` | **`1,0000` / `1,0000`** | `0,6521` / `0,6285` |
| **`02_full_knn_natural`** | `0,7709` / `0,7257` | `0,5132` / `0,5104` | `0,8708` / `0,6493` | `0,6097` / `0,5775` |
| **`03_full_knn_balanced_paired`** | `0,7764` / `0,7014` | `0,5725` / `0,5613` | `0,8288` / `0,7350` | `0,4972` / `0,5255` |
| **`04_ablation_rf_balanced`** | **`0,7641`** / `0,6458` | `0,6103` / `0,5544` | **`0,5905`** / `0,5775` | `0,6369` / `0,5856` |
| **`05_ablation_knn_natural`** | `0,7045` / `0,6250` | `0,5235` / `0,5382` | `0,5209` / `0,5069` | `0,5813` / `0,5556` |
| **`06_ablation_knn_balanced_paired`** | `0,6949` / `0,6470` | `0,5914` / `0,5775` | `0,5156` / `0,5081` | `0,5372` / `0,5197` |

### B. Steganografi Yöntemi (`RAW` [`144`] vs Yöntem [`576`], `thr_oof` üzerinden `BAcc`)

| Deney | `RAW vs LSB` (AUC / BAcc) | `RAW vs PVD` (AUC / BAcc) | `RAW vs BPCS` (AUC / BAcc) |
| :--- | :---: | :---: | :---: |
| **`01_full_rf_balanced`** | `0,8862` / `0,7847` | `0,8865` / `0,7717` | `0,8852` / `0,7795` |
| **`02_full_knn_natural`** | `0,6764` / `0,5938` | `0,7096` / `0,6198` | `0,6838` / `0,6337` |
| **`03_full_knn_balanced_paired`** | `0,6654` / `0,6189` | `0,6855` / `0,6345` | `0,6815` / `0,6389` |
| **`04_ablation_rf_balanced`** | **`0,6850`** / `0,6224` | **`0,6705`** / `0,6102` | **`0,5532`** / `0,5399` |
| **`05_ablation_knn_natural`** | `0,6322` / `0,5781` | `0,6188` / `0,5790` | `0,5142` / `0,5122` |
| **`06_ablation_knn_balanced_paired`** | `0,6390` / `0,5998` | `0,6083` / `0,5668` | `0,5313` / `0,5226` |

### C. Payload Türü (`RAW` [`144`] vs Payload [`432`], `thr_oof` üzerinden `BAcc`)

| Deney | `Plaintext` (AUC / BAcc) | `Structured Binary` (AUC / BAcc) | `Compressed Zlib` (AUC / BAcc) | `Encrypted AES256` (AUC / BAcc) |
| :--- | :---: | :---: | :---: | :---: |
| **`01_full_rf_balanced`** | `0,8898` / `0,7870` | **`0,8715` / `0,7546`** | `0,8916` / `0,7870` | `0,8911` / `0,7859` |
| **`02_full_knn_natural`** | `0,7018` / `0,6273` | `0,6275` / `0,5590` | `0,7153` / `0,6377` | `0,7151` / `0,6389` |
| **`03_full_knn_balanced_paired`** | `0,6955` / `0,6435` | `0,6176` / `0,5938` | `0,6984` / `0,6447` | `0,6984` / `0,6412` |
| **`04_ablation_rf_balanced`** | `0,6391` / `0,5891` | `0,6286` / `0,5926` | `0,6395` / `0,5914` | `0,6378` / `0,5903` |
| **`05_ablation_knn_natural`** | `0,5981` / `0,5613` | `0,5447` / `0,5278` | `0,6054` / `0,5683` | `0,6054` / `0,5683` |
| **`06_ablation_knn_balanced_paired`** | `0,6002` / `0,5671` | `0,5438` / `0,5278` | `0,6146` / `0,5787` | `0,6128` / `0,5787` |

### D. `Method × Payload` ve `Method × Domain` Öne Çıkanlar (`01_full_rf_balanced` vs `04_ablation_rf_balanced`, `thr_oof`)

- **`Method × Payload` (`1:1` eşleştirilmiş `RAW vs Method__Payload`, `N=288`):**
  - `01_full_rf_balanced` içinde tüm `12` hücre `ROC-AUC = 0,8655–0,8950` bandındadır; en düşükler `2_Structured_Binary` (`LSB: 0,8655`, `PVD: 0,8696`, `BPCS: 0,8793`).
  - `04_ablation_rf_balanced` içinde tek-kanal ayrımı yönteme göre keskin ayrılır: `LSB` (`0,6805–0,6881`) ve `PVD` (`0,6481–0,6786`) belirgin ayrım verirken **`BPCS` (`0,5494–0,5573`)** zor ayrılmaktadır.
- **`Method × Domain` (`domain_RAW vs Method__Domain`, `N=180`):**
  - `01_full_rf_balanced`: `Gray` tüm yöntemlerde **`1,0000`**, `SSC_android_icon` `0,9610–0,9919`; buna karşılık `BCC_pokemon` (`LSB: 0,6869`, `PVD: 0,6250`, `BPCS: 0,5835`) ve `FC_full_color` (`LSB: 0,6520`, `PVD: 0,6620`, `BPCS: 0,6422`) çok daha mütevazıdır.
  - `04_ablation_rf_balanced`: `SSC_android_icon` `LSB` (`0,8590`) ve `PVD` (`0,8391`) yüksek kalırken, `Gray` `0,5689–0,6053`'e düşer; `FC_full_color` `LSB` (`0,6739`) ve `PVD` (`0,6854`) `Full` sete göre hafifçe artar.

---

## 4. Özellik Önemi ve Bilimsel Tartışma

### A. En Önemli Özellikler (`rf_feature_importance.csv`)
- **`01_full_rf_balanced` (`D=135`):** İlk **9 sıranın tamamı** çıkarılan `cross_channel` (`xc_*`) özellikleridir (`perm_auc_mean` sırasıyla: `xc_eq_rgb_ratio = 0,0328`, `xc_rg_diff_kv_std = 0,0240`, `xc_corr_rb = 0,0208`, `xc_kv_corr_rg = 0,0185`, `xc_kv_corr_rb = 0,0088`, `xc_corr_rg = 0,0070`, `xc_gb_diff_kv_std = 0,0068`, `xc_kv_corr_gb = 0,0061`, `xc_corr_gb = 0,0037`).
- **`04_ablation_rf_balanced` (`D=126`):** `cross_channel` çıkarıldığında gerçek tek-kanal steganaliz özellikleri öne çıkar: `ch_R/G/B_pov_chi2_norm` (`perm_auc_mean = 0,0101 / 0,0097 / 0,0090`), `ch_R/B_diff_bin_2_3` ve `ch_B/R_diff_bin_1` (`0,0063–0,0080`), `ch_R/G_lsb_ones_ratio` (`0,0060 / 0,0045`), `ch_B/G_bpcs_cgc_bit2` (`0,0045 / 0,0043`) ve `ch_R/G_srm_kv5_le1_ratio` (`0,0033 / 0,0024`).

### B. Ana Tartışma Maddeleri
1. **Model yalnızca kaynak veya kanal özelliklerini mi öğreniyor?**
   - **Kısmen evet (`Full` set için çok kritik bulgu):** `Full` RF'nin `ROC-AUC = 0,8860` başarısı büyük ölçüde `Gray` (`1,0000`) ve `SSC_android_icon` (`0,9763`) gruplarındaki kanal-arası tutarlılık bozulmalarından beslenmektedir (`RAW` `Gray` görsellerinde `R == G == B` iken tüm stego yöntemlerinin 3 kanala bağımsız gömme yapması; bkz. [YENI_VERI_PAKETI_ON_DOGRULAMA.md](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/YENI_VERI_PAKETI_ON_DOGRULAMA.md#L37-L39)).
   - Kanal-arası özellikler çıkarıldığında (`Ablation`, `126` özellik) RF performansı `0,8860 → 0,6363`'e düşmektedir; ancak sıfıra (şansa) çökmemektedir (`SSC` `LSB` `0,8590`, `FC` `PVD` `0,6854` gibi doğrudan `PoV`, `diff_bin` ve `SRM KV5` sinyalleri öğrenilmektedir).
2. **RF vs KNN Farkı:**
   - RF her iki özellik setinde de KNN'den belirgin biçimde üstündür (`Full`: `0,8860` vs `0,6899`; `Ablation`: `0,6363` vs `0,5929`). `126–135` boyutlu özellik uzayında ilgisiz/düşük sinyalli boyutlar `Manhattan`/`Euclidean` mesafesini sulandırırken RF karar ağaçları bilgi kazancı yüksek (`PoV`, `diff_bin_1`, `xc_*`) sütunları seçebilmektedir.
3. **`KNN Natural` vs `KNN Balanced Paired`:**
   - `KNN Natural` (`1:12` dengesizlik) varsayılan `0.50` eşiğinde tamamen `STEGO`'ya çökmüş (`BAcc = 0,5000`, `RAW_R = 0,0000`) ve yalnızca yüksek `OOF` eşiğiyle (`thr = 0,91`) sınıfları ayırabilmiştir.
   - `KNN Balanced Paired` (`1:1`, `1.344` eşleştirilmiş örnek) varsayılan `0.50` eşiğinde dahi dengeli kalmış (`Full BAcc = 0,6068`, `Ablation BAcc = 0,5567`), `OOF` eşiğinde de `KNN Natural`'i geçmiştir (`Full: 0,6308 vs 0,6157`; `Ablation: 0,5631 vs 0,5564`) ve ~11× daha hızlıdır.
4. **Sınırlılıklar:**
   - `BPCS` gömme yöntemi görüntünün küçük ve karmaşık bit-düzlemi bölgelerini değiştirdiği için görüntü geneli ortalama istatistiklerle (`Ablation`) zayıf yakalanmaktadır (`AUC = 0,5532`).
   - Doğal çok renkli fotoğraflarda (`BCC_pokemon`, `FC_full_color`) tüm görüntü özet istatistikleri `AUC ≈ 0,61–0,69` bandında sınırlı kalmaktadır; uzamsal konum koruyan yüksek geçiren özellik haritaları (`SRM` + konvolüsyonel/yerel co-occurrence) bu noktada tamamlayıcıdır.
   - Bu çalışma `validation` (`N=1.872`) üzerinde yürütülmüştür; `test` kümesi (`N=1.872`) kapalı tutulmuştur ve nihai genelleme ölçümü olarak raporlanamaz.

---

## 5. Kaydedilen Çıktı Dosyaları

- Toplu karşılaştırma & kırılımlar: [experiments_comparison.csv](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp4_rf_knn_steganalysis/outputs/experiments_comparison.csv), [all_breakdowns.csv](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp4_rf_knn_steganalysis/outputs/all_breakdowns.csv), [metrics_summary.json](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp4_rf_knn_steganalysis/outputs/metrics_summary.json), [run_warnings_errors.log](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp4_rf_knn_steganalysis/outputs/run_warnings_errors.log)
- Birleşik ROC grafikleri: [roc_comparison_full.png](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp4_rf_knn_steganalysis/outputs/plots/roc_comparison_full.png), [roc_comparison_ablation.png](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp4_rf_knn_steganalysis/outputs/plots/roc_comparison_ablation.png), [roc_comparison_all6.png](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/yeni_veri_calismasi/exp4_rf_knn_steganalysis/outputs/plots/roc_comparison_all6.png)
- Deney klasörleri (`outputs/01_*` .. `06_*`): her biri içinde `config.json`, `metrics.json`, `model.joblib`, `breakdown.csv`, `val_predictions.csv`, `confusion_matrix.png`, `roc_curve.png` (ve RF için `rf_feature_importance.csv`).
