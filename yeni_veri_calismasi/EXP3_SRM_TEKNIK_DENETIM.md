# DENEY 3 – SRM / HIGH-PASS MİMARİSİ TEKNİK DENETİM RAPORU (`EXP3_SRM_TEKNIK_DENETIM.md`)

**Tarih:** 13 Aralık 2026  
**Kapsam:** `EXP3_SRM_HIGHPASS_DENEY_PLANI.md` için uygulama öncesi teknik denetim.  
**Sınırlar:** Henüz hiçbir kod yazılmamış, mevcut dosyalar (`exp1_raw_vs_stego/`, `colab_exp1/`, `exp2_mil_raw_vs_stego/`) değiştirilmemiş, yeni eğitim başlatılmamış ve `test` verisine erişilmemiştir.

---

## 1. 30 Adet `5×5` SRM Filtresinin Kaynağı, Aileleri ve Katsayıları

### A. Akademik Kaynak
- **Temel Kaynak:** J. Fridrich & J. Kodovský (2012), *"Rich Models for Steganalysis of Digital Images"*, IEEE Transactions on Information Forensics and Security (TIFS), Vol. 7, No. 3, pp. 868–882.
- **CNN Ön Katmanı Standardı:** G. Xu, H.-Z. Wu & Y.-Q. Shi (2016), IEEE Signal Processing Letters; J. Ye, J. Ni & Y. Yi (2017), *"Deep Learning Hierarchical Representations for Image Steganalysis"*, IEEE TIFS.

### B. 30 Çekirdeğin Tam Dağılımı ve Katsayı Yapısı
Tüm çekirdekler sıfır toplamlıdır (DC/ortalama parlaklığı sıfırlar), `5×5` boyutuna sıfır-dolgulu (centered) biçimde yerleştirilir ve her biri kendi ölçek bölenine bölünerek **merkezdeki `±1` piksel bozulması için birim yanıt (`±1,0`)** verecek şekilde normalize edilir:

| Aile | Adet | Temel Şablon (Merkez Hizalı) | Yönler / Varyantlar | Normalizasyon Böleni |
| :--- | :---: | :--- | :--- | :---: |
| **1. `1st-order` (`Spam11` / 1. türev)** | `8` | `[0, ..., -1, +1, ...]` | 8 yön (E, W, N, S, NE, NW, SE, SW) | `1` |
| **2. `2nd-order` (2. türev)** | `4` | `[-1, +2, -1]` | Yatay, Dikey, Ana Diyagonal, Ters Diyagonal | `2` |
| **3. `3rd-order` (3. türev)** | `8` | `[+1, -3, +3, -1]` | 8 yön | `3` |
| **4. `EDGE 3×3`** | `4` | $\begin{bmatrix}-1 & +2 & -1 \\ +2 & -4 & +2 \\ 0 & 0 & 0\end{bmatrix}$ | 4 döndürme (0°, 90°, 180°, 270°) | `4` |
| **5. `SQUARE 3×3`** | `1` | $\begin{bmatrix}-1 & +2 & -1 \\ +2 & -4 & +2 \\ -1 & +2 & -1\end{bmatrix}$ | İzotropik merkez | `4` |
| **6. `EDGE 5×5`** | `4` | $\begin{bmatrix}-1 & +2 & -2 & +2 & -1 \\ +2 & -6 & +8 & -6 & +2 \\ -2 & +8 & -12 & +8 & -2 \\ 0 & 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 0 & 0\end{bmatrix}$ | 4 döndürme (0°, 90°, 180°, 270°) | `12` |
| **7. `SQUARE 5×5` (KV Çekirdeği)** | `1` | $\begin{bmatrix}-1 & +2 & -2 & +2 & -1 \\ +2 & -6 & +8 & -6 & +2 \\ -2 & +8 & -12 & +8 & -2 \\ +2 & -6 & +8 & -6 & +2 \\ -1 & +2 & -2 & +2 & -1\end{bmatrix}$ | İzotropik 5×5 KV | `12` |
| **Toplam** | **`30`** | — | — | Merkez ağırlığı `= 1,0` |

