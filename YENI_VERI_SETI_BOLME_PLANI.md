# YENİ YAZAR VERİ PAKETİ – VERİ BÖLME (`TRAIN / VALIDATION / TEST`) PLANI

**Tarih:** 13 Aralık 2026  
**Hedef Veri Paketi:** `C:\Users\ravza\Desktop\Mendeley_Yeni_Verı_Paketi`  
**Kapsam:** `960` RAW görsel + `11.520` stego görsel (`960 × 12` = toplam `12.480` görsel)  
**Durum:** **Yalnızca Planlama Aşaması** — Hiçbir dosya taşınmamış/kopyalanmamış, yeni klasör oluşturulmamış, veri seti bölünmemiş, eğitim başlatılmamış, test görselleri incelenmemiş ve H1–H3 çıktıları değiştirilmemiştir.

---

## 1. Bölme Mimarisi ve Temel İlke (Grup Bazlı Atomik Bölme)

Yeni veri paketinde her RAW görsel için `3 yöntem (LSB, PVD, BPCS) × 4 yük türü (1_Plaintext_LoremIpsum, 2_Structured_Binary, 3_Compressed_Zlib, 4_Encrypted_AES256)` olmak üzere **12 stego varyantı** bulunmaktadır. Bu nedenle bölme birimi tekil dosya değil, **`RAW id` + tüm bağlı stego varyantları + varsa iç kopya/yakın-kopya kardeşleri (`family_id`)** olmalıdır.

### Atomik Birim Garantisi
- Her `id` (`1..960`) için toplam **13 dosya** (`1` RAW + `12` stego) tek bir ayrılmaz grup olarak ele alınır ve tamamı **aynı bölüme** (`train`, `validation` veya `test`) atanır.
- Böylece:
  1. **Cover–Stego Sızıntısı Önlenir:** Bir RAW görsel `train`'de iken stego karşılığı `validation`/`test`'e düşemez (veya tersi).
  2. **Çapraz Yöntem Sızıntısı Önlenir:** Aynı cover'ın `LSB`, `PVD` ve `BPCS` sürümleri farklı bölümlere dağılmaz.
  3. **Çapraz Payload Sızıntısı Önlenir:** Aynı cover'ın `Plaintext`, `Binary`, `Zlib` ve `Encrypted` sürümleri farklı bölümlere dağılmaz.

---

## 2. Önerilen Oranlar ve Görsel Sayıları (`70% / 15% / 15%`)

4 kaynak grubunun her birinde `240` RAW bulunduğu ve `240` sayısı `20` ile tam bölündüğü için **`70% / 15% / 15%`** oranı hiçbir yuvarlama artığı olmaksızın tam sayı dağılımı vermektedir; ayrıca önceki Mendeley veri setindeki `672 / 144 / 144` kapak/sınıf ölçeğiyle de birebir uyumludur.

### A. Genel Bölüm Sayıları

