# H2 ÖZET RAPORU (H2_OZET_RAPORU.md)
**Veri Seti Kestirme Yolları ve Metodolojik Sınırların Adli Bilişim Analizi**

**Tarih:** 8 Aralık 2026 (Revizyon 2 - Kapsam Netleştirmesi)  
**Ders:** YZM365 Adli Bilişim  
**Araştırmacı:** Ravza (Samsun Üniversitesi, Yazılım Mühendisliği)  
**Teknik Asistan:** Antigravity (Google DeepMind)  
**Kapsam:** Gerçekleştirilen H2 Deneyleri (Deney 1, Deney 3, C1/C2 Ablasyonları, Kaynak Ailesi Analizleri, Kontrollü Deneyler, LOFO, Tohum Değişkenliği, Bootstrap ve Veri Bütünlüğü Analizleri) — *Not: Planlanan Deney 2, Deney 4-A ve Deney 4-B çalıştırılmamıştır.*  

---

## 1. YÜRÜTME ÖZETİ VE METODOLOJİK ÇERÇEVE

Bu çalışma, Mendeley Steganography Analysis Dataset (Bala & Limawan, 2026; DOI: 10.17632/kwshtyr4d6.1, CC BY 4.0) üzerinde; makine öğrenmesi modellerinin steganografik izleri mi öğrendiğini, yoksa dosya boyutu, kaynak ailesi ve piksel renk dağılımları gibi kestirme yollardan (shortcut learning) mı yararlandığını adli bilişim standartlarında incelemiştir.

### Metodolojik İlkeler ve Sınırlar:
1. **Veri Bütünlüğü:** Orijinal veri setindeki hiçbir dosya silinmemiş, değiştirilmemiş ve taşınmamıştır.
2. **Bölme İzolasyonu:** Tüm modeller yalnızca `train` (2.656) üzerinde eğitilmiş, model seçimi ve karşılaştırmalar yalnızca `validation` (570) üzerinde gerçekleştirilmiştir.
3. **Test Setinin Geçmiş Kullanım Beyanı:**
   - H1 aşamasında test verisinin betimsel dosya envanteri ve çözünürlük dağılımları incelenmiştir.
   - İlk metadata baseline deneyinde (Codex dönemi) test seti üzerinde de başarım metrikleri hesaplanmıştır (Binary Macro F1: ~0,6495, Accuracy: ~%73,6).
   - Bu sonuçlar kesinlikle model geliştirme, hiperparametre optimizasyonu veya model seçimi için kullanılmamıştır.
   - Dolayısıyla test seti geçmişte tamamen dokunulmamış değildir; ancak H2 model seçiminde ve H3 boyunca model geliştirme ve karar verme amacıyla **asla kullanılmayacaktır**. Test seti performansı yalnızca H4 aşamasında tek seferlik nihai protokolle değerlendirilecektir.
4. **Bilimsel Dil İlkesi:** Raporda aşırı kesinlik belirten ("kanıtlamaktadır", "matematiksel olarak kesinleştirilmiştir", "kesinlikle sızıntı yoktur") ifadeler yerine; gözlenen ampirik bulguları ve alternatif açıklamaları yansıtan ifadeler ("bu veri setinde gözlenmiştir", "bu açıklamayla tutarlıdır", "kaynak ailesine genelleme performansında düşüş gözlenmiştir") kullanılmıştır.

---

## 2. VERİ SETİ MİMARİSİ VE H1 ADLİ BULGULARI

- **Sınıflar ve Kesin Dağılım:** Toplam 3.795 PNG görsel:
  - `CLEAN`: 960 (Train: 672, Val: 144, Test: 144)
  - `LSB`: 960 (Train: 672, Val: 144, Test: 144)
  - `PVD`: 915 (Train: 640, Val: 138, Test: 137)
  - `BPCS`: 960 (Train: 672, Val: 144, Test: 144)
  - **Bölme Toplamları:** Train = **2.656**, Validation = **570**, Test = **569**.
- **H1 Temel Bulguları:**
  - Veri setindeki 3.795 görselin tamamında pikseller **katı bir biçimde $\{0, 255\}$ ikili kümesindedir** (1..254 arasında tek bir piksel dahi bulunmamaktadır).
  - Görseller doğal heterojen fotoğraflar değildir; sentetik bit düzlemi görselleştirmeleri veya silüet desenleri yapısındadır.
  - 590x445 çözünürlüğü %100 oranında `full-color_` ailesine aittir; CLEAN sınıfında bu boyutta görsel yoktur.

---

