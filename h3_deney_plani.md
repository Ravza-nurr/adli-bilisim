# H3 DENEY PLANI VE PROTOKOLÜ (h3_deney_plani.md)
**Piksel Tabanlı CNN Steganaliz Karşılaştırması ve Kestirme Yol Denetimi**

**Tarih:** 28 Kasım 2026  
**Ders:** YZM365 Adli Bilişim  
**Araştırmacı:** Ravza (Samsun Üniversitesi, Yazılım Mühendisliği)  
**Teknik Asistan:** Antigravity (Google DeepMind)  
**Durum:** Hazırlandı (Onay Bekliyor - CNN Eğitimi Başlatılmadı)  

---

## 1. ARAŞTIRMA AMACI VE ÇERÇEVE

H2 aşamasında klasik makine öğrenmesi modellerinin (RF, LR) piksel istatistikleri ve renk oranları üzerinden %92,5 ikili başarıya ulaştığı, ancak bu başarımın ağırlıklı olarak veri setindeki renk çeşitliliği ve kaynak ailesi kestirmelerinden (shortcut learning) beslendiği tespit edilmiştir.

H3 aşamasının temel araştırma sorusu:
> *"Piksel tensörlerini doğrudan girdi olarak alan evrişimli bir derin öğrenme (CNN) modeli, görüntülerdeki gerçek steganografik manipülasyon izlerini mi öğrenecektir, yoksa H2 modelleri gibi renk dengesizlikleri ve kaynak kestirmelerini mi yakalayacaktır?"*

---

## 2. METODOLOJİK İLKELER VE VERİ BÖLÜNMESİ

1. **Test Seti İzolasyonu:** H3 aşamasında test seti (569 görsel; filtrelenmiş 565 görsel) veri yükleme, eğitim, doğrulama veya karar mekanizmalarına **kesinlikle dahil edilmeyecektir**. Test seti yalnızca H4 aşamasında tek seferlik nihai protokolle değerlendirilecektir.
2. **Kullanılacak Veri Bölmeleri:**
   - **Eğitim Seti (Train):** 2.656 görsel (küçük görsel filtresi sonrası **2.640 görsel**).
   - **Doğrulama Seti (Validation):** 570 görsel (küçük görsel filtresi sonrası **566 görsel**).
3. **64 Pikselden Küçük 24 Görselin Gerçek Dağılımı ve Yönetimi:**
   - Veri setinde $60 \times 60$, $48 \times 48$, $32 \times 32$ ve $24 \times 24$ boyutunda toplam 24 görsel bulunmaktadır.
   - **Ayrıntılı Dağılım:**
     - **Train (16 görsel):** 10 CLEAN (other), 1 BPCS (`android-icon_`), 1 LSB (`android-icon_`), 4 PVD (`android-icon_`).
     - **Validation (4 görsel):** 3 CLEAN (other), 1 LSB (`android-icon_`).
     - **Test (4 görsel):** 3 CLEAN (other), 1 BPCS (`android-icon_`).
   - Zero-padding yönteminin model için yapay bir sınır/boyut kestirmesi oluşturma riski nedeniyle, bu 24 görsel **ana CNN eğitim ve doğrulama akışından çıkarılmıştır**.

---

## 3. YAMA TABANLI VERİ HATTI (PATCH-BASED PIPELINE)

Görüntülerin ikili $\{0, 255\}$ piksel değerlerini korumak için interpolasyonlu resize (bilinear/bicubic) kesinlikle uygulanmayacaktır.

### A. Kırpma Stratejisi:
- **Eğitim (Train):** Her görselden eğitim sırasında dinamik olarak rastgele $64 \times 64$ yama (Random Crop) kırpılır.
- **Doğrulama (Validation):** Her doğrulama görselinden **9 deterministik konumda** $64 \times 64$ yama çıkarılır:
  1. `top_left` (Sol-üst)
  2. `top_center` (Orta-üst)
  3. `top_right` (Sağ-üst)
  4. `mid_left` (Sol-orta)
  5. `center` (Merkez)
  6. `mid_right` (Sağ-orta)
  7. `bottom_left` (Sol-alt)
  8. `bottom_center` (Orta-alt)
  9. `bottom_right` (Sağ-alt)