> **Önemli Normalizasyon Denetimi:** Her aile kendi bölenine (`1, 2, 3, 4, 12`) bölündüğü için 30 filtrenin tamamında merkez piksel katsayısının mutlak değeri `1,0`'dır. Bölünme yapılmazsa `1st-order` (`1`) ile `KV 5×5` (`12`) arasında `12×` ölçek farkı doğar ve tek bir `TLU` eşiği (`T`) tutarsız çalışır.

---

## 2. RGB Kanallarına Filtrelerin Uygulanma Biçimi (Ayrı vs Ortak)

- **Veri Temelli Karar: Kanal-Ayrı (`groups=3`, Depthwise `3 → 90` Kanal).**
- **Gerekçe:**
  1. Önceki ön doğrulamada (`YENI_VERI_PAKETI_ON_DOGRULAMA.md`) `LSB`, `PVD` ve `BPCS` yöntemlerinin R, G ve B kanallarına bağımsız gömme yaptığı doğrulanmıştır (`11.519 / 11.520` çiftte kanal fark sayıları farklıdır; `Gray` görsellerinde dahi stego sonrası `R == G == B` bozulmaktadır).
  2. Eğer ilk katmanda RGB kanalları ortak toplanırsa (`3 → 30`), zıt işaretli kanal değişimleri (`ΔR = +1, ΔG = -1`) birbirini silebilir.
  3. `nn.Conv2d(3, 90, kernel_size=5, padding=2, padding_mode="reflect", groups=3, bias=False)` kullanıldığında:
     - R kanalı `0..29`, G kanalı `30..59`, B kanalı `60..89` numaralı kalıntı haritalarına ayrı ayrı izole edilir.
     - Hemen ardından gelen öğrenilebilir `1×1` (veya `3×3`) katman hem kanal içi kalıntıları hem de **kanallar arası kalıntı tutarsızlıklarını** (ör. `Gray`'de $R_{\text{res}} \neq G_{\text{res}}$) kayıpsız biçimde görebilir.
- **Sınır Dolgusu (`padding_mode='reflect'`):** Sıfır dolgusu (`zeros`) görsel/yama kenarlarında yapay `0 ↔ 255` sıçraması ürettiğinden, `5×5` SRM katmanında `padding=2, padding_mode='reflect'` (veya `'replicate'`) kullanılmalıdır.

---

## 3. Girdi Ölçeği `[0, 255]`, `TLU` ve `BatchNorm` Sırası

### Doğrulanmış Sıra
$$x_{255} \in [0, 255] \xrightarrow{\text{Sabit SRM Conv2d }(3\to 90,\ \text{requires\_grad}=False)} r \xrightarrow{\text{TLU: }\text{clamp}(r, -T, +T)} r_T \xrightarrow{\text{BatchNorm2d}(90)} \hat{r}$$

### Teknik Gerekçeler
1. **`[0, 255]` Ölçeği SRM Öncesi Zorunludur:** `±1` LSB değişikliğinin `±1,0` kalıntısı vermesi için giriş piksel aralığı `[0, 255]` olmalıdır (`[0, 1]` üzerinde `±0,00392` olur ve `TLU(T=3)` hiçbir şeyi kırpmaz).
2. **`TLU` Mutlaka `BatchNorm2d`'den ÖNCE Gelmelidir:**
   - Doğal yüksek kontrastlı nesne kenarları SRM çıkışında `±30 .. ±180` arası uç kalıntılar üretir.
   - `BatchNorm2d` `TLU`'dan önce konursa batch standart sapması $\sigma$ bu uç kenarlar yüzünden aşırı büyür (`±1` LSB yanıtı çok küçük değerlere bastırılır) ve `TLU(±T)` eşiğinin fiziksel piksel-farkı anlamı kaybolur.
   - `TLU` önce uygulandığında tüm uç kenar yanıtları `[-T, +T]` içine kırpılır; ardından gelen `BatchNorm2d(90)` düzgün aralıklı kalıntıların ölçeğini kararlı hâle getirir.

---

## 4. `TLU` İçin `T = 3` ve `T = 5` Seçeneklerinin `±1` LSB ve `PVD` Üzerindeki Etkisi

| Özellik / Yöntem | `T = 3` (`clamp(-3, 3)`) | `T = 5` (`clamp(-5, 5)`) |
| :--- | :--- | :--- |
| **`±1` LSB Kalıntısı (`|r| ≤ 1`)** | **%100 korunur (kırpılmaz).** Doğal doku/kenar gürültüsünü `3`'te kestiği için `LSB` için daha yüksek sinyal-gürültü oranı (`SNR`) sağlar. *(YeNet/SRNet standardı)* | **%100 korunur (kırpılmaz).** Ancak `|r| ∈ (3, 5]` aralığındaki doğal doku gürültüsünü de geçirdiği için `LSB` açısından `T=3`'e göre biraz daha gürültülüdür. |
| **`PVD` (`[-15..+15]` piksel farkı)** | Küçük PVD adımları (`±1..±3`) tam korunur; büyük PVD sıçramaları (`±4..±15`) `±3` değerine doyurulur (varlık ve işaret korunur, genlik farkı doyuma girer). | Orta büyüklükteki PVD kalıntıları (`±4..±5`) doyuma girmeden farklı genlik olarak ayırt edilebilir; çok büyük PVD adımları (`>5`) yine kırpılır. |
| **`BPCS` (`[-255..+255]`)** | Yüksek bit düzlemi sıçramaları `±3`'e kırpılır (belirgin blok artefaktı korunur). | `±5`'e kadar genlik bilgisi korunur. |

- **Öneri:** İlk SRM deneyinde tek sabit değer olarak **`T = 3`** ile başlanmalıdır (hem `±1` LSB'yi tam korur hem doğal içerik gürültüsünü en sıkı biçimde bastırır); `T = 5` yalnızca `T = 3` ile öğrenme kanıtlandıktan sonra PVD/BPCS karşılaştırma ablasyonu olarak değerlendirilmelidir.

---

## 5. İlk Katmanlarda `MaxPool` Kaldırılmasının Öğrenme ve Bellek (VRAM) Etkisi

1. **Öğrenme Etkisi:**
   - `MiniStegNet`'te Blok 1 (`64→32`) ve Blok 2 (`32→16`) içindeki `MaxPool2d(2, 2)`, her `2×2` bölgedeki 4 pikselden yalnızca maksimumunu koruyarak komşu piksel farklarını ve yüksek frekanslı fazı yok etmekteydi.
   - İlk 2 konvolüsyon bloğunda `MaxPool2d` kaldırılıp **`stride=1` (`64×64` çözünürlükte kalıntı + `BatchNorm` + `ReLU` + residual bağlantı)** kullanılması, komşu kalıntılar arasındaki ince istatistiksel korelasyonların doğrudan öğrenilmesini sağlar. Havuzlama yalnızca 3. bloktan itibaren `AvgPool2d(2, 2)` ile yapılmalıdır.
2. **VRAM / Bellek Etkisi (Hesaplanmış Kapasite):**
   - `stride64_edge` modunda ortalama yama/bag oranı `228.644 / 8.723 = 26,21` (`batch_size=16` bag için ortalama `N_p ≈ 419` yama; en kötü durum olan tamamı `590×445` bag'lerde `N_p = 16 × 70 = 1.120` yama).
   - SRM çıkışı `(N_p, 90, 64, 64)` `float32`:
     - Ortalama batch (`N_p = 419`): tek tensor `~618 MB`, ilk 2 `64×64` `stride=1` bloğun ileri+geri aktivasyonları toplam **`~2,5–3,5 GB` VRAM**.
     - En kötü durum batch'i (`N_p = 1.120`): tek tensor `~1,65 GB`, ileri+geri aktivasyonlar **`~7–9 GB` VRAM**.
   - **Önlem:** Colab T4 (`15–16 GB` VRAM) üzerinde OOM riskini sıfırlamak için:
     1. SRM+TLU (`90` kanal) hemen ardından ilk öğrenilen katmanda **`1×1` veya `3×3` ile `90 → 32` kanal daraltması** yapılması,
     2. `batch_size_bags = 8` veya `16` (ya da `16` bag'de `90→32` ile toplam `< 4 GB` VRAM) kullanılması,
     3. Karışık duyarlılık (`AMP` `autocast`) kullanılacaksa **SRM + TLU'nun `float32`'de kalıp** yalnızca gövde bloklarının `fp16`'da çalıştırılması önerilir.

---

## 6. Mevcut MIL Veri Yükleyicisi (`dataset_mil_v2.py`) ile Uyumluluk Denetimi

`dataset_mil_v2.py` doğrudan incelenmiş ve **kritik bir ölçek uyum noktası** tespit edilmiştir:

- **Tespit (`dataset_mil_v2.py`, Satır 301):**
  ```python
  bag_patches = self.patches[start:end].float().div_(255.0)
  ```
  `ManifestBagDataset.__getitem__` tensörleri `[0, 255]` yerine **`[0.0, 1.0]`** aralığında döndürmektedir (`collate_mil_bags` ise `(sum K_i, 3, 64, 64)`, `bag_lengths`, `bag_labels` döndürür).
- **Uyumsuzluk Riski:** `SRMStegNet` bu çıktıyı doğrudan `[0, 1]` olarak SRM katmanına verirse `±1` LSB değeri `±0,00392` olur ve `TLU(T=3)` hiçbir zaman devreye girmez.
- **Uyum Çözümü (Mevcut Dosyayı Bozmadan):**
  - `dataset_mil_v2.py` **hiç değiştirilmeden** kullanılabilir; `SRMStegNet.forward(x)` girişinde ilk satır olarak **`x = torch.round(x * 255.0)`** uygulanır.
  - Doğrulama: `uint8` `v ∈ {0..255}` değeri `float32(v)/255.0` yapılıp `255.0` ile çarpıldığında hata `< 2e-5` olduğundan `torch.round` **kayıpsız biçimde tam `0..255` tamsayılarını** geri üretir.
  - Alternatif olarak `exp3_srm_mil/` içinde `dataset_mil_v2`'den miras alan küçük bir alt sınıfta `.div_(255.0)` adımı atlanabilir; her iki yöntemde de `dataset_mil_v2.py` dosyasına dokunulmaz.

---

## 7. RAW–STEGO Bag Etiketleri ve `raw_id` Grup Bütünlüğünün Korunması

- `dataset_mil_v2.py` içindeki `load_train_val_manifest` fonksiyonu kullanılmaya devam edildiğinde:
  - Test satırlarını içeren `yeni_paket_split_manifest.csv` dosya adını `assert` ile reddeder; yalnızca `yeni_paket_manifest_train_val.csv` (`train = 8.723`, `val = 1.872`) okunur (`test` görsellerine `0` erişim).
  - `role='raw' ↔ label=0`, `role='stego' ↔ label=1` eşleşmesini denetler.
  - `train_raw_ids ∩ val_raw_ids = ∅` ve `train_fam_ids ∩ val_fam_ids = ∅` ile aile bütünlüğünü zorunlu kılar.
  - Her `raw_id` için `13` dosyanın (`1` RAW + `12` STEGO) aynı split'te ve aynı `stride64_edge` yama koordinatlarında olduğunu garanti eder.

---

## Denetim Kararı

EXP3 SRM planı teknik olarak uygulanabilir durumdadır; ancak kod yazımına geçilirken yukarıdaki **5 zorunlu teknik şart** sağlanmalıdır:
1. 30 SRM çekirdeğinin bölenlerle (`1, 2, 3, 4, 12`) birim merkez yanıtına normalize edilmesi,
2. `groups=3` (`3 → 90`) kanal-ayrı uygulama ve `padding_mode='reflect'`,
3. Girişin `[0, 255]` ölçeğinde (`torch.round(x * 255.0)` veya bölmesiz yükleme) verilip **`SRM → TLU(T=3) → BatchNorm2d(90)`** sırasının korunması,
4. İlk 2 blokta `MaxPool2d` olmaması ve VRAM güvenliği için SRM sonrası `90 → 32` kanal daraltması + `batch_size_bags = 8` veya `16`,
5. Mevcut `dataset_mil_v2.py` bütünlük/test izolasyonu kapılarının aynen korunması.
