# YENİ YAZAR VERİ PAKETİ – TAM ÖN DOĞRULAMA RAPORU

**Tarih:** 13 Aralık 2026  
**İncelenen Klasör:** `C:\Users\ravza\Desktop\Mendeley_Yeni_Verı_Paketi`  
**Referans Eşleme Dosyası:** `C:\Users\ravza\Desktop\Mendeley_Yeni_Verı_Paketi\mapping_raw_to_stegano.csv`  
**Kapsam ve Sınırlar:** Bu çalışma yalnızca yeni yazar veri paketinin tamamı (**960 RAW + 11.520 stego = 12.480 PNG görseli**) üzerinde salt okunur bütünlük, metadata ve piksel farkı doğrulamasıdır. Hiçbir görsel değiştirilmemiş/dönüştürülmemiş, eğitim başlatılmamış, `DATASET_SPLIT/test/` verisine erişilmemiş ve mevcut H1–H3 çıktıları ile `PROJE_DURUM.md` dosyasına dokunulmamıştır.

---

## 1. Genel Doğrulama Tablosu

| Kontrol Kalemi | Beklenen / Kapsam | Gözlemlenen Sonuç | Durum |
| :--- | :---: | :---: | :---: |
| CSV veri satırı (`mapping_raw_to_stegano.csv`) | 960 RAW satırı | **960** satır (geniş format: 960 × 12 = 11.520 eşleştirme) | Tam Uyum |
| Disk üzerindeki `raw/` dosya sayısı | 960 `.png` | **960** `.png` (eksik: **0**, fazla: **0**) | Tam Uyum |
| Disk üzerindeki `stegano/` dosya sayısı | 11.520 `.png` | **11.520** `.png` (eksik: **0**, fazla: **0**) | Tam Uyum |
| Dosya okunabilirliği (Pillow açma + `asarray`) | 12.480 görsel | **12.480 / 12.480** okunabilir (hata: **0**) | Tam Uyum |
| Dosya adı eşleşmesi (`filename` vs RAW & 12 stego) | 12.480 görsel | **0** uyuşmazlık | Tam Uyum |
| Boyut eşleşmesi (CSV `width×height` vs disk & RAW–stego) | 12.480 görsel / 11.520 çift | **0** uyuşmazlık | Tam Uyum |
| Gerçek piksel renk modu (`im.mode`) | — | **12.480 / 12.480** tamamı `RGB` (3 kanal) | Tek Tip `RGB` |
| CSV `native_mode` ile diskteki `im.mode` uyumu | 12.480 görsel | **3.120** uyum (`FC_full_color`), **9.360** tutarsızlık (`RGBA`/`L` → `RGB`) | Tutarsızlık Var |
| Yalnızca `{0, 255}` değerlerinden oluşan görsel | 12.480 görsel | **0 / 12.480** (RAW: **0**, Stego: **0**) | Tamamı 8-bit Tonlu |
| Birebir özdeş (0 fark) RAW–stego çifti | 11.520 çift | **0 / 11.520** (her çiftte piksel değişikliği var) | Tam Ayrım |

---

## 2. Kaynak Gruplarına Göre Sonuçlar

| Kaynak Grubu (`domain`) | RAW Adet | Stego Adet | CSV `native_mode` | Gerçek Mod | RAW Benzersiz Piksel (`min / medyan / ort / max`) | Stego Benzersiz Piksel (`min / medyan / ort / max`) | `{0,255}` Yalnızca |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `SSC_android_icon` | 240 | 2.880 | `RGBA` | `RGB` | `35 / 220,5 / 205,15 / 256` | `35 / 228,0 / 211,19 / 256` | `0 / 3.120` |
| `BCC_pokemon` | 240 | 2.880 | `RGBA` | `RGB` | `213 / 256,0 / 254,50 / 256` | `214 / 256,0 / 254,70 / 256` | `0 / 3.120` |
| `Gray` | 240 | 2.880 | `L` | `RGB` | `63 / 242,5 / 220,63 / 256` | `63 / 243,0 / 221,19 / 256` | `0 / 3.120` |
| `FC_full_color` | 240 | 2.880 | `RGB` | `RGB` | `255 / 256,0 / 255,996 / 256` | `255 / 256,0 / 255,997 / 256` | `0 / 3.120` |
| **Toplam** | **960** | **11.520** | — | **`RGB` (%100)** | — | — | **`0 / 12.480`** |