- **Bölme Bütünlüğü:** Bir görsele ait tüm yamalar istisnasız aynı bölmede (split) kalır; yamalar arası sızıntı önlenir.

### B. Görüntü Düzeyinde Birleştirme (Soft Voting Pooling):
- Model 9 doğrulama yamasının her biri için bağımsız olasılık $P(\text{STEGO} \mid \text{patch}_i)$ üretir.
- Görüntü tahmini, 9 yamanın olasılık ortalaması alınarak hesaplanır:
  $$\bar{P}(\text{STEGO} \mid \text{Image}) = \frac{1}{9} \sum_{i=1}^{9} P(\text{STEGO} \mid \text{patch}_i)$$
- Nihai metrikler (Accuracy, Macro F1, Balanced Acc, ROC AUC, Recall) bu **görüntü düzeyindeki birleşik olasılıklar** üzerinden hesaplanır.

---

## 4. GİRDİ VARYANTLARI (DETERMİNİSTİK 4 KOŞUL)

CNN'in uzamsal gürültüyü mü yoksa renk kanallarını mı öğrendiğini ayrıştırmak amacıyla 4 deterministik girdi senaryosu test edilecektir:
1. **Varyant 1 (`rgb`):** Orijinal $64 \times 64 \times 3$ tensör. Model hem renge hem uzamsal dağılıma erişebilir.
2. **Varyant 2 (`channel_r`):** Yalnızca R kanalı 3 kanala kopyalanarak ($64 \times 64 \times 1 \to 3$) verilir. Renk bilgisi sıfırlanır, yalnızca R kanalı uzamsal yapısı kalır.
3. **Varyant 3 (`channel_g`):** Yalnızca G kanalı 3 kanala kopyalanarak ($64 \times 64 \times 1 \to 3$) verilir.
4. **Varyant 4 (`channel_b`):** Yalnızca B kanalı 3 kanala kopyalanarak ($64 \times 64 \times 1 \to 3$) verilir.

---

## 5. MODEL MİMARİSİ: MiniStegNet (102.082 Parametre)

Aşırı parametreli modellerin ezberleme riskini önlemek için hafifletilmiş bir Steganaliz CNN mimarisi tasarlanmıştır:
- **Konvolüsyon Bloğu 1:** Conv2D($3 \to 32$, $3 \times 3$, pad=1) + BatchNorm + ReLU + MaxPool(2) $\to 32 \times 32$
- **Konvolüsyon Bloğu 2:** Conv2D($32 \to 64$, $3 \times 3$, pad=1) + BatchNorm + ReLU + MaxPool(2) $\to 16 \times 16$
- **Konvolüsyon Bloğu 3:** Conv2D($64 \to 128$, $3 \times 3$, pad=1) + BatchNorm + ReLU + MaxPool(2) $\to 8 \times 8$
- **Havuzlama:** AdaptiveAvgPool2d(($1 \times 1$))
- **Sınıflandırıcı:** Linear($128 \to 64$) + ReLU + Dropout(0.3) + Linear($64 \to 2$)
- **Toplam Parametre:** **102.082** (Eğitilebilir).

---

## 6. EĞİTİM, BASELINE VE DEĞERLENDİRME PROTOKOLÜ

- **Optimizasyon:** AdamW ($lr = 1 \times 10^{-3}$, weight_decay = $1 \times 10^{-4}$).
- **Kayıp Fonksiyonu:** CrossEntropyLoss (`weight=balanced` sınıf ağırlığıyla).
- **Batch Size:** 64.
- **Maksimum Epoch:** 30 (Validation loss üzerinde 7 epoch sabırlı Early Stopping).
- **Rastgele Tohumlar:** 3 farklı tohum (`seed = 42, 100, 2024`) ile eğitim tekrarlanır.
- **Yama Düzeyi Random Forest Baseline:** CNN modelleriyle birebir aynı $64 \times 64$ yamalarda piksel istatistikleriyle eğitilir ve 9 yama soft voting pooling ile değerlendirilir.
- **Raporlanacak Alt Kümeler:**
  1. Tüm Validation Kümesi ($N=566$)
  2. 20 Sızıntı Eşleşmesi Çıkarılmış Validation ($N=546$)
  3. Yalnızca 8 Renkli Alt Küme
  4. Kaynak Ailesi Bazında (`android-icon_`, `full-color_`, `gray_`, `pokemon_`)
  5. Kırpma Konumuna Göre (9 konum ve `full-color_` $y < 72$ analizi).

