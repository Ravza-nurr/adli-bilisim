# YENİ YAZAR VERİ PAKETİ İLE MEVCUT MENDELEY VERİ SETİ (`CLEAN`) KARŞILAŞTIRMASI

**Tarih:** 13 Aralık 2026  
**Yeni Paket:** `C:\Users\ravza\Desktop\Mendeley_Yeni_Verı_Paketi` (960 RAW görsel)  
**Mevcut Veri Seti:** `C:\Users\ravza\Downloads\DATASET_SPLIT-20260302T083826Z-1-001\DATASET_SPLIT`  
**Kapsam ve Sınırlar:** Çalışma tamamen salt okunurdur. "Test verisine erişme" sınırı gereğince `DATASET_SPLIT/test/` klasörüne **hiç erişilmemiştir**; karşılaştırma yalnızca `train/CLEAN` (672) ve `validation/CLEAN` (144) olmak üzere **816 CLEAN** görseli ile yeni paketteki **960 RAW** görsel arasında yürütülmüştür. Eğitim başlatılmamış, H1–H3 çıktılarına ve mevcut dosyalara dokunulmamıştır.

---

## 1. Özet Karşılaştırma Tablosu

| Karşılaştırma Ölçütü | Kapsam | Sonuç |
| :--- | :---: | :---: |
| Yeni pakette incelenen RAW görsel sayısı | `raw/` (4 kaynak grubu × 240) | **960** |
| Eski veri setinde incelenen CLEAN görsel sayısı | `train/CLEAN` (672) + `validation/CLEAN` (144) | **816** (`test/CLEAN` 144 görsel hariç) |
| Birebir dosya MD5 eşleşmesi (RAW vs CLEAN) | 960 × 816 | **0** |
| Birebir piksel dizisi MD5 eşleşmesi (8-bit RAW vs CLEAN) | 960 × 816 | **0** |
| **0. bit düzlemi projeksiyonu `((RAW & 1) * 255)` MD5 eşleşmesi** | 960 × 816 | **32** (`SSIM = 1,0000`, `pHash = 0`) |
| Ters 0. bit düzlemi `(255 - ((RAW & 1) * 255))` MD5 eşleşmesi | 960 × 816 | **0** |
| Yeni 960 RAW içi kendi tekrar (MD5) sayısı | 960 | **1 çift** (`FC_full_color`, `00719.png`) |
| Eski 816 (`train+val`) CLEAN içi MD5 tekrarı | 816 | **0** |
| Aynı çözünürlüklü `(RAW, CLEAN)` çift sayısı | 960 × 816 içinde | **261.398** |

---

## 2. MD5 ve 0. Bit Düzlemi Eşleşme Sonuçları

### A. Doğrudan MD5 (0 Eşleşme)
- Yeni paketteki 960 RAW görseli ile eski `train/CLEAN` + `validation/CLEAN` (816 görsel) arasında **hem dosya düzeyi MD5 hem ham piksel dizisi MD5 için 0 eşleşme** bulunmuştur.
- Bunun teknik nedeni iki kümenin piksel uzaylarının farklı olmasıdır: yeni paketteki `raw/` görselleri 8-bit tam tonlu görüntülerken, eski `DATASET_SPLIT` görselleri `R(x,y,c) = ((I(x,y,c) & 1) * 255)` formülüyle üretilmiş `{0, 255}` 0. bit düzlemi görselleştirmeleridir.

### B. Bellek İçi 0. Bit Düzlemi Projeksiyonu `((RAW & 1) * 255)` (32 Birebir Eşleşme)
Yeni paketteki 960 RAW görselin her birine bellek içinde (hiçbir dosya yazılmadan) `((I & 1) * 255)` dönüşümü uygulanıp piksel dizisi MD5'i eski 816 `CLEAN` görseliyle karşılaştırıldığında **32 adet birebir eşleşme** saptanmıştır (`SSIM = 1,0000`, `pHash = 0`):