| Bölüm | Oran | RAW Görsel (`id`) | Her Yöntem (`LSB`/`PVD`/`BPCS`) | Her `(Yöntem × Payload)` Hücresi | Toplam Stego (`×12`) | Bölüm Toplam Görsel (`×13`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`train`** | **%70** | **672** | `2.688` | `672` | **8.064** | **8.736** |
| **`validation`** | **%15** | **144** | `576` | `144` | **1.728** | **1.872** |
| **`test`** | **%15** | **144** | `576` | `144` | **1.728** | **1.872** |
| **Genel Toplam** | **%100** | **960** | **`3.840`** | **`960`** | **11.520** | **12.480** |

### B. Kaynak Gruplarına (`domain`) Göre Dağılım

| Kaynak Grubu (`domain`) | `train` RAW / Stego / Toplam | `validation` RAW / Stego / Toplam | `test` RAW / Stego / Toplam | Genel Toplam |
| :--- | :---: | :---: | :---: | :---: |
| `SSC_android_icon` | `168` / `2.016` / `2.184` | `36` / `432` / `468` | `36` / `432` / `468` | `240` / `2.880` / `3.120` |
| `BCC_pokemon` | `168` / `2.016` / `2.184` | `36` / `432` / `468` | `36` / `432` / `468` | `240` / `2.880` / `3.120` |
| `Gray` | `168` / `2.016` / `2.184` | `36` / `432` / `468` | `36` / `432` / `468` | `240` / `2.880` / `3.120` |
| `FC_full_color` | `168` / `2.016` / `2.184` | `36` / `432` / `468` | `36` / `432` / `468` | `240` / `2.880` / `3.120` |
| **Toplam** | **`672` / `8.064` / `8.736`** | **`144` / `1.728` / `1.872`** | **`144` / `1.728` / `1.872`** | **`960` / `11.520` / `12.480`** |

---

## 3. Alt-Katman (`stratum` ve Çözünürlük) Koruma Planı

Kaynak grupları içindeki alt dağılımların da bölümler arasında dengeli kalması için katmanlı grup ataması uygulanmalıdır:

1. **`FC_full_color` (`8 balık türü × 30 = 240` RAW):**
   - Her balık türünden (`30` RAW) `train`'e **21** (`%70`), `validation` ve `test`'e ise **4 veya 5** (`4` tür `21/5/4`, `4` tür `21/4/5`) atanarak her bölümde toplam **`168 / 36 / 36`** ve tüm balık türlerinin her bölümde temsili sağlanır.
   - *Özel Kısıt:* `id=805` (`Horse_Mackerel__00719.png`) ve `id=834` (`Red_Mullet__00719.png`) birebir MD5 kopyası olduğu için aynı bölüme (tercihen `train` veya tekilleştirilerek) yerleştirilmelidir.
2. **`SSC_android_icon` (Karışık çözünürlüklü `240` RAW):**
   - `64×64` (`121` adet): yaklaşık `85 / 18 / 18`
   - `128×128` (`110` adet): yaklaşık `77 / 17 / 16`
   - Nadir çözünürlükler (`256×256`: 3, `96×96`: 2, `100×100`: 2, `60×60`: 1, `200×200`: 1 — toplam `9` adet): Tamamının tek bir doğrulama/test bölümüne yığılmaması için orantılı dağıtılır (`~6 / ~1–2 / ~1–2`; özellikle 3 adet `256×256` görselin her bölüme 1'er adet veya `train`'e 1–2 adet düşecek biçimde dengelenmesi önerilir).
3. **`BCC_pokemon` (`240` RAW, tamamı `256×256`) ve `Gray` (`240` RAW, tamamı `256×256`):**
   - Çözünürlük tek tip (`256×256`) olduğu için aile birleştirmesi (DSU) sonrasında doğrudan `168 / 36 / 36` hedeflenir.

---

## 4. Veri Sızıntısını Önleme Önlemleri

Salt `id` bazlı bölme tek başına tüm sızıntıyı önlemez; 960 RAW üzerinde yapılan ön taramada iç kopya ve yakın-kopya çiftleri tespit edilmiştir. Bölme betiği çalıştırılmadan önce aşağıdaki önlemler zorunlu kılınmalıdır:

### A. DSU (Ayrık Küme) ile `family_id` Oluşturma
Bölme işlemi doğrudan `id` yerine aşağıdaki ilişkileri tek bileşende (`family_id`) birleştiren graf üzerinden yapılmalıdır:
1. **Kesin Birebir MD5 Kopya Kuralı (`1` çift):**
   - `id=805` (`raw/FC_full_color/085__Horse_Mackerel__00719.png`) ↔ `id=834` (`raw/FC_full_color/114__Red_Mullet__00719.png`).
   - *Uygulama Seçeneği:* İki dosyadan biri tekilleştirme amacıyla analiz dışı bırakılabilir veya ikisi birden tek `family_id` altında aynı bölüme (`train` önerilir) kilitlenir.
2. **Algısal Benzerlik (`pHash ≤ 6`) Kuralı (`7` çift toplam):**
   - `pHash = 0` ikizi: `id=121` (`output_icon_4161.png`) ↔ `id=122` (`output_icon_4175.png`) (`SSC_android_icon`).
   - `pHash = 6` Pokemon form çifti: `id=418` (`585-spring.png`) ↔ `id=419` (`585-summer.png`) (`BCC_pokemon`).
   - `pHash = 6` Balık çiftleri (`FC_full_color`): `(734, 924)`, `(878, 884)`, `(892, 894)`, `(893, 895)`.
   - `pHash = 0` MD5 çifti: `(805, 834)`.
3. **Pokemon Çoklu-Form Kök Kardeşleri (Önerilen Ek Koruma, `8` karakter kökü / `18` görsel):**
   - `BCC_pokemon` dosya adlarındaki aynı Pokemon kimliğine ait farklı formlar (`150` & `150-mega-y`, `212` & `212-mega`, `386-attack/defense/normal/speed`, `421-overcast/sunshine`, `422-east/west`, `487-altered/origin`, `585-spring/summer`, `720` & `720-unbound`) aynı `family_id` içinde tutulmalıdır; böylece aynı karakterin farklı varyantlarının `train` ve `test` arasında sızıntı yaratması engellenir.

### B. Eski Veri Seti (`DATASET_SPLIT`) İle Çapraz-Paket Kontaminasyonu Önlemi
- Önceki karşılaştırmada yeni paketteki `960` RAW görselin `32` tanesinin (`SSC_android_icon`: 9, `BCC_pokemon`: 10, `Gray`: 13) `DATASET_SPLIT` içindeki `train/CLEAN` (`27`) ve `validation/CLEAN` (`5`) görsellerinin birebir 8-bit kaynağı olduğu saptanmıştır (`test/CLEAN` hariç).
- Eski veri seti deneyleriyle veya öznitelik çıkarımlarıyla karşılaştırma yapılacaksa, bu bilinen `32` RAW kimliğinin `test` bölümüne atanmaması (tercihen `train` bölümüne sabitlenmesi) önerilir.

### C. Manifest-Öncelikli ve Kilitli Protokol
1. **Önce Deterministik Manifest (`seed=42`):** Fiziksel dosya kopyalama/taşıma yapılmadan önce tüm `12.480` dosya yolunu (`id`, `family_id`, `domain`, `stratum`, `role=raw|stego`, `method`, `payload`, `split`) içeren tek bir `yeni_paket_split_manifest.csv` üretilir.
2. **Bölme Sonrası Zorunlu 5 Doğrulama Kapısı:**
   - **Ayrıklık Kapısı:** `train`, `validation` ve `test` arasında `id`, `family_id` ve dosya `MD5` kesişimi **0** olmalıdır.
   - **Tamlık Kapısı:** Her `id` için `13` dosyanın (`1` RAW + `12` stego) tamamı aynı `split` değerine sahip olmalıdır (`kısmi bölünmüş id = 0`).
   - **Katman Dengesi Kapısı:** Her `domain` tam `168 / 36 / 36` RAW dağılımını korumalıdır.
   - **Yakın-Kopya Kapısı:** Tüm `pHash ≤ 6` çiftlerinin split dışı kenar sayısı **0** olmalıdır.
   - **Test İzolasyonu:** `test` bölümüne ait `144` RAW + `1.728` stego (`1.872` görsel), model geliştirme ve hiperparametre ayarı tamamlanana kadar kesinlikle kapalı tutulmalı; Colab/eğitim paketlerine yalnızca `train` ve `validation` dahil edilmelidir.
3. **Eğitim İkili Sınıf Dengesi Notu:** `train` içinde `672` RAW'a karşılık `8.064` stego (`1:12`) bulunacağından, eğitim sırasında sınıf ağırlığı veya her epoch/batch'te `train` içinden dengeli alt-örnekleme planlanmalıdır (bu dengeleme yalnızca `train` içinde yapılmalı, `validation` ve `test` dağılımı bozulmamalıdır).