### `Gray` Grubu Kanal Eşitliği (`R == G == B`) Değişimi
- **RAW (`240` görsel):** Tüm `Gray` RAW görselleri disk üzerinde 3 kanallı `RGB` olarak kaydedilmiş olmasına rağmen **240 / 240 (%100)** görselin tamamında piksel bazlı `R == G == B` oranı tam olarak **`1,000000`** bulunmuştur (sıfır istisna).
- **Stego (`2.880` görsel):** Tüm stego yöntemlerinde R, G ve B kanalları bağımsız değiştirildiği için `R == G == B` eşitliği **2.880 / 2.880 (%100)** görselin tamamında bozulmuştur; ayrıca `Gray` grubundaki 2.880 stego çiftinin **0 tanesinde** `R_fark_sayısı == G_fark_sayısı == B_fark_sayısı` eşitliği görülmüştür.

| Yöntem / Yük (`Gray`, N=240 her hücre) | `R == G == B` Oranı (`min / medyan / ort / max`) | Ortalama Değişen Kanal Piksel Sayısı (`R / G / B`) |
| :--- | :---: | :---: |
| **LSB (Genel, N=960)** | `0,975052 / 0,976723 / 0,979563 / 0,989761` | `1.036,1 / 1.035,6 / 1.034,6` |
| — `1_Plaintext_LoremIpsum` | `0,975052 / 0,975052 / 0,975052 / 0,975052` | — |
| — `2_Structured_Binary` | `0,989746 / 0,989761 / 0,989754 / 0,989761` | — |
| — `3_Compressed_Zlib` | `0,976532 / 0,976532 / 0,976532 / 0,976532` | — |
| — `4_Encrypted_AES256` | `0,976913 / 0,976913 / 0,976913 / 0,976913` | — |
| **PVD (Genel, N=960)** | `0,984772 / 0,986626 / 0,987795 / 0,993256` | `732,5 / 731,8 / 730,5` |
| — `1_Plaintext_LoremIpsum` | `0,984772 / 0,985878 / 0,986170 / 0,989685` | — |
| — `2_Structured_Binary` | `0,991867 / 0,992249 / 0,992301 / 0,993256` | — |
| — `3_Compressed_Zlib` | `0,985016 / 0,986107 / 0,986371 / 0,989731` | — |
| — `4_Encrypted_AES256` | `0,985046 / 0,986061 / 0,986340 / 0,989700` | — |
| **BPCS (Genel, N=960)** | `0,976761 / 0,992767 / 0,991871 / 0,997513` | `567,9 / 544,5 / 526,9` |
| — `1_Plaintext_LoremIpsum` | `0,984482 / 0,992912 / 0,992463 / 0,995987` | — |
| — `2_Structured_Binary` | `0,987320 / 0,995644 / 0,995165 / 0,997513` | — |
| — `3_Compressed_Zlib` | `0,976761 / 0,990807 / 0,989923 / 0,995117` | — |
| — `4_Encrypted_AES256` | `0,976898 / 0,990807 / 0,989932 / 0,995132` | — |

---

## 3. LSB / PVD / BPCS Piksel Farkı Karşılaştırması

### A. Yöntem Bazlı Genel Özet (`stego - raw`, N = 3.840 çift / yöntem)

| Yöntem | Değişen Piksel Sayısı (`min / medyan / ort / max`) | Değişen Piksel % (`min / medyan / ort / max`) | Fark Aralığı (`[min..max]`) | Sadece Pozitif (`>0`) | Sadece Negatif (`<0`) | Çift Yönlü (`<0` & `>0`) | Sıfır Fark |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **LSB** | `770 / 1.775,0 / 1.626,7 / 1.955` | `%0,45 / %2,70 / %7,57 / %49,83` | `[-1..+1]` (`0` adet `±1` dışı) | `500` (`%13,02`) | `8` (`%0,21`) | `3.332` (`%86,77`) | `0` |
| **PVD** | `532 / 958,0 / 892,7 / 1.040` | `%0,20 / %1,47 / %3,99 / %26,06` | `[-15..+15]` | `679` (`%17,68`) | `0` (`%0,00`) | `3.161` (`%82,32`) | `0` |
| **BPCS** | `314 / 658,0 / 698,5 / 1.848` | `%0,14 / %1,11 / %3,17 / %33,11` | `[-255..+255]` | `0` (`%0,00`) | `0` (`%0,00`) | `3.840` (`%100,00`) | `0` |

