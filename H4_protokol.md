# H4 NİHAİ TEST DEĞERLENDİRME PROTOKOLÜ (H4_protokol.md)
**Kilitli Test Kümesi Üzerinde Tek Seferlik Nihai Doğrulama Protokolü**

**Tarih:** 28 Kasım 2026  
**Ders:** YZM365 Adli Bilişim  
**Araştırmacı:** Ravza (Samsun Üniversitesi, Yazılım Mühendisliği)  
**Teknik Asistan:** Antigravity (Google DeepMind)  
**Durum:** Önceden Tanımlanmış Protokol (Test Seti Kilitlidir - Henüz Açılmadı)  

---

## 1. AMACI VE KAPSAMI

Bu protokol, H2 (klasik kestirme baseline modelleri) ve H3 (MiniStegNet CNN modeli) aşamalarında eğitilen ve doğrulanan modellerin; model geliştirme, hiperparametre ayarı veya mimari seçimi amacıyla **kullanılmayan** kilitli test kümesi üzerinde adli bilişim standartlarında tek seferlik nihai değerlendirmesinin nasıl yürütüleceğini belirler.

---

## 2. NİHAİ DEĞERLENDİRMEYE ALINACAK MODELLER VE VARYANTLAR

H4 aşamasında test seti yalnızca aşağıdaki önceden belirlenmiş modeller için tek bir kez çalıştırılacaktır:
1. **Model 1 (H2 C1 Renk Baseline):** Yalnızca 8 doymuş köşe rengi oranıyla eğitilmiş Random Forest modeli (`class_weight='balanced'`).
2. **Model 2 (H2 Tam C Piksel Baseline):** 18 piksel istatistiğiyle eğitilmiş Random Forest modeli (`class_weight='balanced'`).
3. **Model 3 (H3 Yama Düzeyi RF Baseline):** 64x64 yamalarda piksel özellikleriyle eğitilmiş, test görsellerinde 9 yama soft voting pooling ile birleştirilen Random Forest modeli.
4. **Model 4 (H3 MiniStegNet CNN):**
   - **Kanal Varyantları:** 4 deterministik varyant (`rgb`, `channel_r`, `channel_g`, `channel_b`).
   - **Tohumlar:** 3 farklı tohum (`seed = 42, 100, 2024`) ile eğitilmiş ve doğrulama kaybına göre en iyi checkpoint'i seçilmiş modeller. Her varyant için 3 tohum ortalaması $\pm$ standart sapma raporlanır.

---

## 3. ÖN İŞLEME VE KIRPMA STRATEJİSİ

- **Piksel Değerleri:** İkili $\{0, 255\}$ değerlerini korumak için interpolasyonlu resize kesinlikle yapılmayacaktır.
- **Yama Çıkarma ve Pooling:**
  - Test görsellerinden validation protokolüyle birebir aynı **9 deterministik konumda** (`top_left`, `top_center`, `top_right`, `mid_left`, `center`, `mid_right`, `bottom_left`, `bottom_center`, `bottom_right`) $64 \times 64$ yama çıkarılacaktır.
  - Model 9 yamanın her biri için olasılık üretecek; test görselinin nihai kararı bu 9 yamanın **ortalama olasılığı (Soft Voting Pooling)** ile verilecektir:
    $$\bar{P}(\text{STEGO} \mid \text{Test Image}) = \frac{1}{9} \sum_{i=1}^{9} P(\text{STEGO} \mid \text{patch}_i)$$
- **64 Pikselden Küçük 24 Görselin Dağılımı ve Yönetimi:**
  - Envanter analizine göre veri setinde $60 \times 60$, $48 \times 48$, $32 \times 32$ ve $24 \times 24$ boyutunda toplam 24 küçük görsel bulunmaktadır.
  - **Gerçek Sınıf ve Aile Dağılımı:**
    - **Train (16 görsel):** 10 CLEAN (other), 1 BPCS (`android-icon_`), 1 LSB (`android-icon_`), 4 PVD (`android-icon_`).
    - **Validation (4 görsel):** 3 CLEAN (other), 1 LSB (`android-icon_`).
    - **Test (4 görsel):** 3 CLEAN (other), 1 BPCS (`android-icon_`).
  - Bu 4 test görseli ($N=4$) ana CNN akışından filtrelenecek, ana değerlendirmede **565 geçerli test görseli** kullanılacaktır. 4 küçük görsel için ayrı bir duyarlılık tablosu raporlanacaktır.

---

## 4. RAPORLANACAK METRİKLER, BOOTSTRAP GÜVEN ARALIKLARI VE ALT KÜMELER

### A. Metrikler (Görüntü Düzeyinde):
- Accuracy (Doğruluk)
- Balanced Accuracy (Dengeli Doğruluk)
- Macro F1 Skoru
- ROC AUC Skoru
- Karışıklık Matrisi (Confusion Matrix)
- Sınıf bazlı Precision ve Recall (CLEAN ve STEGO)

### B. Bootstrap Güven Aralığı Protokolü (%95 CI):
- Test metriklerinin istatistiksel güvenirliğini belgelemek için **1.000 bootstrap tekrarı** (`n_bootstraps = 1000`, `random_state = 42`) uygulanacaktır.
- **Örnekleme Birimi:** Örnekleme kesinlikle **görüntü düzeyinde** (image-level) yapılacaktır. Aynı görsele ait 9 yama bağımsız örnekler gibi dağıtılamaz; görsel seçildiğinde onun birleşik havuzlanmış skoru çekilir.
- Her metrik için %2.5 ve %97.5 yüzdelik dilimleri (%95 güven aralığı) raporlanacaktır.