## 3. SAYISAL TUTARSIZLIĞIN ÇÖZÜMÜ VE NİHAİ SONUÇ TABLOSU

Önceki Deney 3 raporu ile Kapanış analizleri arasında gözlenen küçük metrik farkının kök nedeni tespit edilmiştir:
- **Kök Neden:** Deney 3 betiğinde (`deney3_piksel_baseline.py`) Random Forest modeli `class_weight='balanced'` parametresiyle eğitilmiştir (Acc: 0,926316, Binary F1: 0,895367, Multi F1: 0,829673). Kapanış betiğinde ise `class_weight=None` (varsayılan) kullanılmıştır (Acc: 0,924561, Binary F1: 0,892584, Multi F1: 0,831746).
- Sınıf dengesizliklerini adil yönetmek adına resmi referans olarak **`class_weight='balanced'` (Deney 3 standart protokolü)** kabul edilmiştir.

### Tablo 1: H2 Doğrulanmış Nihai Baseline ve Kontrollü Deney Sonuçları (Validation N=570)

| Deney Tanımı | Betik Kaynağı | Model Parametresi | Doğruluk (Acc) | Macro F1 | Çoğunluk Tabanı (Acc / F1) | Temel Belirleyici / Mekanizma |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Deney 1: Metadata (Binary)** | `deney1_metadata_baseline.py` | RF (balanced) | %74,91 | 0,6573 | %74,74 / 0,4277 | `filesize_bytes` (%88,5 önem) |
| **Deney 1: Metadata (4 Sınıf)** | `deney1_metadata_baseline.py` | RF (balanced) | %42,81 | 0,4284 | %25,26 / 0,1008 | `filesize_bytes` (%96,5 önem) |
| **Deney 3: Tam C (Binary)** | `deney3_piksel_baseline.py` | RF (balanced) | **%92,63** | **0,8954** | %74,74 / 0,4277 | `color_101`, `color_011`, `n_unique_colors` |
| **Deney 3: Tam C (4 Sınıf)** | `deney3_piksel_baseline.py` | RF (balanced) | **%82,98** | **0,8297** | %25,26 / 0,1008 | `bpcs_alpha`, `h_transition`, Renk Oranları |
| **Ablasyon C1 (Binary)** | `ablation_c1_c2_ve_renk_analizi.py` | RF (balanced) | **%92,63** | **0,8959** | %74,74 / 0,4277 | Yalnızca 8 doymuş köşe rengi oranı |
| **Ablasyon C2 (Binary)** | `ablation_c1_c2_ve_renk_analizi.py` | RF (balanced) | %91,93 | 0,8854 | %74,74 / 0,4277 | Köşe renkleri hariç 10 piksel özelliği |
| **Ablasyon C1 (4 Sınıf)** | `ablation_c1_c2_ve_renk_analizi.py` | RF (balanced) | %79,12 | 0,7913 | %25,26 / 0,1008 | Yalnızca 8 doymuş köşe rengi oranı |
| **Ablasyon C2 (4 Sınıf)** | `ablation_c1_c2_ve_renk_analizi.py` | RF (balanced) | %81,40 | 0,8141 | %25,26 / 0,1008 | Doku karmaşıklığı ve run-length |
| **Kontrollü gray_ (3 Sınıf)** | `kaynak_etkisi_kontrollu_deneyler.py` | LR / RF | **%100,00** | **1.0000** | %35,19 / 0,1735 | $R=G=B$ kanal ayrışması (`r_eq_g_eq_b_ratio`) |
| **gray_ Hariç STEGO (3 Sınıf)** | `h2_kapanis_analizleri.py` | RF (Tam C) | **%81,13** | **0,8074** | %35,53 / 0,1748 | Şans düzeyi (%33,3) belirgin aşılmıştır |
| **gray_ Hariç STEGO (3 Sınıf)** | `h2_kapanis_analizleri.py` | RF (C1) | %77,04 | 0,7663 | %35,53 / 0,1748 | Yalnızca 3 renkli ortak ailede değerlendirildi |

---

## 4. AYRINTILI DOĞRULAMA VE ADLİ ANALİZLER