### B. Yöntem × Kaynak Grubu Dağılımı ve PVD / LSB İşaret Profili (N = 960 çift / hücre)

| Yöntem | Kaynak Grubu | Değişen Piksel (`min / medyan / ort / max`) | Değişen % (`min / ort / max`) | Fark Aralığı | Sadece Pozitif (`>0`) | Sadece Negatif (`<0`) | Çift Yönlü |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **LSB** | `SSC_android_icon` | `775 / 1.771,5 / 1.589,0 / 1.864` | `%1,18 / %24,70 / %49,83` | `[-1..+1]` | `96` (`%10,00`) | `0` | `864` |
| **LSB** | `BCC_pokemon` | `770 / 1.764,0 / 1.531,4 / 1.817` | `%1,17 / %2,34 / %2,77` | `[-1..+1]` | `404` (`%42,08`) | `0` | `556` |
| **LSB** | `Gray` | `934 / 1.793,0 / 1.705,1 / 1.955` | `%1,43 / %2,60 / %2,98` | `[-1..+1]` | `0` | `8` (`%0,83`) | `952` |
| **LSB** | `FC_full_color` | `1.186 / 1.778,0 / 1.681,1 / 1.852` | `%0,45 / %0,64 / %0,71` | `[-1..+1]` | `0` | `0` | `960` |
| **PVD** | `SSC_android_icon` | `535 / 896,0 / 853,1 / 1.037` | `%0,82 / %12,87 / %26,06` | `[-15..+15]` | `102` (`%10,63`) | `0` | `858` |
| **PVD** | `BCC_pokemon` | `532 / 992,0 / 888,5 / 1.028` | `%0,81 / %1,36 / %1,57` | `[-15..+15]` | `374` (`%38,96`) | `0` | `586` |
| **PVD** | `Gray` | `610 / 921,0 / 913,7 / 1.040` | `%0,93 / %1,39 / %1,59` | `[-15..+15]` | `0` (`%0,00`) | `0` | `960` |
| **PVD** | `FC_full_color` | `535 / 994,0 / 915,6 / 1.028` | `%0,20 / %0,35 / %0,39` | `[-15..+15]` | `203` (`%21,15`) | `0` | `757` |
| **BPCS** | `SSC_android_icon` | `314 / 626,0 / 667,4 / 1.848` | `%0,75 / %10,17 / %33,11` | `[-205..+254]` | `0` | `0` | `960` |
| **BPCS** | `BCC_pokemon` | `347 / 805,0 / 831,2 / 1.631` | `%0,53 / %1,27 / %2,49` | `[-255..+255]` | `0` | `0` | `960` |
| **BPCS** | `Gray` | `315 / 603,0 / 664,8 / 1.784` | `%0,48 / %1,01 / %2,72` | `[-255..+244]` | `0` | `0` | `960` |
| **BPCS** | `FC_full_color` | `377 / 629,0 / 630,4 / 1.015` | `%0,14 / %0,24 / %0,39` | `[-183..+165]` | `0` | `0` | `960` |

### C. Yöntem × Yük Türü (Payload) Özeti (N = 960 çift / hücre)

