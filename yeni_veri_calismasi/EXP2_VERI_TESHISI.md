# DENEY 2 ÖNCESİ AŞAMA 1 VERİ TEŞHİSİ RAPORU (`EXP2_VERI_TESHISI.md`)

**Tarih:** 13 Aralık 2026  
**İncelenen Veri Kümesi:** `C:\Users\ravza\Desktop\Mendeley_Yeni_Verı_Paketi` (`yeni_paket_manifest_train_val.csv` üzerinden yalnızca `train` + `validation`)  
**Kapsam:** `816` RAW + `9.792` STEGO = **`10.608` görsel** (`>=64×64` olanlar: `815` RAW + `9.780` STEGO = `10.595` görsel; `<64×64`: `1` adet `60×60` RAW `id=195` + `12` STEGO)  
**Sınır Kontrolleri:** Tamamen salt okunurdur. `test` verisine erişilmemiştir (`0` test görseli). Yeni eğitim başlatılmamış, mevcut Deney 1, Deney 2 MIL kodları (`exp2_mil_raw_vs_stego/`) ve H1–H3 çıktıları değiştirilmemiştir.

---

## 1. Piksel Değerlerinin Gerçek Aralığı (`10.608` Görsel)

| Kontrol | Sonuç |
| :--- | :--- |
| İncelenen görsel sayısı | **`10.608`** (`816` RAW + `9.792` STEGO) |
| Veri tipi (`dtype`) | **`uint8`** (`10.608 / 10.608` — %100) |
| Global piksel değer aralığı | **`0 .. 255`** (orijinal 8-bit tam tonlu piksel uzayı; `100%` `RGB`) |
| `64×64`'ten küçük görseller | Yalnızca `1` RAW (`id=195`, `SSC_android_icon`, `60×60`) + `12` STEGO (`train` içinde) |

---

## 2. RAW–STEGO Değişim Oranları (Yöntem ve Payload Bazında, `N = 816` Çift / Satır)

| Yöntem | Payload Türü | Değişen Piksel % (`ort / medyan`) | Değişen Kanal Elemanı % (`ort`) | Ortalama Mutlak Fark `\|stego - raw\|` (`[0..255]`) | İşaretli Fark Aralığı (`[min..max]`) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **LSB** | `1_Plaintext_LoremIpsum` | `%8,441` / `%2,696` | `%4,647` | `0,0465` | `[-1..+1]` |
| **LSB** | `2_Structured_Binary` | `%5,062` / `%1,494` | `%3,155` | `0,0315` | `[-1..+1]` |
| **LSB** | `3_Compressed_Zlib` | `%8,493` / `%2,739` | `%4,833` | `0,0483` | `[-1..+1]` |
| **LSB** | `4_Encrypted_AES256` | `%8,393` / `%2,704` | `%4,818` | `0,0482` | `[-1..+1]` |
| **PVD** | `1_Plaintext_LoremIpsum` | `%4,305` / `%1,506` | `%3,337` | `0,0773` | `[-15..+15]` |
| **PVD** | `2_Structured_Binary` | `%3,106` / `%0,942` | `%2,317` | `0,0656` | `[-15..+15]` |
| **PVD** | `3_Compressed_Zlib` | `%4,303` / `%1,511` | `%3,363` | `0,0813` | `[-15..+15]` |
| **PVD** | `4_Encrypted_AES256` | `%4,302` / `%1,511` | `%3,333` | `0,0813` | `[-15..+15]` |
| **BPCS** | `1_Plaintext_LoremIpsum` | `%3,175` / `%1,109` | `%2,570` | `0,2189` | `[-255..+255]` |
| **BPCS** | `2_Structured_Binary` | `%2,888` / `%1,067` | `%2,385` | `0,2092` | `[-255..+238]` |
| **BPCS** | `3_Compressed_Zlib` | `%3,382` / `%1,149` | `%2,641` | `0,2019` | `[-253..+255]` |
| **BPCS** | `4_Encrypted_AES256` | `%3,380` / `%1,149` | `%2,643` | `0,1998` | `[-255..+252]` |

- **Önemli Not:** Küçük ikonlarda (`64×64` ve `128×128`) payload görselin önemli bir oranını etkilerken (`SSC_android_icon` ort. piksel değişimi: `LSB` `%24,81`, `PVD` `%12,92`, `BPCS` `%10,27`), büyük görsellerde (`FC_full_color` `590×445`) değişim oranı **`LSB` `%0,640`**, **`PVD` `%0,349`**, **`BPCS` `%0,241`** düzeyindedir.

---