| Kaynak Grubu (`domain`) | İncelenen RAW | Birebir Bit Düzlemi Eşleşmesi | `train/CLEAN` | `validation/CLEAN` |
| :--- | :---: | :---: | :---: | :---: |
| `SSC_android_icon` | 240 | **9** | 9 | 0 |
| `BCC_pokemon` | 240 | **10** | 7 | 3 |
| `Gray` | 240 | **13** | 11 | 2 |
| `FC_full_color` | 240 | **0** | 0 | 0 |
| **Toplam** | **960** | **32** (`816`'nın `%3,92`'si) | **27** | **5** |

<details>
<summary>32 Birebir 0. Bit Düzlemi Eşleşmesinin Tam Listesi</summary>

1. `SSC_android_icon`: `raw/SSC_android_icon/018__128x128__output_icon_152.png` ↔ `train/CLEAN/CLEAN_00020.png` (`128×128`)
2. `SSC_android_icon`: `raw/SSC_android_icon/079__64x64__output_icon_294.png` ↔ `train/CLEAN/CLEAN_00314.png` (`64×64`)
3. `SSC_android_icon`: `raw/SSC_android_icon/089__64x64__output_icon_3198.png` ↔ `train/CLEAN/CLEAN_00428.png` (`64×64`)
4. `SSC_android_icon`: `raw/SSC_android_icon/128__64x64__output_icon_4408.png` ↔ `train/CLEAN/CLEAN_00585.png` (`64×64`)
5. `SSC_android_icon`: `raw/SSC_android_icon/148__64x64__output_icon_5050.png` ↔ `train/CLEAN/CLEAN_00456.png` (`64×64`)
6. `SSC_android_icon`: `raw/SSC_android_icon/163__64x64__output_icon_5558.png` ↔ `train/CLEAN/CLEAN_00458.png` (`64×64`)
7. `SSC_android_icon`: `raw/SSC_android_icon/190__64x64__output_icon_638.png` ↔ `train/CLEAN/CLEAN_00037.png` (`64×64`)
8. `SSC_android_icon`: `raw/SSC_android_icon/215__64x64__output_icon_7255.png` ↔ `train/CLEAN/CLEAN_00614.png` (`64×64`)
9. `SSC_android_icon`: `raw/SSC_android_icon/217__128x128__output_icon_7350.png` ↔ `train/CLEAN/CLEAN_00402.png` (`128×128`)
10. `BCC_pokemon`: `raw/BCC_pokemon/025__BCC__160.png` ↔ `train/CLEAN/CLEAN_00113.png` (`256×256`)
11. `BCC_pokemon`: `raw/BCC_pokemon/036__BCC__20.png` ↔ `train/CLEAN/CLEAN_00279.png` (`256×256`)
12. `BCC_pokemon`: `raw/BCC_pokemon/046__BCC__225.png` ↔ `train/CLEAN/CLEAN_00562.png` (`256×256`)
13. `BCC_pokemon`: `raw/BCC_pokemon/047__BCC__228.png` ↔ `train/CLEAN/CLEAN_00324.png` (`256×256`)
14. `BCC_pokemon`: `raw/BCC_pokemon/057__BCC__251.png` ↔ `validation/CLEAN/CLEAN_00071.png` (`256×256`)
15. `BCC_pokemon`: `raw/BCC_pokemon/091__BCC__34.png` ↔ `train/CLEAN/CLEAN_00056.png` (`256×256`)
16. `BCC_pokemon`: `raw/BCC_pokemon/121__BCC__422-west.png` ↔ `validation/CLEAN/CLEAN_00094.png` (`256×256`)
17. `BCC_pokemon`: `raw/BCC_pokemon/156__BCC__531.png` ↔ `train/CLEAN/CLEAN_00506.png` (`256×256`)
18. `BCC_pokemon`: `raw/BCC_pokemon/174__BCC__570.png` ↔ `train/CLEAN/CLEAN_00391.png` (`256×256`)
19. `BCC_pokemon`: `raw/BCC_pokemon/188__BCC__61.png` ↔ `validation/CLEAN/CLEAN_00105.png` (`256×256`)
20. `Gray`: `raw/Gray/001__Gray__1002.png` ↔ `train/CLEAN/CLEAN_00105.png` (`256×256`)
21. `Gray`: `raw/Gray/013__Gray__1561.png` ↔ `train/CLEAN/CLEAN_00194.png` (`256×256`)
22. `Gray`: `raw/Gray/034__Gray__2118.png` ↔ `train/CLEAN/CLEAN_00532.png` (`256×256`)
23. `Gray`: `raw/Gray/038__Gray__2186.png` ↔ `train/CLEAN/CLEAN_00183.png` (`256×256`)
24. `Gray`: `raw/Gray/058__Gray__2875.png` ↔ `train/CLEAN/CLEAN_00592.png` (`256×256`)
25. `Gray`: `raw/Gray/068__Gray__3170.png` ↔ `validation/CLEAN/CLEAN_00018.png` (`256×256`)
26. `Gray`: `raw/Gray/071__Gray__3244.png` ↔ `train/CLEAN/CLEAN_00584.png` (`256×256`)
27. `Gray`: `raw/Gray/091__Gray__3822.png` ↔ `train/CLEAN/CLEAN_00159.png` (`256×256`)
28. `Gray`: `raw/Gray/107__Gray__4466.png` ↔ `train/CLEAN/CLEAN_00177.png` (`256×256`)
29. `Gray`: `raw/Gray/135__Gray__5663.png` ↔ `validation/CLEAN/CLEAN_00132.png` (`256×256`)
30. `Gray`: `raw/Gray/155__Gray__6442.png` ↔ `train/CLEAN/CLEAN_00517.png` (`256×256`)
31. `Gray`: `raw/Gray/197__Gray__8459.png` ↔ `train/CLEAN/CLEAN_00647.png` (`256×256`)
32. `Gray`: `raw/Gray/227__Gray__9489.png` ↔ `train/CLEAN/CLEAN_00461.png` (`256×256`)