### 1. `gray_` Ailesinde LSB Renk Oranı Ham Hassasiyet Analizi:
- `gray_` ailesindeki 720 görselin (240 BPCS, 240 LSB, 240 PVD) kanal eşitliği (`r_eq_g_eq_b_ratio`) incelenmiştir:
  - **BPCS (240 görsel):** Tüm splitlerde istisnasız **1,0000000000** (Std=0).
  - **LSB (240 görsel):** Tüm splitlerde 240 görselin tamamında ham float hassasiyetiyle tam olarak **0,9750518798828124** değerini almaktadır ($\text{Std} = 1,11 \times 10^{-16}$).
    - *Piksel Karşılığı:* $256 \times 256 = 65.536$ toplam pikselin tam olarak **63.901 adedinde $R=G=B$ eşitliği korunmuş**, **1.635 adedinde ($%2,4948$) eşitlik bozulmuştur**.
    - *Adli Değerlendirme:* 240 görselin tamamında değişen piksel sayısının 1.635 olarak sabit kalması, veri setinin oluşturulma sürecinde deterministik bir manipülasyon uygulandığı açıklamasıyla tutarlıdır. Ancak bu değer doğrudan sabit bir payload uzunluğunun kesin kanıtı olarak yorumlanmamalı; stego aracının çalışma kuralından kaynaklanan biçimsel bir düzenlilik olabileceği dikkate alınmalıdır.
  - **PVD (240 görsel):** Ortalama 0,988745 olup 0,986862 ile 0,992264 arasında 132 farklı değer almaktadır.

### 2. `full-color_` Görsellerinin İçerik Yapısı:
- 590x445 boyutundaki `full-color_` görselleri incelenmiş; önceki raporlardaki "manzara" ifadesinin görsel olarak doğrulanmadığı saptanmıştır.
- Görseller doğal manzara veya fotoğraf değil, $\{0, 255\}$ ikili piksel değerlerinden oluşan, 8 doymuş rengi içeren yüksek frekanslı sentetik grafik/silüet desenleridir. Raporlarda tanım **"sentetik 8 renkli grafik/desen görselleri"** olarak düzeltilmiştir.

### 3. Leave-One-Family-Out (LOFO) Analizi ve Çok Yönlü Yorumlar:
Modelin eğitimde hiç görmediği bir kaynak ailesine genelleme performansı test edilmiştir (STEGO 3 Sınıflı):
- `android-icon_` dışarıda: Tam C RF Acc: **%50,45** | C1 RF: **%55,86**.
- `full-color_` dışarıda: Tam C RF Acc: **%41,35** | C1 RF: **%42,31**.
- `gray_` dışarıda: Tam C RF Acc: **%32,41** | C1 RF: **%70,37**.
- `pokemon_` dışarıda: Tam C RF Acc: **%50,49** | C1 RF: **%54,37**.

#### `gray_` Ailesindeki Ayrışmanın Alternatif Açıklamaları:
`gray_` ailesi dışarıda bırakıldığında C1 modelinin %70,37 doğruluk elde etmesine karşın, Tam C modelinin %32,41'e düşmesi tek bir nedene bağlanamaz:
1. **$R=G=B$ Yapısal Farkı:** Renkli ailelerdeki karmaşık doku özelliklerini (`h_transition_rate`, `mean_run_length`) öğrenen Tam C modeli, `gray_` ailesinin homojen gri yapısına uygulandığında PVD ve BPCS sınıflarını LSB ile karıştırmakta ve PVD sınıfını 0 recall ile tahmin etmektedir.
2. **C1 Modelinin Avantajı:** C1 modeli yalnızca köşe renklerine odaklandığı için, `gray_` içindeki BPCS'nin ara renksizliğini (saf siyah-beyaz) ve PVD/LSB'nin ara renklerini kısmen yakalayarak %70,37 seviyesinde kalabilmektedir.
3. **Dağılım Kayması (Covariate Shift):** Eğitimdeki kaynak aileleri ile değerlendirilen aile arasındaki piksel istatistikleri örtüşmediğinde modeller genelleme yapamamaktadır.

### 4. Random Forest Model Değişkenliği (5 Farklı Tohum Analizi):
Deney 3'ün resmi protokolü olan **`class_weight='balanced'`** korunarak 5 farklı rastgele tohumla (`seed = 42, 100, 2024, 777, 12345`) eğitim tekrarlanmıştır:
- **Binary C1 (RF):** Doğruluk = **%92,46 ± 0,12** | Macro F1 = **0,8933 ± 0,0018**
- **Binary Tam C (RF):** Doğruluk = **%92,42 ± 0,23** | Macro F1 = **0,8927 ± 0,0030**
- **Multiclass C1 (RF):** Doğruluk = **%79,93 ± 0,40** | Macro F1 = **0,7997 ± 0,0039**
- **Multiclass Tam C (RF):** Doğruluk = **%82,84 ± 0,56** | Macro F1 = **0,8285 ± 0,0056**
- *Değerlendirme:* Model eğitimi tohum değişimlerine karşı oldukça kararlıdır (F1 standart sapması < 0,006).

