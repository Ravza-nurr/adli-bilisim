# H3 ÖZET RAPORU (H3_OZET_RAPORU.md)
**Yama Düzeyi CNN (MiniStegNet) ve RF Baseline Deneyleri, Kestirme Yol Sınaması ve Yerel Konum Analizi**

**Tarih:** 9 Aralık 2026  
**Ders:** YZM365 Adli Bilişim  
**Araştırmacı:** Ravza (Samsun Üniversitesi, Yazılım Mühendisliği)  
**Teknik Asistan:** Antigravity (Google DeepMind)  
**Kapsam:** Tam Kapsamlı H3 Yama Düzeyi Deneyleri — `MiniStegNet` (`4` kanal varyantı × `3` tohum = `12` koşul) ve `RF_Patch_Baseline` (`seed = 42`), eğitim geçmişleri (`history_*.csv`), görüntü/yama tahminleri (`image_predictions_*.csv`, `patch_predictions_*.csv`) ve H2 ile protokol-duyarlı karşılaştırma.

---

## 1. YÜRÜTME ÖZETİ VE METODOLOJİK ÇERÇEVE

H3 aşaması, H2'de klasik makine öğrenmesi modellerinde tespit edilen **renk çeşitliliği ve kaynak ailesi kestirme yollarının (shortcut learning)** derin öğrenme modellerinde nasıl davrandığını sınamak üzere tasarlanmıştır. Modeller tam görüntü boyutundan arındırılmış ham ikili `{0, 255}` (`/ 255.0`) `64×64` piksel yamaları üzerinde eğitilmiş; `rgb` tam girdi ile tek kanallı (`channel_r`, `channel_g`, `channel_b`) girdiler üç rastgele tohum (`42, 100, 2024`) üzerinden karşılaştırılmıştır.

### Metodolojik İlkeler ve Sınırlar:
1. **H3 Deneyleri Kapsamında Bölme İzolasyonu (`test/` Kilitli):** Eğitim yalnızca `train` (`2.640` görsel), checkpoint seçimi ve tüm H3 değerlendirmeleri yalnızca `validation` (`566` görsel) üzerinde gerçekleştirilmiştir. Colab paketinde (`H3_Colab_Paketi_YENI.zip`) ve çalışma kayıtlarında `test/` klasörü bulunmamakta olup **H3 deneyleri kapsamında test kümesine erişilmemiştir**. Önceki [H2_OZET_RAPORU.md](H2_OZET_RAPORU.md) ve [H4_protokol.md](H4_protokol.md) kayıtlarında belirtildiği üzere, projenin H1 aşamasında test kümesinin piksel/çözünürlük envanteri çıkarılmış ve ilk metadata baseline test metriği hesaplanmış olsa da, test verisi H3 model eğitimi, doğrulaması veya checkpoint seçimi için kesinlikle kullanılmamıştır.
2. **Ön İşleme ve Piksel Saflığı:** İkili `{0, 255}` değerlerini bozabilecek interpolasyonlu yeniden boyutlandırma (resize), çevirme veya veri artırma uygulanmamıştır. `64×64`'ten küçük 24 görsel (Train: `16`, Val: `4`, Test: `4`) zero-padding kaynaklı boyut kestirmesi riskini önlemek için ana akıştan filtrelenmiştir.
3. **Eğitim ve Çıkarım Protokolü:**
   - **Mimari:** `MiniStegNet` (`102.082` eğitilebilir parametre).
   - **Optimizasyon:** `AdamW(lr=1e-3, weight_decay=1e-4)`, sınıf ağırlıklı `CrossEntropyLoss`, `batch_size=64`, azami `30` epoch, `patience=7` erken durdurma (`best_val_loss` checkpoint seçimi), deterministik `cudnn` ve `seed_worker` ayarları.
   - **Eğitimde Yama Seçimi:** Her görüntüden epoch başına 1 rastgele `64×64` yama (`2.640` yama/epoch).
   - **Doğrulamada Birleştirme:** Her görüntüden `9` deterministik `64×64` konum (`566 × 9 = 5.094` yama); görüntü düzeyi olasılığı 9 yamanın aritmetik ortalaması (`Soft Voting Pooling`) ve karar eşiği `0.50` olarak uygulanmıştır.
4. **Bilimsel Dil İlkesi:** Doğrulanmamış mekanizmalar kesin nedensellik olarak sunulmamıştır. Özellikle yama konumlarına ilişkin bulgular yalnızca mevcut `validation` kümesi üzerindeki **gözlemsel bulgular** olarak raporlanmış; evrensel veya kesin steganografik tespit kanıtı biçiminde yorumlanmamıştır.