</details>

- **Yeni 960 RAW İçindeki Tekrar:** `raw/FC_full_color/085__Horse_Mackerel__00719.png` (`id=805`) ile `raw/FC_full_color/114__Red_Mullet__00719.png` (`id=834`) dosya ve piksel dizisi MD5'i açısından **birebir aynı görseldir**.

---

## 3. Perceptual Hash (pHash) ve SSIM ile Görsel Benzerlik İncelemesi

Tüm `960 × 816 = 783.360` çift için 64-bit `imagehash.phash` Hamming mesafesi iki biçimde ölçülmüştür:
1. **Ham 8-bit RAW vs 0-Bit-Düzlemi CLEAN**
2. **0. Bit Düzlemi `((RAW & 1) * 255)` vs 0-Bit-Düzlemi CLEAN**

| Kaynak Grubu | Ham RAW vs CLEAN `pHash` (`min / medyan / ort / max`) | Ham `pHash ≤ 6` / `≤ 10` | Bit-Düzlemi `pHash` (`min / medyan / ort / max`) | Bit-Düzlemi `pHash ≤ 6` / `≤ 10` |
| :--- | :---: | :---: | :---: | :---: |
| `SSC_android_icon` | `12 / 16,0 / 16,90 / 22` | `0 / 0` | `0 / 18,0 / 16,68 / 22` | `10 / 12` |
| `BCC_pokemon` | `4 / 18,0 / 16,92 / 20` | `5 / 7` | `0 / 18,0 / 16,53 / 22` | `10 / 10` |
| `Gray` | `12 / 18,0 / 18,63 / 22` | `0 / 0` | `0 / 18,0 / 17,71 / 22` | `13 / 15` |
| `FC_full_color` | `12 / 18,0 / 18,02 / 22` | `0 / 0` | `14 / 18,0 / 18,06 / 22` | `0 / 0` |