## 3. Mevcut 9 Deterministik Yama (`det9`) ile `Stride=64` Yoğun Çıkarımın Karşılaştırması

### A. Çözünürlüğe Göre Geometrik Alan Kapsama Oranları

| Çözünürlük | `det9` Yama Sayısı / Alan % | `Stride=64` (Sıkı `range`) Yama / Alan % | `Stride=64` (Kenar-Hizalı) Yama / Alan % |
| :--- | :---: | :---: | :---: |
| `64×64` | `1` / `%100,00` | `1` / `%100,00` | `1` / `%100,00` |
| `96×96` | `9` / `%100,00` | `1` / `%44,44` | `4` / `%100,00` |
| `100×100` | `9` / `%100,00` | `1` / `%40,96` | `4` / `%100,00` |
| `128×128` | `9` / `%100,00` | `4` / `%100,00` | `4` / `%100,00` |
| `200×200` | `9` / `%92,16` | `9` / `%92,16` | `16` / `%100,00` |
| `256×256` | `9` / **`%56,25`** | `16` / `%100,00` | `16` / `%100,00` |
| `590×445` | `9` / **`%14,04`** | `54` / `%84,24` | `70` / `%100,00` |

### B. Değişen Pikselleri Yakalama Oranı (Yöntem ve Payload Bazında, `N = 815` `>=64px` Görsel / Satır)

| Yöntem | Payload | `det9` Piksel Yakalama (`ort`) | `det9` Aktif Yama (`>64px`, `ort / med`) | `Stride=64` Sıkı Yakalama (`ort`) | `Stride=64` Kenar-Hizalı (`ort`) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **LSB** | `1_Plaintext_LoremIpsum` | `%70,34` (`>64px`: `%66,05`) | `3,02 / 9` (`med 3,0`, `min 3`, `max 6`) | `%99,32` | `%100,00` |
| **LSB** | `2_Structured_Binary` | `%70,76` (`>64px`: `%66,53`) | `3,02 / 9` (`med 3,0`, `min 3`, `max 6`) | `%99,37` | `%100,00` |
| **LSB** | `3_Compressed_Zlib` | `%70,61` (`>64px`: `%66,36`) | `3,02 / 9` (`med 3,0`, `min 3`, `max 6`) | `%99,34` | `%100,00` |
| **LSB** | `4_Encrypted_AES256` | `%70,45` (`>64px`: `%66,17`) | `3,02 / 9` (`med 3,0`, `min 3`, `max 6`) | `%99,32` | `%100,00` |
| **PVD** | `1_Plaintext_LoremIpsum` | `%72,51` (`>64px`: `%68,53`) | `3,02 / 9` (`med 3,0`, `min 3`, `max 6`) | `%97,96` | `%100,00` |
| **PVD** | `2_Structured_Binary` | `%71,73` (`>64px`: `%67,64`) | `3,02 / 9` (`med 3,0`, `min 3`, `max 6`) | `%98,15` | `%100,00` |
| **PVD** | `3_Compressed_Zlib` | `%72,47` (`>64px`: `%68,49`) | `3,02 / 9` (`med 3,0`, `min 3`, `max 6`) | `%97,95` | `%100,00` |
| **PVD** | `4_Encrypted_AES256` | `%72,54` (`>64px`: `%68,57`) | `3,02 / 9` (`med 3,0`, `min 3`, `max 6`) | `%97,97` | `%100,00` |
| **BPCS** | `1_Plaintext_LoremIpsum` | `%65,94` (`>64px`: `%61,01`) | **`1,60 / 9`** (`med 1,0`, **`min 0`**, `max 9`) | `%99,81` | `%100,00` |
| **BPCS** | `2_Structured_Binary` | `%65,94` (`>64px`: `%61,02`) | **`1,60 / 9`** (`med 1,0`, **`min 0`**, `max 9`) | `%99,81` | `%100,00` |
| **BPCS** | `3_Compressed_Zlib` | `%65,93` (`>64px`: `%61,01`) | **`1,60 / 9`** (`med 1,0`, **`min 0`**, `max 9`) | `%99,82` | `%100,00` |
| **BPCS** | `4_Encrypted_AES256` | `%65,94` (`>64px`: `%61,02`) | **`1,60 / 9`** (`med 1,0`, **`min 0`**, `max 9`) | `%99,82` | `%100,00` |

- **Genel Yöntem Ortalamaları (`det9` vs `Stride=64` Sıkı vs Kenar-Hizalı):**
  - `LSB`: `%70,54` vs `%99,34` vs `%100,00`
  - `PVD`: `%72,31` vs `%98,01` vs `%100,00`
  - `BPCS`: `%65,94` vs `%99,82` vs `%100,00`