---

## 2. VERİ SETİ YAPISI VE H2 İLE PROTOKOL FARKLILIKLARI

H2 ve H3 sonuçları doğrudan karşılaştırılırken aşağıdaki veri seti ve deney protokolü farklılıkları dikkate alınmalıdır:

| Boyut | H2 Aşaması (Tam Görüntü Klasik ML) | H3 Aşaması (64×64 Yama CNN & Yama RF) |
| :--- | :--- | :--- |
| **Geçerli Split Boyutları** | Train: `2.656`, Validation: `570` (`<64px` görseller dahil) | Train: `2.640`, Validation: `566` (`<64px` `16` train + `4` val çıkarıldı) |
| **`8color` Alt Kümesi** | `N = 428` (`34` CLEAN + `394` STEGO) | `N = 427` (`34` CLEAN + `393` STEGO; 48×48 `validation/LSB/android-icon_0890.png` hariç) |
| **Girdi Temsili** | Tam görüntüden çıkarılan `17/18` piksel istatistiği (`Tam C`) veya `7/8` köşe rengi oranı (`C1`) | Ham `64×64` piksel tensörleri (`/ 255.0`; CNN) veya `64×64` yamadan çıkarılan `18` piksel özelliği (`RF_Patch_Baseline`) |
| **Değerlendirme Birimi** | Tekil tam görüntü tahmini (`N = 570`) | `9` deterministik yamanın olasılık ortalaması (`N = 566`, `5.094` yama) |
| **Model Ailesi** | Logistic Regression ve Random Forest | `MiniStegNet` (`4` varyant × `3` tohum) + `RF_Patch_Baseline` (`seed = 42`) |
| **Sızıntı Alt Kümeleri** | `clean20`: `N = 550` (`570 - 20`) | `md5_clean`: `N = 559` (`7` PVD MD5 kopyası hariç), `clean20`: `N = 546` (`20` sızıntı hariç) |

### Validation Kümesinin (`N = 566`) Sınıf, Renk ve Kaynak Dağılımı:
- **Sınıflar:** `BPCS`: `144`, `LSB`: `143`, `CLEAN`: `141`, `PVD`: `138` (Toplam STEGO = `425`, CLEAN = `141`).
- **Renk Sayısı × Sınıf:**
  - **`2color` (`N = 139`):** `107` `CLEAN` (`CLEAN_*.png`) + `32` `BPCS` (tamamı `gray_` öneki). `LSB` ve `PVD` içinde 2-renkli görsel yoktur (`0`).
  - **`8color` (`N = 427`):** `34` `CLEAN` (`CLEAN_*.png`) + `143` `LSB` + `138` `PVD` + `112` `BPCS` (STEGO oranı = `%92,04`).
- **Kaynak Öneği (`prefix`) × Sınıf (`all`, `N = 566`):**
  - `android-icon_` (`110`): `41` BPCS, `33` LSB, `36` PVD, `0` CLEAN.
  - `full-color_` (`104`): `34` BPCS, `38` LSB, `32` PVD, `0` CLEAN.
  - `gray_` (`108`): `32` BPCS (tamamı 2-renkli), `38` LSB (8-renkli), `38` PVD (8-renkli), `0` CLEAN (`8color` içinde `gray_` = `76`).
  - `pokemon_` (`103`): `37` BPCS, `34` LSB, `32` PVD, `0` CLEAN.
  - `other` (`141`): Tamamı `CLEAN_*.png` (`107` 2-renkli, `34` 8-renkli).

---

## 3. DENEY TAMAMLANMA DURUMU VE EĞİTİM GEÇMİŞLERİ (`history_*.csv`)

Notebook (`h3_cnn_steganalysis (2).ipynb`) `Tesla T4` GPU (`cuda`) üzerinde `QUICK_TEST = False` ile çalıştırılmış, ana eğitim hücresi (`Cell 8`, `execution_count: 9`) toplam `1.328,40 s` (`~22,14` dakika) sürede tamamlanmıştır. 12 CNN eğitim geçmişinin tamamı eksiksiz doğrulanmış ve özet CSV ile `0` uyuşmazlık gösterdiği saptanmıştır.

### Tablo 1: 12 CNN Koşulunun Epoch Bazlı Eğitim ve Erken Durdurma Özeti