### Önemli Görsel Benzerlik Gözlemleri
- **Ham RAW vs CLEAN:** `pHash ≤ 10` olan **7 çiftin tamamı** `BCC_pokemon` grubundadır (`d = 4..10`) ve **7'si de yukarıdaki 32 birebir bit-düzlemi eşleşmesinin parçasıdır** (ör. `036__BCC__20.png` ↔ `CLEAN_00279.png`: `pHash_raw = 4`, `ssim_raw = 0,5095`, `ssim_bp = 1,0000`). Pokemon ikonlarında belirgin düz silüet/arka plan blokları bulunduğu için bit düzlemi ile ham görsel arasında kısmi pHash/SSIM korunumu gözlenmiştir. Buna karşılık `Gray` grubundaki 13 birebir bit-düzlemi eşleşmesinde `ssim_raw_vs_clean` değerleri yalnızca `0,0030–0,0176` bandındadır (doğal gri tonlu fotoğrafların 0. bit düzlemi gürültü benzeri olduğu için ham görüntüyle yapısal benzerlik taşımaz).
- **Sınırda (`0 < pHash_bp ≤ 10`) Kalan 5 Çift:** 32 birebir (`pHash_bp = 0`) eşleşme dışında bit düzlemi pHash'i `≤ 10` olan yalnızca **5 ek çift** bulunmuştur (`SSC_android_icon`: `d=6` farklı boyut `64×64` vs `512×512`, `d=10` `60×60` vs `64×64`, `d=10` `128×128` aynı boyutta `ssim_bp=0,1961`; `Gray`: iki `d=10` çifti `ssim_bp=0,0714` ve `0,0070`). Bu 5 çift birebir cover–stego eşleşmesi değildir.
- **Ölçekten Bağımsız `FC_full_color` Taraması:** `imagehash.phash` çözünürlükten bağımsız olmasına karşın `FC_full_color` (240 görsel) ile 816 CLEAN arasında bit-düzlemi `pHash ≤ 10` olan **tek bir çift dahi (`min = 14`) bulunmamıştır**.

---

## 4. Çözünürlük Dağılımı Karşılaştırması

- **Yeni Paket 960 RAW:**
  - `BCC_pokemon` (240): tamamı `256×256`
  - `Gray` (240): tamamı `256×256`
  - `FC_full_color` (240): tamamı `590×445`
  - `SSC_android_icon` (240): `64×64` (121), `128×128` (110), `256×256` (3), `96×96` (2), `100×100` (2), `60×60` (1), `200×200` (1)
- **Eski `DATASET_SPLIT` (`train+val` CLEAN, N = 816):**
  - `256×256` (462), `64×64` (196), `128×128` (132), `48×48` (10), `100×100` (5), `60×60` (2), `200×200` (2), `160×160` (2), `80×80` (2), `512×512` (1), `96×96` (1), `32×32` (1), **`590×445` (0)**

---

## 5. Yeni Paketin Eski Veri Setiyle İlişkisine Dair Kanıt Değerlendirmesi

Kesin bir sürüm hükmü vermeksizin, gözlemlenen bulgular üç olasılık açısından aşağıdaki kanıtları sunmaktadır:

### A. "Aynı 4 Kaynak Koleksiyondan Türetilmiş Düzeltilmiş / Orijinal Piksel Sürümü" Yönündeki Kanıtlar
1. **Aynı 4 Kaynak Koleksiyonu:** Yeni paketteki 4 klasör (`SSC_android_icon`, `BCC_pokemon`, `Gray`, `FC_full_color`) ve `stratum` etiketleri, yazarın eski veri seti için bildirdiği Android App Icons, Pokemon Image Dataset, BOSSBase 1.01 ve Large-Scale Fish Dataset koleksiyonlarıyla birebir örtüşmektedir.
2. **Matematiksel Olarak Kanıtlanmış 32 Ortak Kaynak Görsel:** Yeni paketteki `SSC_android_icon` (9), `BCC_pokemon` (10) ve `Gray` (13) görsellerinin `((RAW & 1) * 255)` projeksiyonları, eski `train/CLEAN` ve `validation/CLEAN` içindeki **32 görselle %100 piksel-birebir (`SSIM = 1,0000`) örtüşmektedir**. Bu durum iki paketin aynı üreticinin aynı kaynak havuzlarından geldiğini kesin olarak göstermektedir.
3. **Bilinen Kusurların Giderilmiş Olması:** Eski veri setindeki `{0, 255}` bit düzlemi projeksiyonu yerine 8-bit tam tonlu piksel değerleri sunulmuş; eski PVD sınıfındaki 45 görsellik eksiklik (`915` vs `960`) ve cover–stego eşleşme eksikliği giderilmiştir (`960` RAW ↔ `11.520` eşleşmiş stego).

### B. "Eski `CLEAN` Kümesinin Birebir Orijinal Hâli Olmadığı / Yeniden Örneklenmiş veya Genişletilmiş Paket Olduğu" Yönündeki Kanıtlar
1. **Düşük Birebir Örtüşme Oranı (32 / 816 = %3,92):** Eğer yeni paketteki 960 RAW, eski 960 `CLEAN` görselinin birebir ham karşılığı olsaydı 816 `train+val` CLEAN görselinin tamamına yakınının eşleşmesi beklenirdi; ancak yalnızca 32'si eşleşmiştir (`784` `train+val` CLEAN görseli için yeni 960 RAW içinde karşılık bulunmamıştır). Bu örüntü, iki kümenin aynı büyük kaynak havuzlarından (ör. binlerce Android ikonu ve 10.000 BOSSBase görüntüsü) **bağımsız/farklı alt örneklemler** olarak çekilmiş olabileceğine işaret etmektedir.
2. **Çözünürlük ve Sınıf Bileşimi Farkı:** Eski `CLEAN` içinde `590×445` (`FC_full_color`) görseli hiç yokken (`0`), yeni pakette `240` adet bulunmaktadır; buna karşılık eski `CLEAN`'de bulunan `48×48`, `512×512`, `160×160`, `32×32`, `80×80` boyutları yeni 960 RAW içinde yoktur.
3. **Yeni Deneysel Boyut (4 Yük Türü):** Eski veri setinde 3 stego sınıfı (`LSB`, `PVD`, `BPCS`) bulunurken, yeni pakette her RAW için 4 farklı yük türü (`1_Plaintext_LoremIpsum`, `2_Structured_Binary`, `3_Compressed_Zlib`, `4_Encrypted_AES256`) × 3 yöntem = `12` stego varyantı üretilmiştir.

### C. Henüz Doğrulanamayan / Eksik Kalan Kanıtlar
- **`test/CLEAN` (144 görsel) Kapsam Dışı:** Test verisine erişme yasağı nedeniyle `test/CLEAN` içindeki 144 görselin kaçının yeni 960 RAW ile bit düzlemi eşleşmesi verdiği bilinmemektedir.
- **Eski Stego Sınıflarıyla (`LSB`, `PVD`, `BPCS`) Karşılaştırma Yapılmadı:** Bu analiz yalnızca `CLEAN` sınıfını kapsamaktadır; eski `train/{LSB, PVD, BPCS}` ve `validation/{LSB, PVD, BPCS}` görsellerinin yeni paketteki `raw/` veya `stegano/` görsellerinin bit-düzlemi karşılıklarıyla örtüşüp örtüşmediği henüz incelenmemiştir.
- **Resmî Sürüm Tanımı:** Paketin Mendeley veri setinin resmî yeni/düzeltilmiş sürümü mü yoksa ek/yeniden üretilmiş bir araştırma paketi mi olduğu, yazarın açık doğrulaması olmadan yalnızca dosya verileriyle kesin olarak söylenemez.