| Yöntem | Yük Türü | Değişen Piksel (`min / medyan / ort / max`) | Fark Aralığı | Sadece Pozitif / Sadece Negatif / Çift Yönlü |
| :--- | :--- | :---: | :---: | :---: |
| **LSB** | `1_Plaintext_LoremIpsum` | `1.736 / 1.778,0 / 1.789,4 / 1.943` | `[-1..+1]` | `125 / 2 / 833` |
| **LSB** | `2_Structured_Binary` | `770 / 1.226,5 / 1.141,3 / 1.955` | `[-1..+1]` | `125 / 2 / 833` |
| **LSB** | `3_Compressed_Zlib` | `1.756 / 1.795,0 / 1.797,5 / 1.852` | `[-1..+1]` | `125 / 2 / 833` |
| **LSB** | `4_Encrypted_AES256` | `1.753 / 1.775,0 / 1.778,4 / 1.825` | `[-1..+1]` | `125 / 2 / 833` |
| **PVD** | `1_Plaintext_LoremIpsum` | `690 / 986,0 / 965,8 / 1.040` | `[-15..+15]` | `171 / 0 / 789` |
| **PVD** | `2_Structured_Binary` | `532 / 661,0 / 677,1 / 973` | `[-15..+15]` | `168 / 0 / 792` |
| **PVD** | `3_Compressed_Zlib` | `689 / 988,0 / 964,6 / 1.031` | `[-15..+15]` | `170 / 0 / 790` |
| **PVD** | `4_Encrypted_AES256` | `692 / 986,5 / 963,3 / 1.033` | `[-15..+15]` | `170 / 0 / 790` |
| **BPCS** | `1_Plaintext_LoremIpsum` | `314 / 658,0 / 693,0 / 1.814` | `[-255..+255]` | `0 / 0 / 960` |
| **BPCS** | `2_Structured_Binary` | `314 / 628,0 / 660,4 / 1.748` | `[-255..+238]` | `0 / 0 / 960` |
| **BPCS** | `3_Compressed_Zlib` | `320 / 682,5 / 720,4 / 1.848` | `[-253..+255]` | `0 / 0 / 960` |
| **BPCS** | `4_Encrypted_AES256` | `320 / 682,5 / 720,0 / 1.824` | `[-255..+252]` | `0 / 0 / 960` |

- **Kanal Bağımsızlığı:** `LSB` (`0/3.840`), `PVD` (`1/3.840`) ve `BPCS` (`0/3.840`) genelinde R, G, B kanallarında değişen piksel sayılarının birbirine eşit olduğu çift sayısı neredeyse sıfırdır (`11.519 / 11.520` çiftte farklıdır); üç yöntem de üç renk kanalına ayrı gömme yapmaktadır.
- **`2_Structured_Binary` Yükü:** LSB ve PVD'de `2_Structured_Binary` yükü diğer üç yüke kıyasla belirgin biçimde daha az piksel değiştirmektedir (`LSB` medyan `1.226,5` vs `1.775–1.795`; `PVD` medyan `661,0` vs `986–988`).

---

## 4. CSV ile Dosya Metadata Tutarsızlıkları