- **Kaynak Grubu Etkisi (`FC_full_color` `590×445`):** `det9` alanı yalnızca `%14,04` olduğu için `FC_full_color` grubunda `det9` piksel yakalama oranı `LSB` için **`%31,18`**, `PVD` için **`%39,96`**, `BPCS` için ise yalnızca **`%21,87`** (ortalama **`0,50 / 9`** aktif yama!) düzeyinde kalmaktadır.

---

## 4. Hiçbir Seçilmiş Yamada Değişiklik Bulunmayan ("Görünmez") STEGO Görselleri

### Kritik Bulgu: `det9` Altında **448 BPCS Görseli** Tamamen Görünmezdir (`0` Piksel Farkı)

| Yöntem | `det9` Sıfır-Değişim (`N=3.260`) | Payload Kırılımı (`det9`) | `Stride=64` Sıkı Sıfır-Değişim | `Stride=64` Kenar-Hizalı Sıfır-Değişim |
| :--- | :---: | :---: | :---: | :---: |
| **LSB** | **`0`** (`%0,00`) | `0 / 0 / 0 / 0` | **`0`** | **`0`** |
| **PVD** | **`0`** (`%0,00`) | `0 / 0 / 0 / 0` | **`0`** | **`0`** |
| **BPCS** | **`448`** (**`%13,74`**) | `112 / 112 / 112 / 112` | **`0`** | **`0`** |

#### `448` Görünmez `BPCS` Görselinin Kaynak Grubu Dağılımı (`det9` için):
- **`FC_full_color` (`590×445`):** **`404 / 816`** (**`%49,51`** — `101` farklı RAW balık görselinin tüm `4` payload'lı BPCS sürümü! `det9` yalnızca `%14,04` köşe/kenar/orta yamalarını aldığı ve bu görsellerin karmaşık dokulu bölgeleri `det9` ızgara kutularının dışında kaldığı için bu `404` STEGO görseli tüm 9 yamada RAW ile %100 aynıdır).
- **`BCC_pokemon` (`256×256`):** **`28 / 816`** (`7` RAW × `4` payload; ör. `013__BCC__123.png`).
- **`Gray` (`256×256`):** **`12 / 816`** (`3` RAW × `4` payload; ör. `050__Gray__2682.png`).
- **`SSC_android_icon`:** **`4 / 816`** (`1` adet `256×256` RAW `id=87` × `4` payload).

> **Sonuç:** `det9` (9 deterministik yama) kullanıldığında `BPCS` görsellerinin `%13,74`'ü (`FC_full_color` `BPCS` görsellerinin ise neredeyse yarısı olan `%49,51`'i) MIL havuzlama yöntemi ne olursa olsun model için **RAW ile piksel-birebir özdeştir**. `stride=64` yoğun çıkarıma geçildiğinde ise görünmez STEGO sayısı tüm yöntem ve payload'larda **0**'a düşmektedir.

---

## 5. `Max`, `Top-k` ve `LogSumExp` Pooling Yöntemlerinin `1` ve `9` Yamalı Bag'lerde Oluşturacağı Yanlılıklar

Veri kümesinde `64×64` görseller **`K = 1`** yama, `>64×64` görseller **`K = 9`** yama üretmektedir (`train`: `1.092` `K=1` vs `7.631` `K=9`; `val`: `247` `K=1` vs `1.625` `K=9`). Üstelik `K=9` STEGO görsellerinde aktif yama sayısı `LSB/PVD`'de **`3/9`**, `BPCS`'de medyan **`1/9`** (`FC_full_color` ort. **`0,50/9`**)'dur. Bu yapısal asimetri üç pooling yönteminde farklı yanlılıklara yol açar:

1. **`Max` Pooling ($s_{\text{bag}} = \max_{k=1..K} s_k$):**
   - *Pozitif Yön:* Temiz kalan `6–8` yamanın aktif `1–3` yamayı bastırmasını engeller (`BPCS`'deki `1/9` seyreklikle teorik olarak uyumludur).
   - *`1` vs `9` Yanlılığı:* `K=9` bir RAW (`y=0`) görseli yanlış-pozitif üretmek için `9` bağımsız fırsat taşırken, `K=1` (`64×64`) RAW görseli yalnızca `1` fırsat taşır ($P_{\text{FP}}(K=9) \approx 1 - (1 - p)^9$). Bu nedenle `K=9` RAW görsellerinde **yanlış-pozitif oranı (`RAW` false-positive rate)** `K=1` RAW görsellerine göre sistematik olarak şişmeye eğilimlidir; öte yandan eğitim kaybı `K=9` RAW `max`'ını aşağı itmek için genel skoru negatife kaydırırsa **`K=1` (`64×64`) STEGO recall'u düşebilir**.
   - *Ek Risk:* Yalnızca kazanan `1` yama üzerinden gradyan aktığı için, özellikle ilk katmanda yüksek geçirgen filtre yokken model erken epoch'larda gürültülü bir köşe/doku yamasını sürekli `max` seçerek kilitlenebilir.

2. **`Top-k` Ortalama Pooling ($s_{\text{bag}} = \frac{1}{m}\sum_{j=1}^{m} s_{(j)},\ m=\min(k, K)$):**
   - *`1` vs `9` Yanlılığı ve Yöntem Asimetrisi:*
     - `K=1` için $m=1$ iken `K=9` için sabit $k \ge 2$ kullanıldığında: `LSB` ve `PVD`'de tam `3/9` yama değiştiği için $k=3$ uyumludur; ancak **`BPCS`'de aktif yama medyanı `1/9` olduğu için $k=3$ ortalamaya `2` adet tamamen temiz yama katar ve BPCS sinyalini %67 seyreltir**.
     - Ayrıca `K=9` için en büyük `k` skorun ortalaması ile `K=1`'deki tek skorun istatistiksel dağılımı (sıra istatistiği beklentisi ve varyansı) farklıdır.

3. **`LogSumExp` (LSE) Pooling:**
   - **Normalizasyonsuz LSE ($s_{\text{bag}} = \tau \log \sum_{k=1}^K \exp(s_k / \tau)$):**
     - Sabit/nötr skorlu ($s_k = c$) yamalar için dahi `K=9` bag'i `K=1` bag'inden **tam $\tau \ln 9 \approx 2,197\tau$ daha yüksek skor** alır (`stride=64` `590×445` `K=70` için $\tau \ln 70 \approx 4,248\tau$!).
     - Bu matematiksel kayma, `K=1` vs `K=9` (veya `stride=64` ile değişken `K`) arasında **doğrudan boyut/yama-sayısı yanlılığı** yaratır (`K=9` → STEGO, `K=1` → RAW yönünde).
   - **Normalize Mean-LSE ($s_{\text{bag}} = \tau \log \left(\frac{1}{K}\sum_{k=1}^K \exp(s_k / \tau)\right)$):**
     - Sabit $c$ durumunda $K$'den bağımsızdır; ancak yalnızca `1/9` yama aktifken (`BPCS`) tek yüksek skor $\tau \ln 9 \approx 2,197\tau$ kadar zayıflatılır. (`stride=64` `K=70` için $\tau \ln 70 \approx 4,248\tau$ kadar bastırma oluşur; dolayısıyla `stride=64` ile `Mean-LSE` kullanılırsa büyük `590×445` görsellerdeki lokal stego izleri ciddi biçimde ezilir.)

---

## 6. Teşhis Sonucu Özet Çıkarım (Eğitim Başlatmadan)

1. **Mevcut MIL (`exp2_mil_raw_vs_stego`) için Bilinen Yapısal Kısıt:** Mevcut `det9` koordinatlarıyla korunan Deney 2 MIL kodu `LSB` ve `PVD` için `0` görünmez görsele sahiptir ve Deney 1'deki `%65,40` `LSB`/`PVD` etiket gürültüsünü temiz şekilde ortadan kaldırır; ancak **`BPCS` görsellerinin `448` adedinde (`FC_full_color`'ın `%49,51`'i)** `det9` içinde hiç değişiklik bulunmadığı bu teşhisle kanıtlanmıştır.
2. **`Stride=64` Geçişinin Etkisi:** `stride=64` (özellikle kenar-hizalı) tüm yöntemlerde görünmez STEGO sayısını `448 → 0`'a düşürür; ancak `590×445`'te `70` yamaya çıktığı için bellek/hesap maliyeti ve `K=1..70` değişken bag boyutu yanlılığı (`LSE` veya `Max` FP şişmesi) dikkatle yönetilmelidir.
3. **Sinyal Genliği Gerçeği:** `8-bit` piksel uzayında ortalama mutlak farkın `LSB` için `0,03–0,05 / 255` düzeyinde olduğu tekrar doğrulanmıştır; sonraki aşamalarda yüksek geçirgen ön filtre (`SRM` / `KV`) gereksinimi bu ölçümle de uyumludur.