| Varyant | Seed | Toplam Ep | Best Ep (`n_imp`) | Train Loss (`ep1 -> best -> son`) | Val Loss (`ep1 -> best -> son / max`) | `val - train` (`best`) | Süre (s) | Val Loss Zıplamaları (`> 0.60`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `rgb` | `42` | `25/30` | `18` (`7`) | `0.5392 -> 0.3800 -> 0.3732` | `0.4629 -> 0.3104 -> 0.3187` (`0.7354`) | `-0.0695` | `135.75` | `ep5:0.636`, `ep16:0.735`, `ep23:0.700` |
| `rgb` | `100` | `14/30` | `7` (`4`) | `0.5471 -> 0.4203 -> 0.3865` | `0.6790 -> 0.3480 -> 2.7317` (`2.7317`) | `-0.0723` | `74.99` | `ep1:0.679`, `ep11:0.855`, `ep12:0.878`, `ep14:2.732` |
| `rgb` | `2024` | `14/30` | `7` (`3`) | `0.5432 -> 0.4307 -> 0.3873` | `0.5214 -> 0.3411 -> 0.3996` (`0.9620`) | `-0.0896` | `75.27` | `ep6:0.637`, `ep13:0.962` |
| `channel_r` | `42` | `14/30` | `7` (`5`) | `0.6427 -> 0.5099 -> 0.4959` | `0.5443 -> 0.3923 -> 0.4992` (`1.5087`) | `-0.1176` | `79.04` | `6` epoch (`ep8:1.509`) |
| `channel_r` | `100` | `17/30` | `10` (`5`) | `0.6307 -> 0.4903 -> 0.4828` | `0.5757 -> 0.3795 -> 0.4099` (`1.2537`) | `-0.1107` | `93.07` | `6` epoch (`ep3:1.254`) |
| `channel_r` | `2024` | `18/30` | `11` (`6`) | `0.6548 -> 0.4899 -> 0.4724` | `0.6617 -> 0.3893 -> 0.5419` (`1.2442`) | `-0.1006` | `102.03` | `9` epoch (`ep12:1.244`) |
| `channel_g` | `42` | `23/30` | `16` (`7`) | `0.6441 -> 0.4826 -> 0.4748` | `0.5643 -> 0.3818 -> 0.9256` (`1.1449`) | `-0.1008` | `129.04` | `6` epoch (`ep19:1.145`) |
| `channel_g` | `100` | `29/30` | `22` (`7`) | `0.6313 -> 0.4755 -> 0.4707` | `0.6139 -> 0.3785 -> 0.4049` (`1.1898`) | `-0.0969` | `162.94` | `8` epoch (`ep6:1.190`) |
| `channel_g` | `2024` | `18/30` | `11` (`4`) | `0.6550 -> 0.4880 -> 0.4764` | `0.5984 -> 0.4015 -> 0.4124` (`1.4368`) | `-0.0865` | `100.21` | `5` epoch (`ep12:1.437`) |
| `channel_b` | `42` | `14/30` | `7` (`3`) | `0.6413 -> 0.5093 -> 0.4854` | `0.5307 -> 0.3840 -> 0.6153` (`1.1637`) | `-0.1253` | `78.92` | `3` epoch (`ep8:1.164`) |
| `channel_b` | `100` | `17/30` | `10` (`3`) | `0.6312 -> 0.4997 -> 0.4852` | `0.5546 -> 0.3927 -> 0.4050` (`1.8817`) | `-0.1070` | `95.28` | `8` epoch (`ep14:1.882`) |
| `channel_b` | `2024` | `18/30` | `11` (`6`) | `0.6563 -> 0.4950 -> 0.4737` | `0.6338 -> 0.3894 -> 0.4802` (`0.9655`) | `-0.1056` | `100.54` | `4` epoch (`ep13:0.965`) |

### Eğitim Dinamiklerinin Değerlendirilmesi:
- **Erken Durdurma:** 12 koşulun tamamı `30` epoch sınırına ulaşmadan `best_epoch + 7` kuralıyla (`14–29` epoch arasında) durmuştur.
- **Kayıp Düzeyi Farkı:** `rgb` modelleri eğitim kaybını `0.3800–0.4307` (`best_val_loss = 0.3104–0.3480`) düzeyine düşürürken, tek kanallı modeller `0.4755–0.5099` (`best_val_loss = 0.3785–0.4015`) bandında daha yüksek bir platoda kalmıştır.
- **Sistematik `val_loss < train_loss` Farkı:** Tüm koşullarda `best_epoch` noktasında doğrulama kaybı eğitim kaybından `0.0695–0.1253` daha düşüktür; bu durum eğitimde tek rastgele yama ve `Dropout` kullanılırken doğrulamada `eval()` modunda `9` deterministik yamanın değerlendirilmesiyle ilişkilidir.
- **Doğrulama Kaybı Oynaklığı:** Tüm koşullarda doğrulama kaybında ani sıçramalar (`1.14–2.73`) gözlenmiştir; checkpoint seçimi `best_val_loss` üzerinden yapıldığı için final tahminleri bu geçici sıçramalardan etkilenmemiştir.

---

## 4. ANA METRİKLER VE ALT KÜME KARŞILAŞTIRMASI

Tüm 48 alt küme satırındaki karışıklık matrisleri ile görüntü ve yama tahmin dosyaları yeniden hesaplanarak birebir doğrulandı (`0` uyuşmazlık).

### Tablo 2: 12 CNN Koşulu ve RF Patch Baseline Tekil Sonuçları (`all`, `clean20`, `8color`)

| Model / Varyant | Seed | `all` (`N=566`) Acc / BAcc / F1 / AUC | `all` CRec / SRec | `clean20` (`N=546`) BAcc / AUC | `8color` (`N=427`) Acc / BAcc / F1 / AUC | `8color` CRec / SRec |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `rgb` | `42` | `0.8640` / `0.8739` / `0.8350` / `0.9641` | `0.8936` / `0.8541` | `0.8888` / `0.9715` | `0.8220` / `0.7152` / `0.6209` / `0.8783` | `0.5882` / `0.8422` |
| `rgb` | `100` | `0.8622` / `0.8466` / `0.8260` / `0.9283` | `0.8156` / `0.8776` | `0.8590` / `0.9336` | `0.8267` / `0.6103` / `0.5735` / `0.8023` | `0.3529` / `0.8677` |
| `rgb` | `2024` | `0.8251` / `0.8338` / `0.7916` / `0.9458` | `0.8511` / `0.8165` | `0.8471` / `0.9531` | `0.7705` / `0.6066` / `0.5438` / `0.8233` | `0.4118` / `0.8015` |
| `channel_r` | `42` | `0.8145` / `0.6608` / `0.6873` / `0.9128` | `0.3546` / `0.9671` | `0.6682` / `0.9211` | `0.9110` / `0.6292` / `0.6485` / `0.8139` | `0.2941` / `0.9644` |
| `channel_r` | `100` | `0.8428` / `0.7152` / `0.7481` / `0.9077` | `0.4610` / `0.9694` | `0.7249` / `0.9174` | `0.9251` / `0.7040` / `0.7217` / `0.8197` | `0.4412` / `0.9669` |
| `channel_r` | `2024` | `0.8233` / `0.7307` / `0.7462` / `0.9102` | `0.5461` / `0.9153` | `0.7389` / `0.9177` | `0.8712` / `0.6748` / `0.6407` / `0.8404` | `0.4412` / `0.9084` |
| `channel_g` | `42` | `0.8339` / `0.7022` / `0.7330` / `0.9066` | `0.4397` / `0.9647` | `0.7114` / `0.9187` | `0.9157` / `0.6721` / `0.6870` / `0.7716` | `0.3824` / `0.9618` |
| `channel_g` | `100` | `0.8428` / `0.7602` / `0.7760` / `0.9121` | `0.5957` / `0.9247` | `0.7697` / `0.9239` | `0.8829` / `0.6946` / `0.6627` / `0.8034` | `0.4706` / `0.9186` |
| `channel_g` | `2024` | `0.8251` / `0.7887` / `0.7760` / `0.8984` | `0.7163` / `0.8612` | `0.7998` / `0.9101` | `0.8220` / `0.6749` / `0.6035` / `0.7996` | `0.5000` / `0.8499` |
| `channel_b` | `42` | `0.8145` / `0.6419` / `0.6665` / `0.9243` | `0.2979` / `0.9859` | `0.6483` / `0.9331` | `0.9321` / `0.6541` / `0.6976` / `0.8390` | `0.3235` / `0.9847` |
| `channel_b` | `100` | `0.8516` / `0.8443` / `0.8163` / `0.9097` | `0.8298` / `0.8588` | `0.8579` / `0.9224` | `0.8244` / `0.7031` / `0.6175` / `0.7846` | `0.5588` / `0.8473` |
| `channel_b` | `2024` | `0.8198` / `0.7165` / `0.7351` / `0.9008` | `0.5106` / `0.9224` | `0.7240` / `0.9101` | `0.8735` / `0.6492` / `0.6276` / `0.8051` | `0.3824` / `0.9160` |
| `RF_Patch_Baseline` | `42` | `0.8269` / `0.6880` / `0.7177` / `0.8970` | `0.4113` / `0.9647` | `0.6929` / `0.9042` | `0.8876` / `0.4956` / `0.4901` / `0.7213` | `0.0294` / `0.9618` |

*(Not: `RF_Patch_Baseline` `md5_clean` sonuçları: `acc = 0.8247`, `bacc = 0.6877`, `f1 = 0.7168`, `auc = 0.8953`, `clean_rec = 0.4113`, `stego_rec = 0.9641`.)*

### Tablo 3: 3-Seed Ortalamaları ve Örneklem Standart Sapmaları (`ddof = 1`)

| Varyant | `all` (`N=566`) BAcc / F1 / AUC | `md5_clean` (`N=559`) BAcc / F1 / AUC | `clean20` (`N=546`) BAcc / F1 / AUC | `8color` (`N=427`) Acc / BAcc / F1 / AUC |
| :--- | :---: | :---: | :---: | :---: |
| `rgb` | `0.8514±0.0205` / `0.8175±0.0229` / `0.9461±0.0179` | `0.8501±0.0206` / `0.8166±0.0231` / `0.9452±0.0182` | `0.8650±0.0215` / `0.8248±0.0235` / `0.9527±0.0190` | `0.8064±0.0312` / `0.6440±0.0617` / `0.5794±0.0389` / `0.8346±0.0392` |
| `channel_r` | `0.7022±0.0367` / `0.7272±0.0346` / `0.9102±0.0026` | `0.7018±0.0365` / `0.7263±0.0346` / `0.9095±0.0026` | `0.7107±0.0374` / `0.7357±0.0347` / `0.9187±0.0021` | `0.9024±0.0280` / `0.6693±0.0377` / `0.6703±0.0447` / `0.8247±0.0139` |
| `channel_g` | `0.7504±0.0441` / `0.7617±0.0248` / `0.9057±0.0069` | `0.7497±0.0437` / `0.7608±0.0248` / `0.9052±0.0070` | `0.7603±0.0449` / `0.7699±0.0237` / `0.9176±0.0070` | `0.8735±0.0475` / `0.6805±0.0123` / `0.6511±0.0429` / `0.7915±0.0174` |
| `channel_b` | `0.7342±0.1024` / `0.7393±0.0750` / `0.9116±0.0119` | `0.7336±0.1018` / `0.7384±0.0749` / `0.9111±0.0119` | `0.7434±0.1061` / `0.7472±0.0747` / `0.9219±0.0115` | `0.8767±0.0539` / `0.6688±0.0298` / `0.6476±0.0436` / `0.8096±0.0275` |

### Alt Küme ve Bootstrap Duyarlılık Bulguları:
- **MD5-Clean (`N=559`):** 12 CNN koşulunun tamamında `all - md5_clean` farkı tam olarak `(0 TN, 0 FP, 0 FN, 7 TP)` şeklindedir. Çıkarılan `7` birebir PVD MD5 kopyası modellerin tamamınca zaten `STEGO` olarak doğru tahmin edildiğinden `BAcc` yalnızca `0.0003–0.0013` puan değişmektedir.
- **Clean20 (`N=546`):** `20` sızıntı görseli çıkarıldığında `BAcc` tüm varyantlarda hafifçe yükselmektedir (ör. `rgb`: `0.8514 -> 0.8650`); dolayısıyla yüksek skorlar train–validation kopyalarının yapay şişirmesinden kaynaklanmamaktadır.
- **Validation Bootstrap %95 Güven Aralıkları (`seed=42`, `2.000` tekrar, tanısal):**
  - `rgb` `all`: `BAcc = 0.8739 [0.8428, 0.9035]` | `AUC = 0.9641 [0.9480, 0.9785]`
  - `rgb` `8color`: `BAcc = 0.7152 [0.6325, 0.7997]` | `AUC = 0.8783 [0.8274, 0.9270]`
  - `channel_r` `8color`: `BAcc = 0.6292 [0.5515, 0.7095]` | `AUC = 0.8139 [0.7493, 0.8705]`
  - `channel_g` `8color`: `BAcc = 0.6721 [0.5936, 0.7541]` | `AUC = 0.7716 [0.6921, 0.8448]`
  - `channel_b` `8color`: `BAcc = 0.6541 [0.5756, 0.7385]` | `AUC = 0.8390 [0.7748, 0.9005]`
  - `8color` kümesinde `CLEAN` örnek sayısı yalnızca `34` olduğundan güven aralığı ~`16–17` puan genişliktedir.

---

## 5. SINIF, KAYNAK AİLESİ (`prefix`) VE KALİBRASYON ANALİZİ

### Tablo 4: 3-Seed Ortalama Sınıf, Renk ve Kaynak Ailesi Doğrulukları

| Model | `CLEAN` | `LSB` | `PVD` | `BPCS` | `2c_CLEAN` | `8c_CLEAN` | `android-icon_` | `full-color_` | `pokemon_` | `gray_` (`all`) | `8c_gray` (`N=76`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `rgb` (`3-seed`) | `0.8534±0.0391` | `0.7949±0.0530` | `0.7488±0.0549` | `1.0000±0.0000` | `0.9813±0.0162` | `0.4510±0.1225` | `0.9394±0.0139` | `1.0000±0.0000` | `1.0000±0.0000` | `0.4691±0.1081` | `0.2456±0.1536` |
| `channel_r` (`3-seed`) | `0.4539±0.0959` | `0.9441±0.0425` | `0.9058±0.0502` | `1.0000±0.0000` | `0.4735±0.1029` | `0.3922±0.0849` | `0.9818±0.0182` | `1.0000±0.0000` | `1.0000±0.0000` | `0.8241±0.1052` | `0.7500±0.1494` |
| `channel_g` (`3-seed`) | `0.5839±0.1387` | `0.9091±0.0710` | `0.8382±0.0874` | `1.0000±0.0000` | `0.6262±0.1638` | `0.4510±0.0612` | `0.9667±0.0430` | `1.0000±0.0000` | `1.0000±0.0000` | `0.7068±0.1626` | `0.5833±0.2310` |
| `channel_b` (`3-seed`) | `0.5461±0.2677` | `0.9138±0.0582` | `0.8502±0.1387` | `1.0000±0.0000` | `0.5857±0.3145` | `0.4216±0.1225` | `0.9727±0.0273` | `0.9968±0.0056` | `1.0000±0.0000` | `0.7253±0.2176` | `0.6096±0.3092` |
| `RF_Patch` (`seed=42`) | `0.4113` | `0.9161` | `0.9783` | `1.0000` | `0.5327` | `0.0294` | `0.9364` | `1.0000` | `1.0000` | `0.9259` | `0.8947` |

- **Kestirme Yolun İki Yüzü:**
  1. **`BPCS`, `full-color_` ve `pokemon_` %100 Ayrımı:** `BPCS` (`144`) ve `pokemon_` (`103`) tüm 13 modelde `%100`, `full-color_` (`104`) ise `channel_b seed=100` (`103/104 = 0.9904`) hariç tüm modellerde `%100` doğru tahmin edilmiştir.
  2. **`8c_CLEAN` ve `8c_gray` Çöküşü:** `rgb`, `2c_CLEAN` görsellerinde `0.9813` başarı sağlarken, 2-renk ipucu kalktığında **`8c_CLEAN` üzerinde `0.4510`'a** ve **`8c_gray` (`N=76`, LSB+PVD) üzerinde `0.2456`'ya** düşmektedir (`rgb seed=2024`'te `8c_gray = 0.0789` = yalnızca `6/76` doğru).
  3. **`RF_Patch_Baseline` Çöküşü:** `RF_Patch_Baseline`, `8color` içinde `CLEAN` örneklerinin `33/34`'ünü yanlışlıkla `STEGO` olarak etiketlediği için (`8c_CLEAN = 0.0294`), `8color BAcc = 0.4956` ile tam şans düzeyinde kalmaktadır.
- **`channel_b seed=100` ve Tek Kanallı Kalibrasyon Kayması Vaka Analizi:**
  - `channel_b` varyantında `AUC` tohumlar arasında kararlıdır (`0.9243`, `0.9097`, `0.9008`), ancak sabit `0.50` eşiğindeki `BAcc` büyük sapma göstermektedir (`0.6419`, `0.8443`, `0.7165`).
  - `image_predictions` olasılık dağılımında `channel_b seed=42` (`E[p|2c_CLEAN] = 0.4947`, `E[p|8c_CLEAN] = 0.5512`) ve `seed=2024` (`0.4236` / `0.5235`) için `CLEAN` olasılıkları `0.50` sınırının üzerinde veya eşiğinde yığılırken; `seed=100` (`0.3600` / `0.4887`) için dağılım doğal olarak `0.50`'nin altına kaymıştır. Tanısal amaçlı eşik taramasında `channel_b` üç seed'i de benzer tepe başarımına ulaşmaktadır (`seed=42: 0.8715 @ th=0.65`, `seed=100: 0.8550 @ th=0.52`, `seed=2024: 0.8539 @ th=0.62`).
  - `channel_b seed=100` koşusunda yama düzeyinde `fc_u72 = 0.8526` ve `fc_oth = 0.6987` düşüşünün nedeni, bu seed'in genel `prob_stego` medyanının daha aşağıda kalmasıdır (`0.7045`); 9 yamanın ortalaması alındığında **görüntü düzeyinde** `full-color_` başarısı `0.9904` (`103/104`) olarak korunmuştur.
  - Aynı kalibrasyon kayması `8color` alt kümesinde `rgb` için de gözlenmiştir (`bacc@0.50` ort. `0.6440 ± 0.0617`; tanısal `max_bacc` ort. `0.8116 ± 0.0220 @ th=0.82–0.85`). *(Not: Tanısal eşik taraması kalibrasyon kaymasını açıklamak içindir; resmi model değerlendirmesinde validation/test eşiği olarak kullanılmamıştır.)*

---

## 6. YAMA KONUMU (`patch_predictions_*.csv`) ANALİZİ *(Gözlemsel Bulgular)*

`5.094` doğrulama yaması (`566 × 9`) üzerinde konum × sınıf ve `gray_` alt kümesi analizleri yapılmıştır:

### Tablo 5: `rgb` (3-Seed Ortalama) Yama Konumu × Sınıf Doğrulukları ve `gray_` Kırılımı

| Yama Konumu | `ALL` (`N=566`) | `CLEAN` (`N=141`) | `LSB` (`N=143`) | `PVD` (`N=138`) | `BPCS` (`N=144`) | `gray_ LSB` (`N=38`) | `gray_ PVD` (`N=38`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `top_left` | **`0.9040`** | `0.8298` | **`0.9557`** | **`0.8502`** | `0.9769` | **`0.8333`** | **`0.4561`** |
| `top_center` | `0.8728` | `0.8582` | **`0.9534`** | `0.7101` | `0.9630` | **`0.8246`** | `0.1228` |
| `top_right` | `0.8716` | `0.8322` | **`0.9604`** | `0.7222` | `0.9653` | **`0.8509`** | `0.0965` |
| `mid_left` | `0.8357` | `0.8369` | `0.6643` | **`0.8406`** | `1.0000` | `0.1053` | **`0.4298`** |
| `center` | `0.7892` | `0.8180` | `0.6527` | `0.6836` | `0.9977` | `0.0439` | `0.0877` |
| `mid_right` | `0.7968` | `0.8109` | `0.6737` | `0.7174` | `0.9815` | `0.0965` | `0.0702` |
| `bottom_left` | `0.8245` | `0.8369` | `0.6713` | **`0.8164`** | `0.9722` | `0.0789` | **`0.3333`** |
| `bottom_center` | `0.8033` | `0.8274` | `0.6853` | `0.7198` | `0.9769` | `0.1404` | `0.1053` |
| `bottom_right` | `0.8045` | `0.8298` | `0.6900` | `0.7126` | `0.9815` | `0.0877` | `0.0351` |

- **Gözlenen Konum Örüntüleri:**
  1. **LSB Üst Satır Yoğunlaşması:** `LSB` doğruluğu üst satırdaki 3 konumda (`0.9534–0.9604`) orta ve alt satırlara (`0.6527–0.6900`) göre ~27–30 puan yüksektir. Özellikle `gray_ LSB` içinde üst satır `0.8246–0.8509` iken diğer 6 konum `0.0439–0.1404` düzeyindedir.
  2. **PVD Sol Sütun Yoğunlaşması:** `PVD` doğruluğu sol sütunda (`top_left = 0.8502`, `mid_left = 0.8406`, `bottom_left = 0.8164`) orta/sağ konumlara (`0.6836–0.7222`) göre belirgin biçimde yüksektir; `gray_ PVD`'de sol sütun `0.3333–0.4561`, diğer 6 konum `0.0351–0.1228`'dir. Benzer sol-sütun seçiciliği `RF_Patch_Baseline` içinde de gözlenmiştir (`gray_ PVD` sol sütun `0.9211–0.9474`, `center = 0.5263`).
  3. **`top_left` Konumunun Üstünlüğü:** `top_left`, hem LSB üst satırının hem de PVD sol sütununun kesişim bölgesi olduğundan 12 CNN koşulunun tamamında en yüksek genel yama doğruluğunu vermektedir.
  4. **`full-color_` `is_upper_72` Karşılaştırması:** `channel_b seed=100` dışında tüm CNN koşullarında `fc_u72` (`0.9776–1.0000`) ve `fc_oth` (`0.9471–0.9984`) neredeyse özdeştir; `full-color_` görüntülerinde sınıflandırma yalnızca üst 72 piksele değil görselin tüm yamalarına yayılmış kaynak özelliklerine dayanmaktadır.
- **Bilimsel Sınırlılık:** Aynı görselin yamaları arasındaki bu konum farkı yazarın belirttiği gömme bölgeleriyle ve önceki satır/sütun yoğunluk analizleriyle **tutarlıdır**; ancak birebir `cover–stego` çiftleri olmadığından ve farklı gömme konumları/yükleri test edilmediğinden **evrensel veya kesin steganografik tespit kanıtı olarak yorumlanamaz**. Ek olarak, 9 yamanın düz aritmetik ortalaması alındığında payload dışı 6 yama (LSB) veya 6 konum (PVD) stego olasılığını bastırdığından `gray_` görüntülerinde görüntü düzeyi başarımı (`8c_gray = 0.2456`) düşmektedir.

---

## 7. H2–H3 KARŞILAŞTIRMASI VE H4 PROTOKOLÜNE HAZIRLIK

1. **H2 ile Karşılaştırma (`8color` Alt Kümesi):**
   - H3'te `<64px` filtresi nedeniyle `8color` kümesi `N = 427` (`34` CLEAN + `393` STEGO) iken, H2'de tam görüntü kümesi `N = 428` (`34` CLEAN + `394` STEGO) idi.
   - `8color` üzerinde `MiniStegNet` (`BAcc = 0.6440–0.6805`, `AUC = 0.7915–0.8346`), `64×64` yamalarda eğitilen `RF_Patch_Baseline` (`BAcc = 0.4956`, `AUC = 0.7213`) ve H2 `C1 RF` (`BAcc = 0.5576`, `AUC = 0.8154`) ile H2 `Tam C Doku RF` (`BAcc = 0.5122`, `AUC = 0.8408`) modellerini Balanced Accuracy açısından geçmiştir; ancak **H2 tam görüntü Logistic Regression modellerinin (`Doku LR BAcc = 0.7620`, `C1 LR BAcc = 0.7001`) altında kalmıştır**.
2. **`H4_protokol.md` Birincil Protokolünün Korunması:**
   - [H4_protokol.md](file:///c:/Users/ravza/Downloads/DATASET_SPLIT-20260302T083826Z-1-001/DATASET_SPLIT/H4_protokol.md) aynen korunmaktadır: H4 test aşamasında `12` CNN koşulu (`4 varyant × 3 tohum`), `RF_Patch_Baseline`, H2 `C1` ve `Tam C` modelleri **hiçbiri çıkarılmadan**, **9-yama aritmetik ortalama (Soft Voting Pooling)** ve **sabit `0.50` karar eşiği** ile tek seferlik değerlendirilecektir.
   - Yalnızca **validation** metriklerine dayalı olarak `rgb seed=42` koşulu (`best_val_loss = 0.3104`, `all BAcc = 0.8739`, `all AUC = 0.9641`, `clean20 BAcc = 0.8888`, `8color BAcc = 0.7152`, `8color AUC = 0.8783`) olası bir **temsili model adayı** olarak kaydedilmiştir; ancak test öncesinde model seçimi, ağırlık değişikliği veya eşik ayarı yapılmamıştır.
3. **Kalan Sınırlılıklar:** `RF_Patch_Baseline` yalnızca tek tohumla (`seed=42`) çalıştırılmıştır; `8color` validation `CLEAN` örneklemi küçüktür (`N=34`); ve notebook'ta `Cell 8` yürütme sayacının `7`'den `9`'a atlamasının nedeni kayıtlı değildir.