### 5. Stratified Bootstrap Güven Aralıkları (B=1.000, Seed=42):
Sabit model tahminlerinin validation kümesindeki örnekleme değişkenliği ölçülmüştür:
- **Binary C1 (RF):** Nokta F1 = 0,8959 | **%95 GA: [0,8624 – 0,9242]** (Çoğunluk F1 Tabanı: 0,4277).
- **Binary Tam C (RF):** Nokta F1 = 0,8954 | **%95 GA: [0,8617 – 0,9238]** (Çoğunluk F1 Tabanı: 0,4277).
- **Multiclass C1 (RF):** Nokta F1 = 0,7913 | **%95 GA: [0,7580 – 0,8224]** (Çoğunluk F1 Tabanı: 0,1008).
- **Multiclass Tam C (RF):** Nokta F1 = 0,8297 | **%95 GA: [0,8016 – 0,8596]** (Çoğunluk F1 Tabanı: 0,1008).
- **gray_ Kontrollü (RF):** Nokta F1 = 1,0000 | **%95 GA: [1,0000 – 1,0000]** (Dejenere aralık; validation kümesinde tüm örnekler doğru tahmin edildiği için örnekleme belirsizliği bu alt kümede sıfır çıkmıştır, bilgi değeri sınırlıdır).

### 6. Veri Bütünlüğü ve Sızıntı Denetimi:
- **35 Yüksek SSIM'li ($SSIM \ge 0,90$) `full-color_` LSB-BPCS Çiftinin Dağılımı:**
  - Toplam çift sayısı: **35** (70 benzersiz görsel, 35 benzersiz dosya adı).
  - Aynı split içinde: **19 çift** (Train-Train: 15, Val-Val: 2, Test-Test: 2).
  - Farklı splitler arasında: **16 çift** (Train-Val: **8 çift**, Train-Test: **8 çift**, Val-Test: **0 çift**).
  - *Not:* 48 CLEAN-STEGO pHash aile eşleşmesi makro görsel kompozisyonu temsil ederken; kapak görüntülerinin eşleştirilmemiş olması piksel düzeyindeki doğrudan cover-stego bağının bulunmadığına işaret eder. Bu iki kavram birbirinden farklıdır ve pHash benzerliği kesin bir kapak eşleşmesini kanıtlamaz.
- **20 Yüksek Benzerlikli Eşleşme (7 MD5 + 13 SSIM $\ge 0,90$) Çıkarılarak Yapılan Duyarlılık Analizi:**
  - Validation kümesinden bu 20 görsel çıkarıldığında ($N_{val}=550$):
    - Binary Tam C RF Macro F1: 0,8954 -> **0,9073**
    - Multiclass Tam C RF Macro F1: 0,8297 -> **0,8357**
  - *Sonuç:* Bu eşleşmelerin çıkarılması sonrasında modellerin başarımında belirgin bir performans düşüşü gözlenmemiştir.