### C. Raporlanacak Alt Kümeler:
1. **Tüm Geçerli Test Kümesi ($N=565$; küçükler hariç):** Genel başarım.
2. **Yalnızca 8 Renkli Test Alt Kümesi:** Renk kestirmesi eşitlendiğinde performans.
3. **Kaynak Ailesi Bazında:** `android-icon_`, `full-color_`, `gray_`, `pokemon_` ve `other` (CLEAN).
4. **Kırpma Konumu Bazında:** 9 konumun ayrı ayrı başarısı (özellikle `full-color_` $y < 72$ analizi).

---

## 5. TRAIN-TEST EŞLEŞMELERİNİN SUNUM PROTOKOLÜ (ÇİFT RAPORLAMA)

H2 veri bütünlüğü denetiminde train kümesi ile test kümesi arasında tespit edilen 17 eşleşme (9 birebir MD5 kopyası, 8 yüksek SSIM'li `full-color_` LSB-BPCS çifti) dikkate alınarak sonuçlar **çift raporlama** ilkesiyle sunulacaktır:

1. **Rapor A (Tüm Test Seti):** Orijinal split bütünlüğünü yansıtan **565 görsel** üzerinde.
2. **Rapor B (Eşleşmelerden Arındırılmış Test Seti):** Train ile yüksek benzerlik/kopya gösteren bu 17 görsel test kümesinden çıkarılarak **548 görsel ($N = 548$)** üzerinde.
- Bu iki rapor arasındaki fark, veri sızıntısının test genellemesi üzerindeki net marjinal etkisini belgeleyecektir.

---

## 6. ÖNCEDEN BELİRLENMİŞ YORUM KURALLARI (HİPOTEZ SINAMA ŞARTLARI)

Karşılaştırılacak Modeller:
- MiniStegNet CNN (`rgb`, `channel_r`, `channel_g`, `channel_b`)
- Yama Düzeyi Random Forest Baseline
- H2 Kestirme Modelleri (C1 Renk ve Tam C Piksel Baseline)

**"CNN Modeli Renk Kestirmesinin Ötesine Geçerek Gerçek Steganografik İzleri Öğrenmiştir" İddiasının Yapılabilmesi İçin Gerekli Ön Şartlar:**
1. **8 Renkli Alt Kümede:** CNN modelinin Balanced Accuracy skorunun %95 bootstrap güven aralığı alt sınırının kesin olarak **0.50 (şans düzeyi) değerini dışlaması** gerekmektedir.
2. **Baseline Üstünlüğü:** CNN modelinin, aynı 64x64 yamalarda eğitilen Yama Düzeyi RF Baseline modelinden ve H2 C1 modelinden istatistiksel olarak anlamlı derecede yüksek Balanced Accuracy ve Macro F1 üretmesi gerekir.
3. **Kanal Varyantları Dengesi (Destekleyici Gözlem):** `rgb` modelinin başarısı, tek kanallı modellerden (`channel_r`, `channel_g`, `channel_b`) dramatik şekilde farklı değilse, bu durum modelin yalnızca kanallar arası renk kombinasyonu kestirmesine bağımlı olmadığını gösteren **destekleyici bir gözlem** olarak değerlendirilecektir. Ancak `rgb` ile tek kanallı modellerin benzer başarısı tek başına modelin uzamsal steganografik izleri öğrendiğini kesin olarak kanıtlamaz; tek kanal içinde de ayırt edilebilen kaynak ailesi veya doku/yoğunluk kestirmeleri benzer sonuca yol açabilir.

*1. veya 2. ön şart sağlanamazsa ya da 3. maddede belirlenen denge gözlenmezse CNN modelinin steganografik izleri öğrendiği iddia edilmeyecek; derin modellerin de veri setindeki kaynak ailesi ve piksel dağılımı kestirmelerine aşırı uyum sağladığı (shortcut learning) açıkça raporlanacaktır. Her üç koşulun sağlandığı durumda dahi 3. madde tek başına kesin nedensel kanıt olarak değil, destekleyici gözlem olarak sunulacaktır.*

---

## 7. SAPMA VE DÜZELTME POLİTİKASI (DEVIATION POLICY)

Test seti kilitleri açıldıktan sonra veri setinde veya kodda herhangi bir beklenmeyen durum, hata veya format uyumsuzluğu tespit edilirse:
1. Tespit edilen sorun nihai raporda **"Protokol Sapması ve Tespit Edilen Kısıtlar"** başlığı altında açık ve şeffaf şekilde belgelenecektir.
2. **Test sonuçlarına bakılarak asla hiperparametre ayarı, model seçimi veya mimari değişikliği yapılmayacaktır.**
3. Zorunlu bir teknik düzeltme gerekirse, bu işlem ana H4 protokolünden ayrı, "Post-Hoc / Keşifsel Ek Analiz" olarak adlandırılacak ve ana test skorları değiştirilmeyecektir.

---

## 8. VERİ KULLANIMI VE ŞEFFAFLIK TAAHHÜDÜ

- Modeller yalnızca `train` verisi ile eğitilir ($N=2.640$).
- `validation` verisi ($N=566$) yalnızca hiperparametre izleme ve en iyi checkpoint seçimi için kullanılır.
- `test` verisi ($N=565$) kilitli tutulmakta olup, yalnızca tek seferlik nihai doğrulamada açılacaktır.
- **Geçmiş Test Kullanımı Şeffaflık Beyanı:** Projenin H1 aşamasında keşifsel veri incelemesi sırasında test kümesinin piksel ve çözünürlük envanteri çıkarılmış; ayrıca Deney 1 kapsamında ilk metadata baseline modeli üzerinde test performansı (Macro F1: ~0.6495) hesaplanmıştır. Ancak test seti hiçbir zaman H2, H3 veya H4 model seçiminde, ağırlık eğitiminde veya hiperparametre ayarlamasında kullanılmamıştır.