1. **`native_mode` Uyuşmazlıkları (12.480 dosyanın 9.360'ında — %75):**
   - `SSC_android_icon`: CSV'de `native_mode = RGBA` yazarken, diskteki **240 RAW + 2.880 stego = 3.120** görselin tamamı `RGB` modundadır (alfa kanalı yoktur).
   - `BCC_pokemon`: CSV'de `native_mode = RGBA` yazarken, diskteki **240 RAW + 2.880 stego = 3.120** görselin tamamı `RGB` modundadır.
   - `Gray`: CSV'de `native_mode = L` yazarken, diskteki **240 RAW + 2.880 stego = 3.120** görselin tamamı 3 kanallı `RGB` modundadır.
   - `FC_full_color`: CSV'de `native_mode = RGB` yazmakta ve diskteki **240 RAW + 2.880 stego = 3.120** görsel de `RGB` modundadır (birebir uyumlu).
2. **Boyut, Dosya Adı ve Varlık Sütunları (0 Tutarsızlık):**
   - `width`, `height`, `filename`, `stegano_found_count` (`12`) ve `all_files_exist` (`True`) sütunları 960 satır ve 12.480 dosya genelinde diskteki verilerle %100 uyuşmaktadır.
3. **`source_cover_ori` Sütunu:**
   - CSV'nin son sütunundaki `1_Cover_Dataset/...` yolları bu yerel paketin içinde yer almamaktadır (üretim öncesi kaynak klasör referansı niteliğindedir).

---

## 5. İlk 52 Görsellik İncelemeyle Çelişen / Örneklemi Düzeltip Genişleten Bulgular

1. **PVD Pozitif Yönlü Farklar `FC_full_color`'a Özgü Değildir ve `FC_full_color`'ın Tamamında Görülmez:**
   - İlk 52 görsellik örneklemde yalnızca `FC_full_color` örneği (`id=721`) PVD'de pozitif yönlü (`{1, 2, 3}`) fark göstermiş, `SSC_android_icon` (`id=1`) ve `BCC_pokemon` (`id=241`) çift yönlü (`[-15..+15]`) çıkmıştı.
   - Tam veri setinde ise `FC_full_color` PVD çiftlerinin yalnızca **203 / 960'ı (%21,15)** pozitif yönlüdür; çoğunluğu olan **757 / 960'ı (%78,85)** `[-15..+15]` aralığında çift yönlü fark içerir.
   - Buna karşılık pozitif yönlü PVD farkları `BCC_pokemon`'da çok daha yaygındır (**374 / 960 = %38,96**) ve `SSC_android_icon`'da da (**102 / 960 = %10,63**) görülmektedir (`Gray`'de **0 / 960**).
2. **Tek Yönlü Farklar Yalnızca PVD'de Değil, LSB'de de Görülmektedir:**
   - İlk 52 görsellik örneklemde tüm 16 `LSB` çifti çift yönlü (`{-1, +1}`) çıkmıştı.
   - Tam veri setinde 3.840 `LSB` çiftinin **500'ü (%13,02)** yalnızca `+1` (`BCC_pokemon`: `404/960`, `SSC_android_icon`: `96/960`) ve **8'i (%0,21)** yalnızca `-1` (`Gray`: `8/960`) fark göstermektedir.
3. **BPCS Fark Aralığı `[-127..+123]` ile Sınırlı Değildir:**
   - İlk 52 görsellik örneklemde `BPCS` farkları `[-127..+123]` bandında kalmıştı; tüm veri setinde ise `BPCS` farklarının tam **`[-255..+255]`** aralığına kadar ulaştığı saptanmıştır.
4. **En Düşük Benzersiz Piksel Çeşitliliği:**
   - İlk örneklemde en düşük benzersiz piksel sayısı `218` (`Gray`) iken, tüm veri setinde `SSC_android_icon`'da `35`'e ve `Gray`'de `63`'e kadar inen görseller bulunduğu görülmüştür; buna rağmen veri setinin tamamında `{0, 255}`-yalnızca olan görsel sayısı **0**'dır.
5. **Örneklemle Tutarlı Kalan Ana Bulgular:**
   - 12.480 görselin tamamının `RGB` modunda olması, `{0, 255}` bit-düzlemi formatının hiç bulunmaması (`0/12.480`), `LSB` farklarının mutlak olarak `{-1, +1}` ile sınırlı kalması (`0` istisna) ve `Gray` RAW'daki `R == G == B` eşitliğinin tüm stego yöntemlerinde bozulması 52 görsellik ön incelemeyle %100 tutarlıdır.

---

## 6. Eksik, Bozuk veya Eşleşmeyen Dosya Raporu

| Kategori | Adet | Açıklama |
| :--- | :---: | :--- |
| CSV'de olup diskte eksik `raw/` dosyası | **0** | Tüm 960 RAW dosyası mevcut |
| Diskte olup CSV'de olmayan fazla `raw/` dosyası | **0** | Fazladan dosya yok |
| CSV'de olup diskte eksik `stegano/` dosyası | **0** | Tüm 11.520 stego dosyası mevcut |
| Diskte olup CSV'de olmayan fazla `stegano/` dosyası | **0** | Fazladan dosya yok |
| Bozuk / okunamayan görsel dosyası | **0** | 12.480 dosya sorunsuz açıldı |
| Dosya adı veya boyut eşleşmeyen RAW–stego çifti | **0** | 11.520 çift birebir uyumlu |
| CSV `native_mode` vs disk `im.mode` uyuşmayan kayıt | **9.360** | `SSC_android_icon` (3.120), `BCC_pokemon` (3.120), `Gray` (3.120) — tamamı diskte `RGB` |