- **Train ile Diğer Splitler Arasındaki Eşleşme Envanteri:**
  - Toplam 37 eşleşme tespit edilmiş ve `çıktı_klasörü/h2/train_diger_splitler_md5_ve_ssim_eslesmeleri.csv` dosyasına kaydedilmiştir. Bu eşleşmelerin 20'si validation, 17'si test splitine aittir (9 MD5 kopyası, 8 yüksek SSIM'li full-color çifti).

---

## 5. YENİ KONTROLLÜ DENEY: YALNIZCA 8 RENKLİ GÖRSELLERDE CLEAN-STEGO

Renk sayısı eşitsizliğini kontrol etmek amacıyla veri setindeki **tam 8 benzersiz renge sahip görseller** alt kümesinde ikili sınıflandırma (CLEAN vs STEGO) gerçekleştirilmiştir ($N_{val}=428$: 34 CLEAN, 394 STEGO; CLEAN Prevalansı = %7,94; Çoğunluk Tabanı: Acc = %92,06, F1 = 0,4793):

### Tablo 2: Yalnızca 8 Renkli Görsellerde Sınıflandırma Sonuçları ($N_{val}=428$)

| Deney Modeli | Model Türü | Özellik Kapsamı | Doğruluk (Acc) | Balanced Acc | ROC AUC | Macro F1 | %95 Güven Aralığı (F1) | CLEAN Recall | STEGO Recall |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Model A** | Logistic Regression | C1 (Köşe Renkleri) | %67,06 | **0,7001** | **0,7772** | 0,5249 | [0,4860 – 0,5637] | %73,53 (25/34) | %66,50 (262/394) |
| **Model A** | Random Forest | C1 (Köşe Renkleri) | %92,76 | 0,5576 | 0,8154 | 0,5836 | [0,5057 – 0,6694] | %11,76 (4/34) | %99,75 (393/394) |
| **Model B** | Logistic Regression | Doku (Renk Oranı & Renk Sayısı Hariç) | %71,03 | **0,7620** | **0,8084** | 0,5638 | [0,5249 – 0,6020] | %82,35 (28/34) | %70,05 (276/394) |
| **Model B** | Random Forest | Doku (Renk Oranı & Renk Sayısı Hariç) | %91,82 | 0,5122 | 0,8408 | 0,5057 | [0,4768 – 0,5622] | %2,94 (1/34) | %99,49 (392/394) |

### Önemli Yorum ve Çıkarım:
Renk sayısı eşitlendiğinde sınıflandırma performansında belirgin düşüş gözlenmiştir (Macro F1 skoru 0,89'dan 0,50 - 0,58 bandına gerilemiştir). Bununla birlikte, Lojistik Regresyon modellerinde dengeli doğruluk (Balanced Accuracy: 0,70 - 0,76) ve ROC AUC (0,77 - 0,81) şans düzeyinin üzerinde kalmıştır.

Kalan bu ayrışmanın gerçek steganografik izlerden mi yoksa CLEAN sınıfının farklı kaynak ailesinden (`other`) gelmesi ve içerik yapısının farklı olmasından mı kaynaklandığı mevcut analizlerle kesin olarak ayrıştırılamamıştır.

---

## 6. H2 AŞAMASININ GENEL ADLİ BİLİŞİM DEĞERLENDİRMESİ VE KAPSAM DURUMU

1. **İkili Görevde (CLEAN vs STEGO) Karar:** Elde edilen ~%92,5'lik doğruluk bir steganografi tespit başarısı değil, ağırlıklı olarak **kaynak ailesi ve renk çeşitliliği kestirmesiyle (shortcut learning) tutarlıdır**. Renk sayısı eşitlendiğinde modellerin CLEAN'ı ayırt etme gücü önemli ölçüde zayıflamaktadır.
2. **Çok Sınıflı Görevde (Multiclass) Karar:** STEGO yöntemleri (BPCS, LSB, PVD) dengeli ortak ailelere sahip olsa da, yöntemler arasındaki ayrım doğal fotoğraf steganografisinden ziyade algoritmaların kanalları işleme biçimindeki düzenlilikler ve ampirik $R=G=B$ oranı ayrışmalarıyla ilişkilidir.
3. **H2 Tamamlanma Kapsamı (PROJE_DURUM.md ile Uzlaştırılmış Durum):**
   - **Tamamlanan H2 Çalışmaları:** Deney 1 (Metadata Baseline), Deney 3 (Piksel İstatistikleri Baseline), C1 & C2 Ablasyonları, Kaynak Ailesi ve `gray_` Analizleri, LOFO Genelleme Deneyleri, 5-Tohum RF Değişkenliği, Stratified Bootstrap (%95 GA), MD5/SSIM Sızıntı Duyarlılık Analizi ve Yalnızca 8 Renkli Görseller Kontrollü Deneyi tamamlanmıştır. Bu yürütülen deneyler bütünüyle, projenin temel araştırma sorusu olan *"Klasik modeller kestirme yollardan mı yararlanıyor?"* ayağını cevaplamak için yeterli zemini oluşturmuştur.
   - **Planlanan Ancak Mevcut Kayıtlara Göre Çalıştırılmayan H2 Deneyleri:** `çıktı_klasörü/h2/h2_deney_plani.md` belgesinde tanımlanan **Deney 2** (Grup B: Kaynak/Önek Tanısal Baseline), **Deney 4-A (D1)** (Grup A+C Sızıntısız Birleşik Baseline) ve **Deney 4-B (D2)** (Grup A+C+B Sızıntılı Tanısal Birleşik Baseline) için özellik sütunları `h2_ozellik_matrisi.csv` içine hazırlanmış olmasına karşın model eğitimi/değerlendirmesi çalıştırılmamış ve bu üç deney tamamlanmış sayılmamıştır.
   - Bu nedenle H2 aşaması, yürütülen temel ve kontrollü deneyler kapsamında kapatılmış kabul edilmekle birlikte, başlangıç planındaki tüm maddelerin çalıştırıldığı anlamında eksiksiz bir kapanış olarak değerlendirilmez.