---

## 7. FULL-COLOR YAMA ETİKET GÜRÜLTÜSÜ VE KOORDİNAT REFERANSI SINIRLILIĞI

- **Tespit Edilen Sınırlılık:** H1 ve H2 analizlerinde 35 `full-color_` LSB-BPCS çiftinde gözlenen piksel farklılıklarının **yalnızca $y < 72$ piksel bölgesinde toplandığı** gözlenmiştir.
- **Etiket Gürültüsü Riski:** Görüntü yüksekliği 445 piksel olduğundan, rastgele kırpmada y başlangıcı 0 ile 381 arasındadır. Rastgele yamaların yaklaşık **%19'u** $y < 72$ bölgesini içermekte, yaklaşık **%81'i** bu bölgenin dışında kalmaktadır. Dolayısıyla stego görüntünün manipüle edilmemiş alt bölgelerine stego etiketi verilmesi, yama düzeyinde **etiket gürültüsü (label noise)** riski doğurabilir.
- **Akademik İhtiyat Notu:** Bu sınırlılık yalnızca incelenen 35 çifte dayanan bir gözlem ve hipotezdir; tüm veri seti için mutlak genelleme olarak değil, deneysel bir sınırlılık olarak dikkate alınmalıdır.
- **Koordinat Referansı Tanımı:** Notebook'taki `is_upper_72` bayrağı, kırpılan yamanın sol-üst köşesinin orijinal görseldeki **mutlak y başlangıç koordinatını (`crop_y < 72`)** ifade eder.

---

## 8. İKİNCİ AŞAMA DENEY TASLAKLARI (İLERİ PROTOKOL)

### A. Üç Sınıflı Stego CNN Deneyi (BPCS vs. LSB vs. PVD)
İkili CNN deneyi tamamlandıktan sonra steganografi algoritmalarının kendi arasındaki ayırt edilebilirliğini sınamak için uygulanacak taslak:
- **Kapsam:** Yalnızca BPCS, LSB ve PVD sınıfları (CLEAN hariç tutulur).
- **Etiket Kodlaması:** `0: BPCS`, `1: LSB`, `2: PVD`.
- **Model Uyarlaması:** MiniStegNet çıkış katmanı `Linear(64, 3)` olarak ayarlanır.
- **Kayıp ve Ağırlıklandırma:** Çok sınıflı CrossEntropyLoss, eğitim sınıf frekanslarına göre dengeli ağırlıklandırılır.
- **Veri Bölmeleri:** Yalnızca `train` ve `validation` kullanılır. Test seti kilitli tutulur.
- **Metrikler:** Accuracy, Macro F1, Balanced Accuracy, Sınıf bazlı Recall (BPCS Recall, LSB Recall, PVD Recall) ve $3 \times 3$ Karışıklık Matrisi.

### B. Leave-One-Family-Out (LOFO) Genelleme Deneyi
Zaman ve kaynak uygunluğuna göre, kaynak ailesi kestirmelerini saf dışı bırakmak için planlanan ablasyon:
- **Protokol:** Her adımda bir stego ailesi (örn. `pokemon_` veya `gray_`) eğitim kümesinden tamamen çıkarılır. Model diğer aileler + CLEAN ile eğitilir; validation kümesindeki dışarıda bırakılan aile üzerinde sıfır-örnekli (held-out) genelleme başarısı ölçülür.
- **Kısıt:** Bu deney yalnızca `train` ve `validation` bölmelerinde yürütülür; test kümesine asla dokunulmaz.
