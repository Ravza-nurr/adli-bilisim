# PROJE DURUM BELGESİ (PROJE_DURUM.md)

**Ders:** YZM365 – Adli Bilişim  
**Üniversite:** Samsun Üniversitesi, Yazılım Mühendisliği Bölümü  
**Öğrenci / Araştırmacı:** Ravza (Bireysel Proje)  
**Tarih / Son Güncelleme:** 9 Aralık 2026 (Revizyon 18 - Tam Kapsamlı H3 Deney Sonuçları, Denetim ve H3_OZET_RAPORU.md İşlenmesi)  
**Aktif Teknik Asistan:** Antigravity (Google DeepMind)  
**Önceki Asistanlar:** OpenAI Codex, Claude  

---

## 1. Projenin Amacı ve Araştırma Sorusu
Bu projenin temel araştırma sorusu:
> *"Bir derin öğrenme modeli, açık bir steganaliz veri setinde görüntülerin dosya boyutu, çözünürlüğü ve veri kaynağı gibi kolay öğrenilebilir kestirme yollarından (shortcut learning) yararlanarak mı sınıflandırma yapıyor, yoksa gerçekten görüntü piksellerindeki steganografik izleri öğrenebiliyor mu?"*

Bu amaçla iki yaklaşım bilimsel olarak karşılaştırılacaktır:
1. **Metadata / Shortcut Baseline:** Dosya boyutu, çözünürlük ve dosya adı önekleri gibi özniteliklerle sınıflandırma.
2. **Pixel-Based Deep Learning:** Piksel matrislerini girdi olarak alan derin öğrenme mimarileri (CNN/SRNet türevleri) ile sınıflandırma.

Araştırma, adli bilişim standartlarına uygun olarak şeffaf, kanıta dayalı ve sonuç olumsuz dahi olsa (örneğin modelin yalnızca kestirmeleri öğrendiği saptansa bile) bilimsel geçerliliği koruyacak biçimde yürütülmektedir.

---

## 2. Veri Seti Tanımı ve Mimarisi
- **Kaynak:** Mendeley Steganography Analysis Dataset (Bala & Limawan, 2026; DOI: 10.17632/kwshtyr4d6.1, Lisans: CC BY 4.0).
- **Konum:** `C:\Users\ravza\Downloads\DATASET_SPLIT-20260302T083826Z-1-001\DATASET_SPLIT`
- **Format ve Mod:** Tüm görüntüler PNG formatında ve Pillow `RGB` modundadır.
- **Sınıflar (4 Adet) ve Kesin Dağılım:**
  - `CLEAN`: 960 (Train: 672, Val: 144, Test: 144)
  - `LSB`: 960 (Train: 672, Val: 144, Test: 144)
  - `PVD`: 915 (Train: 640, Val: 138, Test: 137)
  - `BPCS`: 960 (Train: 672, Val: 144, Test: 144)
  - **Bölme Toplamları:** Train: **2.656**, Validation: **570**, Test: **569** (Genel Toplam: **3.795** görsel).
- **Mevcut Klasör Yapısı:** `train/`, `validation/`, `test/` ayrılmış klasörleri ve her birinin altında 4 sınıf klasörü bulunmaktadır.

---

## 3. Önceki Asistanların (Codex) Yürüttüğü Çalışmalar
1. **İlk Denetim (`analyze_dataset.py` -> `analiz_raporu.md`):**
   - Disk üzerindeki görüntü sayıları taranmış, `README.md` dosyasının CLEAN sınıfını (960 görsel) raporlamadığı saptanmıştır.
   - Farklı splitler arasında 17 adet birebir aynı MD5 hash grubu (tamamı PVD sınıfında) bulunmuştur.
   - Dosya boyutu ve çözünürlük üzerinden ilk Random Forest baseline denemesi gerçekleştirilmiştir.
2. **Ayrıntılı Sızıntı Analizi (`analyze_leakage_detail.py` -> `veri_sızıntısı_detaylı_rapor.md`):**
   - Farklı sınıflarda ve splitlerde aynı ada sahip 185 aday grup taranmış, pHash ≤ 6 eşiğiyle eşleşmeler listelenmiştir.
3. **Yeniden Bölme Fizibilitesi (`resplit_feasibility.py` -> `yeniden_bolme_uygulanabilirlik_raporu.md`):**
   - 3.795 görüntü tekilleştirilmeden, DSU (ayrık küme) ile 3.389 bileşene ayrılmış ve çok başlangıçlı açgözlü algoritmayla teorik bir 70/15/15 split planı sunulmuştur.
4. **Devam Analizi ve Baseline Modelleri (`analyze_followup.py` -> `çıktı_klasörü/sonuc_raporu_2.md`):**
   - Standart kütüphane `imagehash.phash` kullanılarak ve CLEAN sınıfı için global pHash ≤ 4 eşiği eklenerek 3.593 aile oluşturulmuştur.
   - 33 MD5 kopyası çıkarılarak 3.762 benzersiz görüntüye `GroupShuffleSplit` (seed=42) uygulanmış, `yeni_split_manifest.csv` üretilmiştir.
   - Çözünürlük ve dosya boyutu eşleştirilmiş (matched-pair) alt küme üzerinde Random Forest baseline'ı test edilmiştir.

---

## 4. Antigravity Tarafından Yapılan İncelemeler ve Doğrulamalar
- Çalışma alanındaki tüm Python kodları, Markdown raporları, HTML görselleştirmesi ve CSV tabloları ayrıntılı incelenmiştir.
- 20 Kasım 2026 tarihli önceki oturum dosyalarının hiçbir şekilde değiştirilmediği, salt okunur inceleme yapıldığı `LastWriteTime` zaman damgalarıyla doğrulanmıştır.
- `3.389` bileşen ile `3.593` aile farkının teknik nedeni kod ve algoritma düzeyinde çözülmüştür.
- Çözünürlük, dosya adı önekleri ve çözünürlük × önek çapraz tabloları tüm veri kümesinde sayılarak `çıktı_klasörü/h1/` altında CSV olarak kaydedilmiş ve scripti (`cozunurluk_ve_onek_analizi.py`) saklanmıştır.
- 793 çapraz yöntem çiftinin SSIM ve pHash taraması tamamlanmış (`capraz_cift_analizi/`), yüksek SSIM'li 35 `full-color_` LSB-BPCS çiftinin piksel farkları incelenmiştir.
- 3.795 görselin tamamında piksel değer dağılımları ve satır 72..444 alt şablon MD5 hash taraması yapılmıştır (`tum_veri_piksel_analizi.py`).

---

## 5. Bulguların Kanıt Derecesi ve Sınıflandırması

### A. Doğrulanan Bulgular (Doğrulandı)
1. **Toplam Görüntü Sayısı:** Veri setinde tam olarak **3.795** görüntü bulunmaktadır (CLEAN: 960, LSB: 960, BPCS: 960, PVD: 915).
2. **README Tutarsızlığı:** `README.md` dosyasında bildirilen 2.835 sayısı yalnızca stego sınıflarının toplamıdır. CLEAN sınıfı dokümanda yazılmamış, ancak dosya sisteminde ve `split_visualization.html` dosyasında eksiksiz mevcuttur.
3. **590x445 Çözünürlüğü ve `full-color_` Birebir İlişkisi:**
   - 590x445 boyutu veri setinde toplam 674 görüntüde mevcuttur (BPCS: 240, LSB: 240, PVD: 194).
   - **CLEAN sınıfında 590x445 çözünürlüğünde tek bir görsel dahi yoktur (0 adet).**
   - Yapılan önek × çözünürlük çapraz tablosuna göre, veri setindeki tüm 590x445 görüntülerin (674 adet) tamamı istisnasız `full-color_` önekine aittir. `full-color_` serisindeki 675 görüntünün 674'ü 590x445, yalnızca 1 adedi 1024x768'dir.
4. **CLEAN Çözünürlük Dağılımı:**
   - CLEAN sınıfındaki 960 görüntünün **%96,9'u (930 adet)** yalnızca üç boyutta toplanmıştır: 256x256 (549 adet), 64x64 (222 adet) ve 128x128 (159 adet). Kalan %3,1'lik kısım (30 adet) küçük boyutlara (48x48, 100x100 vb.) dağılmıştır.
5. **Önek Blok Dağılımı:**
   - CLEAN sınıfındaki tüm dosyalar (960 adet) `CLEAN_` önekiyle ayrı bir klasörde saklanmıştır; stego sınıflarında bu önek bulunmaz.
   - `android-icon_`, `gray_`, `pokemon_` öneklerinin her birinden BPCS, LSB ve PVD sınıflarında 240'ar adet bulunmaktadır.
   - `full-color_` önekinden BPCS ve LSB'de 240'ar adet bulunurken, PVD sınıfında 195 adet bulunmaktadır. PVD sınıfındaki 45 görüntülük eksikliğin kasıtsız olduğu ve `full-color_` alt grubundan kaynaklandığı veri seti yazarı tarafından doğrulanmıştır.
6. **MD5 Kopyaları:** Veri setinde PVD sınıfında 33 birebir aynı MD5 kopya çifti (17'si splitler arası) yazar tarafından doğrulanmıştır; tekilleştirme sonrası **882 benzersiz PVD görüntüsü** kalmaktadır. İlk veri seti sürümünde dosyalar hash tekilleştirmesi yapılmadan rastgele bölünmüştür; bu durum `train`/`validation`/`test` arasında veri sızıntısı riski oluşturmaktadır. Sınıflar arası MD5 kopyası tespit edilmemiştir.
7. **Metadata Baseline Sonuçları:** Random Forest (dosya boyutu + çözünürlük) ikili görevde %73,6 doğruluğa ulaşırken; çözünürlük ve boyut eşleştirilmiş alt kümede doğruluk %49,6'ya (yazı-tura düzeyine) gerilemektedir.
8. **Tüm Veri Setinin {0, 255} Değerlerinden Oluşması (Yazar Tarafından Doğrulandı):**
   - 3.795 görselin tamamında piksel kanal değerleri istisnasız yalnızca `{0, 255}` değerlerinden oluşmaktadır (tüm veri setinde 1 ve 254 değerlerinin sayısı tam olarak 0'dır).
   - Görüntülerin orijinal fotoğraflar değil, orijinal RGB görüntülerinin **0. bit düzlemi görselleştirmeleri** olduğu ve `R(x,y,c) = ((I(x,y,c) & 1) * 255)` işlemiyle her renk kanalının en düşük anlamlı bitinin alınıp 0 veya 255 değerine dönüştürüldüğü veri seti yazarı (Christopher Limawan) tarafından doğrulanmıştır.
   - Veri setindeki tüm görseller RGB küpünün 8 doymuş köşe renginden (`[0,0,0]`, `[0,0,255]`, `[0,255,0]`, `[0,255,255]`, `[255,0,0]`, `[255,0,255]`, `[255,255,0]`, `[255,255,255]`) ibarettir.
   - CLEAN sınıfında ortalama benzersiz renk sayısı 3,38 (medyan 2, min 2, max 8) iken, stego sınıflarında neredeyse tüm görseller 8 rengin tamamını içermektedir (`gray_` BPCS 2 renktir).
9. **`full-color_` 590x445 Alt Bölge (Satır 72..444) Şablon Çeşitliliği:**
   - 674 adet `full-color_` görselinde satır 72..444 alt bölgesi MD5 hash ile incelendiğinde **611 farklı alt şablon** saptanmıştır.
   - Yalnızca 63 şablon birden fazla görsel (toplam 126 görsel) tarafından paylaşılmaktadır; tüm `full-color_` görselleri tek bir alt şablonu paylaşmamaktadır.
10. **Klasik Steganaliz Yöntemlerinin (Chi-Square ve RS) Uygulanamama Gerekçesi:**
    - Chi-square (Westfeld-Pfitzmann, 1999) ve RS gibi klasik steganaliz yöntemlerinin standart uygulamaları orijinal görüntü piksellerinin istatistiksel özelliklerine (ör. `{2k, 2k+1}` değer çiftleri ve komşu piksel uzamsal korelasyonlarına) ihtiyaç duyar. Mevcut veri seti yalnızca `{0, 255}` değerli 0. bit düzlemi görselleştirmelerini içerdiği için bu yöntemler mevcut veri biçimine standart hâlleriyle doğrudan uygulanamamıştır (önceki kayıtlarda "uygulanamadı" veya matematiksel olarak dejenere şeklinde anılan durumun teknik nedeni budur).
11. **CLEAN Sınıfı Kaynağı ve Dosya Adı Çakışmaları:**
    - 960 CLEAN görüntüsü; Android App Icons, Pokemon Image Dataset, BOSSBase 1.01 ve Large-Scale Fish Dataset koleksiyonlarından seçilen temiz cover görüntülerine aynı bit düzlemi projeksiyonunun (`R(x,y,c) = ((I(x,y,c) & 1) * 255)`) uygulanmasıyla oluşturulmuş ve ayrı bir klasörde `CLEAN_` ön ekiyle saklanmıştır.
    - CLEAN ve stego görüntüleri arasında birebir cover–stego dosya eşleştirmesi korunmamıştır.
    - CLEAN sınıfındaki dosya adları (`CLEAN_00005.png`, `CLEAN_00006.png`, vb.) `train`, `validation` ve `test` splitlerinde bağımsız farklı görseller olarak tekrar etmektedir. Örneğin `test/CLEAN/CLEAN_00005.png` 48×48 boyutunda ve %91,75 siyah iken, `train/CLEAN/CLEAN_00005.png` 256×256 boyutunda ve %50,07 siyahtır.
    - CLEAN sınıfındaki 960 görselin renk dağılımı: 738 adet 2 renkli, 220 adet 8 renkli, 1 adet 4 renkli (`train/CLEAN/CLEAN_00095.png`, 64×64), 1 adet 5 renkli (`test/CLEAN/CLEAN_00136.png`, 24×24) olmak üzere tam 960 adettir.

### B. Güçlü Bulgular (Güçlü Bulgu)
1. **Stego Sınıflarında Dengeli Önek Dağılımı:** Stego sınıfları içinde önek dağılımı son derece dengelidir: `android-icon_`, `gray_` ve `pokemon_` öneklerinin her birinden LSB, PVD ve BPCS sınıflarında istisnasız 240'ar adet bulunmaktadır; `full-color_` önekinden ise LSB ve BPCS'de 240'ar, PVD'de 195 adet bulunmaktadır (yalnızca dosya adı kanıtı).
2. **35 Yüksek SSIM'li `full-color_` Çiftinde Blok Farkları:** 35 çiftin tamamında piksel farkları $\pm 255$ olup, satır $y \in [0, y_{\max}]$ ($y_{\max} \in \{7, 15, ..., 71\}$, 8'in tam katı bloklar) bölgesindedir; $y > y_{\max}$ satırları ise %100 piksel-birebir özdeştir.

### C. Şüpheli / İncelenmesi Gereken Konular (Şüpheli / İncelenmeli)
1. **Gri Bölge Eşleşmeleri (SSIM ≥ 0,94):** `full-color_0013.png` (SSIM=0,9647, pHash=8) gibi çiftler pHash > 6 olduğu için "farklı kaynak" sayılmıştır. Bu ayrımın doğruluğu görsel montajlarla ve piksel farklarıyla doğrulanmalıdır.
2. **48 CLEAN–Stego Ortak Ailesi:**
   - Bu 48 aile, 48 birebir görüntü çifti anlamına gelmemektedir.
   - Bu 48 aile toplamda **102 görüntü** barındırmaktadır (42 aile 2'şer görüntü, 6 aile 3'er görüntü içermektedir).
   - Bu ailelerin içerdiği görsellerin boyutları, geometrik hizalamaları ve piksel düzeyinde cover-stego ilişkisi taşıyıp taşımadığı H1-A kapsamında incelenecektir.
3. **17 MD5 Grubunun Orijinal Splitteki Etkisi:** PVD içindeki 17 splitler arası kopya veri sızıntısıdır; ancak bu sızıntının 4 sınıflı genel model başarımı üzerindeki net etkisi henüz izole edilip ölçülmemiştir. Sızıntının varlığı ile modelin bundan ne ölçüde faydalandığı ayrı konulardır.
4. **±255 Farkın Gömme Yöntemiyle Uyumu:** LSB etiketli görsellerde $\pm 1$ yerine $\pm 255$ fark görülmesi ve 1 ya da 254 değerlerinin hiç bulunmaması, yöntemin geleneksel 8-bit LSB gömmesi ile tutarsız olduğunu göstermekle birlikte, tek başına etiketleme hatasını kanıtlamaz; stego öncesi 1-bit ikilileştirme veya farklı bir gömme boru hattı olasılığı da bulunmaktadır.

### D. Henüz Doğrulanmayan Gözlem, Hipotez ve Çıkarımlar (Henüz Doğrulanmadı)
1. **Piksel Tabanlı Modelde Kestirme Yol Hipotezi:** Piksel tabanlı derin öğrenme modeli henüz eğitilmemiştir; şu ana kadar yalnızca metadata (dosya boyutu ve çözünürlük) ile Random Forest sonuçları elde edilmiştir. Derin öğrenme modelinin gerçekten piksellerdeki steganografik izler yerine bu kestirmeleri öğrenip öğrenmeyeceği henüz doğrulanmamış temel araştırma hipotezimizdir.
2. **CLEAN–Stego Kestirme Farkı Gözlemi:** CLEAN sınıfında stego öneklerinin (`android-icon_`, `full-color_`, `gray_`, `pokemon_`) bulunmaması somut bir gözlemdir; ancak bu önek/içerik ayrımının derin öğrenme modelinin sınıflandırma kararlarında kestirme yol oluşturup oluşturmadığı henüz doğrulanmamış bir hipotezdir.
3. **Çapraz Yöntem Sızıntısının Çok Sınıflı ve İkili Görevlerdeki Farklı Etkisi:** Aynı kapağın LSB ve BPCS sürümleri farklı splitlere dağılmışsa iki yönlü etki araştırılmalıdır.
4. **CLEAN Sınıfının Kaynak Kökeni (Düzeltme):** Önceki kayıtlarda CLEAN sınıfının stego sınıflarından tamamen farklı veya bilinmeyen bir kaynaktan derlendiği yönündeki çıkarım yazar yanıtıyla düzeltilmiştir. Doğrulanmış durum: CLEAN sınıfı da aynı dört açık koleksiyondan (Android App Icons, Pokemon Image Dataset, BOSSBase 1.01 ve Large-Scale Fish Dataset) seçilen temiz görüntülerden üretilmiştir; ancak birebir cover–stego dosya eşleştirmesi korunmamıştır.
5. **35 Çift İçin 3 Alternatif Hipotez:**
   - *Hipotez A (Aynı Kapağın İki Stego Sürümü):* Görseller aynı kapağa farklı yüklerle gömülmüştür.
   - *Hipotez B (Ortak Şablon + Farklı Üst İçerik):* Görseller ortak bir alt şablona sahip sentetik formlar olup üst bölge içerikleri bağımsız üretilmiştir.
   - *Hipotez C (Üst Bölgede Bağımsız İçerik Farkı):* Üst bölge steganografi dışı bir manipülasyonla değiştirilmiştir.
6. **Görsel İçerik Türü (Renk Barları / Grafikler):** Görsellerin test şablonu veya grafik benzeri yapıda olduğu izlenimi doğrulanmamış bir görsel hipotezdir.
7. **Yazar Yanıtı Sonrası Henüz Doğrulanmayan Açık Sorular:**
   - Gömmenin RGB kanallarına bağımsız uygulanıp uygulanmadığı.
   - LSB sınıfındaki değişen piksel sayısının sabit mesaj uzunluğundan kaynaklanıp kaynaklanmadığı.
   - Her cover görüntüsünün hangi stego görüntüsüyle eşleştiği.
   - Renk sayısı farklılıklarının kesin üretim nedeni.
   - Yazarın bildirdiği görsel örüntülerin (LSB: başlangıç noktasından itibaren yatay tarama çizgileri; PVD: sol sınırda aralıklı 3×3 kümeler; BPCS: dokulu 8×8 bloklar) bağımsız deneysel doğrulaması.

---

## 6. Yöntemsel Sınırlılıklar ve Teknik Karşılaştırmalar

### Boyut Eşleştirilmiş Testin (Matched-Pair Subset) Sınırlılığı
Boyut eşleştirilmiş alt küme değerlendirmesi, test kümesinde dosya boyutu (±%10) ve çözünürlüğü ($W \times H$) aynı olan CLEAN–stego çiftlerini eşleştirerek boyut kestirmesini nötrlemektedir.  
**Önemli Sınırlılık:** Bu yöntem dosya boyutu ve çözünürlüğü kontrol altında tutsa da, eşleştirilen çiftlerin görsel içerik kaynağını (anlamsal alanını) kontrol etmemektedir (örneğin bir `CLEAN_` görseli ile bir `pokemon_` stego görseli eşleştirilebilmektedir). Dolayısıyla içerik/doku kaynaklı önyargıları tamamen ortadan kaldırmaz.

### 3.389 Bileşen ile 3.593 Aile Sayısı Farkının Teknik Nedeni
1. **Algoritmik pHash Farkı:** 
   - `resplit_feasibility.py` scriptinde elle yazılmış 64-bitlik özel bir DCT fonksiyonu (`custom_phash`) kullanılmıştır. Bu fonksiyon, dosya adı aynı olan 793 çift üzerinde pHash ≤ 6 koşulunu sağlayan **374 aday kenar** üretmiştir.
   - `analyze_followup.py` scriptinde ise standart `imagehash.phash(RGB)` kütüphane fonksiyonuna geçilmiştir. Bu kütüphane fonksiyonu aynı 793 çift üzerinde pHash ≤ 6 koşulunu sağlayan yalnızca **118 aday kenar** bulmuştur.
2. **Kenar Sayısı ve Bileşen Birleşimi:**
   - `resplit_feasibility.py` daha fazla kenar (407 kenar) bulduğu için graf düğümlerini daha fazla birleştirmiş ve 3.795 düğüm **3.389 bileşene** toplanmıştır.
   - `analyze_followup.py` daha az kenar (33 MD5 + 118 dosya adı + 54 global = 205 kenar) bulduğu için daha az birleşme olmuş ve **3.593 aileye** bölünmüştür.
3. **MD5 Kopyalarının Ele Alınışı:**
   - `resplit_feasibility.py` 3.795 dosyanın tamamını koruyarak plan yapmıştır.
   - `analyze_followup.py` 33 MD5 kopyasını veri setinden atarak 3.762 benzersiz dosyayı ailelere atamıştır.

---

## 7. Açık Problemler ve Sonraki Değerlendirmeler
1. **Muhafazakâr Aile Sürümü İhtiyacı:** Özel pHash (`custom_phash`) ile kütüphane (`imagehash`) sonuçlarının birleşiminden (union) oluşan, her iki yöntemin de yakaladığı sızıntı kenarlarını kapsayan daha ihtiyatlı/muhafazakâr bir aile kümesi oluşturulması potansiyeli değerlendirilmelidir. Şimdilik yeni bir veri bölmesi yapılmayacaktır.
2. **Alternatif Aile Önerisi ("Aynı Ad + Aynı Çözünürlük + SSIM ≥ 0,90"):** pHash eşiğine takılmadan yapısal benzerliğe dayanan bu kural alternatif bir aileleme yaklaşımı olarak değerlendirilmeli; mevcut 3.593 aileye etkisi hesaplanmalı ancak piksel farkı analizlerinin sonuçları görülmeden kesin yöntem olarak uygulanmamalıdır.
3. **CLEAN–Stego Eşleşme Belirsizliği (Güncellendi):** Yazar yanıtıyla CLEAN sınıfının aynı dört açık koleksiyondan seçilen temiz cover görüntülerine dayandığı doğrulanmış, ancak birebir cover–stego dosya eşleştirmesinin korunmadığı bildirilmiştir. Dolayısıyla her cover görüntüsünün hangi stego görüntüsüyle eşleştiği hâlen açık sorudur.
4. **PVD Sınıfındaki Eksiklik ve Kopyalar (Doğrulandı):** PVD sınıfındaki 45 görüntülük eksikliğin kasıtsız olduğu ve `full-color_` alt grubundan kaynaklandığı, ayrıca 33 birebir aynı MD5 kopya çiftinin bulunduğu (tekilleştirme sonrası 882 benzersiz PVD görüntüsü) ve ilk veri seti sürümünde hash tekilleştirmesi yapılmadan rastgele bölme gerçekleştirildiği doğrulanmıştır. Bu durum `train`/`validation`/`test` arasında veri sızıntısı riski oluşturmaktadır.
5. **Gri Bölge Ayrımı:** Katı pHash eşiğinden kaynaklanan gizli sızıntı riski.

---

## 8. H1 Aşaması Özeti ve Tamamlanma Durumu

- [x] **Ön İnceleme ve Doğrulamalar:** Kod, doküman ve zaman damgası denetimi.
- [x] **Çözünürlük ve Önek Dağılımı:** 3.795 dosyanın çapraz tablolarının çıkarılması (`cozunurluk_sinif_dagilimi.csv`, `onek_sinif_dagilimi.csv`, `cozunurluk_onek_capraz_tablo.csv`).
- [x] **Çapraz Yöntem Çiftleri ve Piksel Analizi:** 793 çapraz çiftin taranması ve 35 `full-color_` LSB-BPCS çiftinin piksel farklarının taranması (`capraz_cift_analizi/`, `lsb_bpcs_piksel_analizi/`).
- [x] **Piksel Değer Pürlüğü ve Şablon Analizi:** 3.795 görselin tamamında {0,255} pürlüğü ve 674 `full-color_` görselinde 611 farklı alt şablon saptanması (`tum_veri_piksel_analizi.py`).
- [x] **Bit Düzlemi Hipotezi ve Korelasyon İncelemesi:** RGB kanalları, uzamsal geçişler ve dosya boyutu-karmaşıklık Spearman korelasyonları (`bit_duzlemi_hipotezi/`).
- [x] **H1 Karar Raporu:** Alternatif veri setleri, metodolojik sınırlar ve karar seçeneklerinin belgelenmesi (`çıktı_klasörü/h1/h1_karar_raporu.md`).
- [x] **H1 Nihai Kararı:** **Seçenek 2 (Mevcut veri setiyle ek önlemler ve metodolojik sınırlarla devam)** seçilmiştir.

---

## 9. Bit Düzlemi (Bit-Plane) Görselleştirmesi Bulguları (Yazar Tarafından Doğrulandı)

### A. Doğrulanan Tanım
H1 aşamasında ortaya konan bit düzlemi hipotezi, veri seti yazarı Christopher Limawan'ın yanıtıyla **kesinleşmiş bilgi** hâline gelmiştir. Veri setindeki görüntüler orijinal fotoğraflar değil, orijinal RGB görüntülerinin **0. bit düzlemi görselleştirmeleridir**. Kullanılan dönüşüm:

$$R(x,y,c) = ((I(x,y,c) \ \& \ 1) \times 255)$$

Her renk kanalının en düşük anlamlı biti (LSB) alınarak 0 veya 255 değerine dönüştürülmüştür. Dolayısıyla görüntülerin yalnızca $\{0, 255\}$ değerlerini içermesi artık bir hipotez değil, doğrulanmış üretim biçimidir.

### B. Hipotezi Destekleyen Bulgular
1. **İkili Değer Pürlüğü:** 3.795 görselin tamamında piksel kanal değerleri yalnızca $\{0, 255\}$ değerlerinden oluşmaktadır (ara değerler 1..254 hiç yoktur).
2. **±255 Fark Mekanizması:** 35 `full-color_` LSB-BPCS çiftinde görülen $\pm 255$ farklar, 1-bitlik düzlemde bir bitin terslenmesinin ($0 \leftrightarrow 1$) 8-bit uzamsal alanda $0 \leftrightarrow 255$ olarak görselleştirilmesi mekanizmasıyla tutarlıdır.
3. **Yüksek Frekanslı Uzamsal Beneklilik:** `test/CLEAN/CLEAN_00007.png` ve `train/CLEAN/CLEAN_00005.png` gibi görsellerde kenar geçiş yoğunluğunun yüksek olması ($\approx 0,48 - 0,49$), binlerce mikro bağlı bileşen içermesi ve 8x8 blok varyansının homojen olması, yüksek entropili ikili bit düzlemleriyle benzerlik göstermektedir.
4. **Dosya Boyutu ve Sıkıştırma Korelasyonu:** PNG sıkıştırmasında (Deflate) dosya boyutu ile BPCS karmaşıklığı ($\alpha$) arasında CLEAN sınıfında $\rho = +0,799$ ($p < 10^{-200}$), yatay geçiş oranı ile $\rho = +0,801$, ortalama çalışma uzunluğu (run-length) ile $\rho = -0,770$ düzeyinde çok güçlü Spearman korelasyonu saptanmıştır. Bu durum dosya boyutunun doğrudan bit düzlemi karmaşıklığının fiziksel bir sonucu olduğunu destekler (korelasyondur, nedensellik değildir).

### C. Hipoteze Karşı Olan Bulgular
1. **Dokümantasyon Sessizliği:** `README.md` ve `split_visualization.html` dosyalarında "bit plane", "LSB plane", "extraction", "visualization" veya benzeri hiçbir açıklama yer almamaktadır; veri seti standart görüntü veri seti gibi sunulmuştur.
2. **Silüet ve Maske Yapıları:** `test/CLEAN/CLEAN_00005.png` (48×48, %91,8 siyah) ve `validation/CLEAN/CLEAN_00007.png` (64×64, %92,7 siyah) gibi görseller homojen gürültü yerine belirgin monolitik silüet/maske yapıları içermektedir. Doğal fotoğrafların LSB düzlemlerinde bu denli homojen büyük siyah bloklar beklenmez.
3. **Renkli Kanallar (Güncellendi):** CLEAN sınıfında 220 görselin ve stego sınıflarının büyük kısmının 8 köşe rengi içermesi, tek kanallı ikili maske yerine 3 renk kanalının (R, G, B) birlikte görselleştirildiğini göstermektedir. Yazar yanıtıyla tüm görüntülerin `R(x,y,c) = ((I(x,y,c) & 1) * 255)` formülüyle 3 kanaldan 0. bit düzlemi projeksiyonu olduğu doğrulanmıştır; ancak steganografik gömme işleminin RGB kanallarına bağımsız uygulanıp uygulanmadığı henüz doğrulanmamıştır.

### D. Yazar Yanıtı Sonrası Açık Kalan Noktalar
1. Gömme işleminin RGB kanallarına bağımsız uygulanıp uygulanmadığı.
2. LSB sınıfındaki değişen piksel sayısının sabit mesaj uzunluğundan kaynaklanıp kaynaklanmadığı.
3. Her cover görüntüsünün hangi stego görüntüsüyle eşleştiği (birebir eşleştirme korunmamıştır).
4. Renk sayısı farklılıklarının kesin üretim nedeni.

---

## 10. H1 Karar Seçenekleri, Alternatif Veri Setleri ve Yazar İletişimi

### A. Alınan Karar
**Seçenek 2: Mevcut veri setiyle ek önlemler alarak devam etmek.**  
Araştırmanın temel katkısı: *"İkili/Sentetik Steganaliz Veri Setlerinde Kestirme Öğrenme ve Metodolojik Sınırların Adli Bilişim Analizi"* olarak tanımlanmıştır. Sonuçların doğal fotoğraflara genellenemeyeceği bilimsel bir sınırlılık olarak raporlanacaktır.

Ayrıntılı karşılaştırma ve değerlendirme: `çıktı_klasörü/h1/h1_karar_raporu.md`.

### B. Alternatif Veri Setleri Araştırma Kaynakları
- **BOSSbase 1.01:** 10.000 adet 512×512 gri tonlamalı uncompressed RAW/PGM fotoğraf. Yalnızca COVER içerir; stego türevleri HuggingFace veya araştırmacılar tarafından üretilir. Kaynak: [Binghamton University DDE Lab](http://dde.binghamton.edu/download/).
- **BOWS2:** ~10.000 adet 512×512 gri tonlamalı doğal fotoğraf. Kaynak: [Mendeley Data](https://data.mendeley.com/datasets/kb3ngxfmjw/1).
- **ALASKA II:** Doğal heterojen fotoğraflar, 40+ kamera modeli, modern adaptif steganografi (JMiPOD, J-UNIWARD, UERD) ve hazır COVER/STEGO etiketleri. Kaynak: [Kaggle ALASKA2](https://www.kaggle.com/c/alaska2-image-steganalysis). (30+ GB boyutundadır, 6 haftalık takvim için hesaplama yükü yüksektir).

### C. Veri Seti Yazarları İletişim Durumu (Yanıt Alındı)
Mendeley veri seti yazarları Sandyka Bala (`sandyka.bala@binus.ac.id`) ve Christopher Limawan (`christopher.limawan@binus.ac.id`) (Bina Nusantara University, Endonezya) için hazırlanan taslak (`çıktı_klasörü/yazar_iletisim_taslagi.md`) doğrultusunda Christopher Limawan'dan ayrıntılı teknik e-posta yanıtı alınmıştır. Doğrulanan bilgiler ve açık sorular Bölüm 13'te kayıt altına alınmıştır.

---

## 11. Çalışma Ortamı ve Donanım Mimarisi

1. **Yerel Ortam (Antigravity):**
   - Veri seti denetimi, dosya ve metadata analizi.
   - Piksel istatistiklerinin derlenmesi ve ön işleme.
   - H2 aşamasındaki hafif klasik makine öğrenmesi modelleri (Lojistik Regresyon, Random Forest).
   - Kod geliştirme, dokümantasyon ve raporlama.
2. **Google Colab (Bulut GPU):**
   - H3 aşamasındaki derin öğrenme (CNN / steganaliz modelleri) eğitimi ve doğrulaması.
   - Donanım: NVIDIA T4 veya üzeri GPU.
   - Google Drive entegrasyonu: Ağırlıkların (`best_model.pt`), eğitim geçmişinin (CSV) ve checkpoint'lerin kalıcı saklanması.
   - Tekrar çalıştırılabilir Jupyter Notebook mimarisi.

---

## 12. H2 ve H3 Yol Haritası

- [ ] **Aşama H2 – Kestirme Yol Analizi ve Baseline Deneyleri (Yerel — Kapsam Sınırlı Tamamlama):**
  - *Kapsam Notu (H2_OZET_RAPORU.md ile Uzlaştırılmış Durum):* H2 aşamasında araştırma sorusunun ana ayağını oluşturan Deney 1, Deney 3, C1/C2 ablasyonları, kaynak ailesi/`gray_` analizleri, kontrollü 8-renk deneyi, LOFO, 5-tohum kararlılığı, bootstrap ve sızıntı analizleri tamamlanmıştır. Buna karşın `h2_deney_plani.md` içinde planlanan **Deney 2**, **Deney 4-A (D1)** ve **Deney 4-B (D2)** mevcut kayıtlara göre çalıştırılmamıştır; bu nedenle H2 yalnızca yürütülen deneyler kapsamında tamamlanmış sayılmakta, planın tamamı bitirilmiş olarak işaretlenmemektedir.
  - [x] Güvenli Birleştirme: `split + "/" + class + "/" + filename` bileşik anahtarıyla 3.795 satırlık tam özellik matrisi oluşturuldu ve doğrulandı (`çıktı_klasörü/h2/h2_ozellik_matrisi.csv`).
  - [x] Özellik Bağımlılıkları ve Doğrusal Ayrışım: 8 köşe rengi toplamı (1.0) ve $R=G=B$ ile $R \ne G$ tamamlayıcılığı incelenerek Lojistik Regresyon ve Random Forest için özellik listeleri ayrıştırıldı.
  - [x] Deney 1: Metadata Baseline (Grup A - LR: 5, RF: 5 özellik) tamamlandı.
    - *İkili Görev:* LR Acc: %57,2 (Macro F1: 0,565) | RF Acc: **%74,9** (Macro F1: 0,657). (RF'de dosya boyutu önemi: **%88,5**).
    - *4 Sınıflı Görev:* LR Acc: %36,0 (Macro F1: 0,290) | RF Acc: **%42,8** (Macro F1: 0,428). (RF'de dosya boyutu önemi: **%96,5**).
    - Rapor: `çıktı_klasörü/h2/deney1_metadata_raporu.md`.
  - [ ] Deney 2: Kaynak / Önek Tanısal Baseline (Grup B - LR: 4, RF: 5 özellik; yapay etiket sızıntısı analizi — *çalıştırılmadı; yalnızca özellikler `h2_ozellik_matrisi.csv` içinde hazırlanmıştır*).
  - [x] Deney 3: Piksel İstatistikleri Baseline (Grup C - LR: 17, RF: 18 özellik) tamamlandı.
    - *İkili Görev:* LR Acc: %89,1 (Macro F1: 0,859) | RF Acc: **%92,6** (Macro F1: 0,895). (STEGO Recall: **%98,4**).
    - *4 Sınıflı Görev:* LR Acc: %69,0 (Macro F1: 0,693) | RF Acc: **%83,0** (Macro F1: 0,830). (BPCS Recall: **%90,3**, PVD: **%82,6**, LSB: **%80,6**, CLEAN: **%78,5**).
    - Rapor: `çıktı_klasörü/h2/deney3_piksel_raporu.md`.
  - [x] C1 & C2 Ablasyon Deneyleri ve Renk Yapısı Analizi (Grup C alt bileşenleri) tamamlandı:
    - *Ablasyon C1 (Yalnızca 8 RGB Köşe Rengi Oranı - RF: 8, LR: 7):* İkili RF Acc: **%92,63** (Macro F1: 0,8959) — tek başına köşe renkleri tam Grup C başarımını yakalamaktadır! Çok sınıflı RF Acc: **%79,12** (Macro F1: 0,7913).
    - *Ablasyon C2 (Köşe Renkleri Hariç Diğer 10 Piksel Özelliği - RF: 10, LR: 10):* İkili RF Acc: **%91,93** (Macro F1: 0,8854), LR Acc: **%92,11** (Macro F1: 0,8894). Çok sınıflı RF Acc: **%81,40** (Macro F1: 0,8141).
    - *Renk Yapısı Doğrulaması (3.795 Görsel):* CLEAN sınıfının 738'i (%76,88) tam 2 renklidir (saf siyah-beyaz), 220'si (%22,92) 8 renklidir. LSB ve PVD sınıflarının **%100'ü** 8 renklidir. BPCS sınıfının ise 240'ı (%25,00) tam 2 renklidir (tamamı `gray_` tabanlıdır), 719'u (%74,90) 8 renklidir.
    - Rapor ve CSV'ler: `çıktı_klasörü/h2/ablation_c1_c2_raporu.md`, `sinif_bazli_renk_dagilimi.csv`, `deney3_c1_c2_karsilastirma.csv`.
  - [x] Kaynak Ailesi ve Renk Özellikleri İlişkisi Analizi tamamlandı:
    - *Kaynak-Sınıf Ayrışımı:* 960 CLEAN görselinin tamamı `other` (`CLEAN_`) ailesindedir; STEGO sınıflarının 4 ailesinden (`android-icon_`, `full-color_`, `gray_`, `pokemon_`) CLEAN içinde 0 adet bulunmaktadır.
    - *gray_ Ailesi Karşılaştırması:* `gray_` ailesinde BPCS'nin 240'ı da (%100) 2 renklidir ($R=G=B=1,0000$ eşitliği korunmuştur); buna karşın `gray_` LSB (%100) ve `gray_` PVD (%100) görsellerinin tamamı 8 renk içermektedir ve $R=G=B$ eşitliği piksellerin küçük bir kısmında bozulmuştur (`r_eq_g_eq_b_ratio`: LSB'de `0,9751`, PVD'de `0,9887`). *(Not: 8 renk gözlemi doğrulanmıştır; ancak bu durumun gömmenin RGB kanallarına bağımsız uygulanmasından mı yoksa farklı bir kanal işleme / ön-son işlem adımından mı kaynaklandığı henüz yazar tarafından doğrulanmamış olası bir açıklamadır.)*
    - *Kestirme Öğrenme Yorumu:* İkili sınıflamadaki %92,63 doğruluğun steganografik izden çok CLEAN ile STEGO kaynak aileleri arasındaki yapısal renk farkından (2 renk vs 8 renk) beslendiği kaydedildi.
    - *Test Seti Beyanı:* Test seti üzerinde model eğitilmemiş ve başarım hesaplanmamıştır; betimsel sayımlar H1 envanteri kayıtlarıyla sınırlandırılmıştır.
    - Rapor: `çıktı_klasörü/h2/kaynak_ailesi_renk_analizi.md`.
  - [x] Kaynak Etkisi Kontrollü Deneyleri ve Sızıntı Analizi tamamlandı:
    - *C1 Kontrollü Renk Sınıflandırması:* İkili RF Acc: **%92,63** (Macro F1: 0,8959), LR: %79,82. Çok sınıflı RF Acc: **%79,12** (Macro F1: 0,7913), LR: %50,18.
    - *STEGO Ortak Aile Dengesi:* CLEAN hariç BPCS, LSB ve PVD sınıflarının 4 kaynaktan 3'ünde tam dengeli (240'ar), `full-color_` ailesinde PVD'de 45 eksik (195) olduğu ve adil karşılaştırılabilir bir alt küme oluşturduğu tespit edildi.
    - *Kontrollü gray_ 3 Sınıflı Görev (BPCS vs LSB vs PVD):* Train (496) ve Validation (108) örnekleri üzerinde LR ve RF modelleri **%100 doğruluk ve 1.0000 Macro F1** elde etti. Bu ayrışmanın ampirik kaynağı, sınıfların gözlemlenen kanal eşitliği oranlarının keskin biçimde farklılaşmasıdır (`r_eq_g_eq_b_ratio` BPCS'de `1,0000`, LSB'de `0,9751`, PVD'de `0,9887`; bu gözlemin arkasındaki gömme mekanizmasının kanallara bağımsız uygulanıp uygulanmadığı henüz doğrulanmamış açık sorudur).
    - *Train-Validation Sızıntı Taraması:* 33 MD5 grubundan 7 grubun train ile validation arasında birebir kopya olduğu (tamamı PVD); pHash ($d \le 4$) taramasında ise train-validation arasında 68 yakın görsel çifti saptandı (34 aynı sınıf, 34 farklı sınıf).
    - Rapor ve CSV'ler: `çıktı_klasörü/h2/kaynak_etkisi_kontrollu_analiz.md`, `kontrollu_c1_renk_sonuclari.csv`, `stego_ortak_aile_dagilimi.csv`, `gray_ailesi_siniflandirma_sonuclari.csv`, `tum_md5_tekrar_envanteri.csv`, `train_val_phash_yakin_eslesmeler.csv`.
  - [x] H2 Kapanış Analizleri ve Doğrulamaları tamamlandı:
    - *Sayısal Tutarsızlık Çözümü:* Deney 3 (class_weight='balanced': Acc=0,9263, F1=0,8954) ile Kapanış (class_weight=None: Acc=0,9246, F1=0,8926) arasındaki farkın parametre kaynaklı olduğu belgelendi; resmi referans olarak 'balanced' kabul edildi.
    - *LOFO ve Alternatif Açıklamalar:* Aile dışarıda bırakıldığında başarımın gerilediği, gray_ ailesi dışarıda kaldığında C1'in (%70,37) Tam C'den (%32,41) yüksek kalmasının R=G=B homojenliği ve doku uyuşmazlığıyla ilişkili olduğu karışıklık matrisleriyle belgelendi.
    - *RF Tohum Değişkenliği (5 Seed - balanced):* Binary C1 F1: 0,8933 ± 0,0018, Binary Tam C F1: 0,8927 ± 0,0030, Multi Tam C F1: 0,8285 ± 0,0056 (model stabilitesi yüksek).
    - *MD5 + SSIM (>=0.90) Sızıntı Analizi:* 20 yüksek benzerlikli görsel çıkarıldığında F1'in 0,8954 -> 0,9073 olduğu (belirgin performans düşüşü gözlenmediği) kaydedildi. 35 çiftin 16'sının farklı splitler arasında (8 train-val, 8 train-test) olduğu saptandı. Toplam 37 train-diğer split eşleşmesi envantere döküldü.
    - *Yeni Kontrollü Deney (Yalnızca 8 Renkli Görseller):* Renk sayısı eşitlendiğinde (220 CLEAN, 2.594 STEGO) Macro F1'in 0,50-0,58 bandına gerilediği, ancak Balanced Acc (LR: 0,70-0,76) ve ROC AUC (0,77-0,81) metriklerinin şans düzeyinin üzerinde kaldığı belgelendi. Kalan ayrışmanın steganografik izlerden mi yoksa kaynak/içerik yapısından mı kaynaklandığının mevcut verilerle ayrıştırılamadığı kaydedildi.
    - *Test Seti Beyanı ve Dil Düzeltmeleri:* Test setinin geçmişte incelendiği ve ilk metadata deneyinde performans hesaplandığı açıkça kayda geçirildi; H3 boyunca model geliştirme için kullanılmayacağı taahhüt edildi. Aşırı kesinlik içeren dil bilimsel sınırlara çekildi.
    - Kapsamlı Rapor: `H2_OZET_RAPORU.md`.
  - [ ] Deney 4-A (D1): Sızıntısız Birleşik Baseline (Grup A + C - LR: 22, RF: 23 özellik — *mevcut kayıtlara göre çalıştırılmadı*).
  - [ ] Deney 4-B (D2): Sızıntılı Tanısal Birleşik Baseline (Grup A + C + B - LR: 26, RF: 28 özellik — *mevcut kayıtlara göre çalıştırılmadı*).
- [x] **Aşama H3 – Derin Öğrenme Eğitimi ve Karşılaştırma (Google Colab — Tamamlandı):**
  - [x] **Protokol ve Veri Hattı Hazırlığı:** `h3_deney_plani.md`, `h3_yama_veri_hatti.py`, `h3_yama_baseline.py`, `make_notebook.py`, `h3_cnn_steganalysis.ipynb`, `README_COLAB.md` ve `çıktı_klasörü/h3/H3_Colab_Paketi_YENI.zip` (`test/` hariç) hazırlandı.
  - [x] **Güncel Ön İşleme Kuralı (Protokol):** Zero-padding kaynaklı boyut kestirmesi riskini önlemek için 64 pikselden küçük 24 görsel (Train: 16, Val: 4, Test: 4) ana akıştan filtrelenmiştir (Train: `2.640`, Val: `566`). İnterpolasyonlu resize yapılmaksızın eğitimde rastgele `64×64` yama, doğrulamada 9 deterministik `64×64` yama + görüntü düzeyinde olasılık ortalaması (Soft Voting Pooling) ve 4 deterministik girdi varyantı (`rgb`, `channel_r`, `channel_g`, `channel_b`) uygulanmıştır.
  - [x] **Küçük Ölçekli Yerel Testler ve Kuru Doğrulama:** `scratch/test_pipeline_unit.py`, `scratch/dry_run_pipeline.py`, `scratch/dry_run_post_fix.py`, `scratch/audit_test_isolation.py`, `scratch/verify_notebook_content.py` ve 1 epoch'luk `micro_run` duman testleri tamamlandı.
  - [x] **Tam Kapsamlı CNN (12 Koşul) ve Yama RF Baseline Eğitimi (Google Colab `Tesla T4`, `QUICK_TEST = False`):** `4` varyant (`rgb`, `channel_r`, `channel_g`, `channel_b`) × `3` tohum (`42, 100, 2024`) toplam `12` CNN koşulu ile `RF_Patch_Baseline` (`seed = 42`) tamamlandı. 12 `history_*.csv`, 13 `image_predictions_*.csv`, 13 `patch_predictions_*.csv` ve özet CSV'ler bağımsız olarak denetlendi (`0` uyuşmazlık).
  - [x] **H2–H3 Karşılaştırması ve H3 Kapanış Raporu:** Tam analiz `H3_OZET_RAPORU.md` dosyasına işlendi; `rgb` `all BAcc = 0.8514 ± 0.0205` (`AUC = 0.9461`), `8color` (`N=427`) `BAcc = 0.6440 ± 0.0617` (`AUC = 0.8346`) olarak doğrulandı.
- [ ] **Aşama H4 – Nihai Değerlendirme ve Test Seti Doğrulaması (Henüz Yapılmadı):**
  - Protokol (`H4_protokol.md`) aynen korunmaktadır (12 CNN koşulu, `RF_Patch_Baseline`, H2 C1 ve Tam C modelleri; 9-yama aritmetik ortalama ve `0.50` karar eşiği). Test kümesi (`569` / `565` geçerli görsel) kilitli tutulmakta olup tek seferlik nihai değerlendirme henüz başlatılmamıştır.

---

## 13. Veri Seti Yazarı Yanıtının Özeti (Christopher Limawan)

Veri seti hazırlayıcılarından Christopher Limawan'ın teknik sorularımıza verdiği e-posta yanıtı doğrultusunda aşağıdaki bilgiler proje kayıtlarına işlenmiştir:

### A. Doğrulanan Teknik Bilgiler
1. **Görüntülerin Üretim Biçimi:**
   - Veri setindeki görüntüler orijinal fotoğraflar değil, orijinal RGB görüntülerinin **0. bit düzlemi görselleştirmeleridir**.
   - Uygulanan işlem:
     ```text
     R(x,y,c) = ((I(x,y,c) & 1) * 255)
     ```
   - Her renk kanalının en düşük anlamlı biti (LSB) alınarak 0 veya 255 değerine dönüştürülmüştür. Görüntülerin yalnızca `{0, 255}` değerlerinden oluşmasının nedeni artık hipotez değil, yazar tarafından doğrulanmış bilgidir.
2. **CLEAN Sınıfı:**
   - Toplam **960** CLEAN görüntüsü bulunmaktadır.
   - **Android App Icons**, **Pokemon Image Dataset**, **BOSSBase 1.01** ve **Large-Scale Fish Dataset** koleksiyonlarından seçilen temiz cover görüntülerine aynı bit düzlemi projeksiyonu uygulanmıştır.
   - CLEAN görüntüleri ayrı bir klasörde `CLEAN_` ön ekiyle saklanmıştır.
   - CLEAN ve stego görüntüleri arasında **birebir cover–stego dosya eşleştirmesi korunmamıştır**. *(Önceki kayıtlardaki CLEAN sınıfının tamamen farklı veya bilinmeyen bir kaynaktan geldiği yönündeki yorum bu doğrultuda düzeltilmiştir.)*
3. **Sınıf Sayıları ve PVD Eksikliği:**
   - `CLEAN`: 960 | `LSB`: 960 | `PVD`: 915 | `BPCS`: 960.
   - PVD sınıfındaki 45 görüntülük eksikliğin **kasıtsız** olduğu ve `full-color_` alt grubundan kaynaklandığı doğrulanmıştır (`android-icon_`: 240, `pokemon_`: 240, `gray_`: 240, `full-color_`: 195).
4. **MD5 Kopyaları ve Veri Sızıntısı Riski:**
   - PVD sınıfında **33 birebir aynı MD5 kopya çifti** yazar tarafından doğrulanmıştır.
   - Tekilleştirme sonrası **882 benzersiz PVD görüntüsü** kalmaktadır.
   - İlk veri seti sürümünde dosyalar hash tekilleştirmesi yapılmadan rastgele bölünmüştür; bu durum `train`/`validation`/`test` arasında veri sızıntısı riski oluşturmaktadır.
5. **Klasik Steganaliz Yöntemleri:**
   - Chi-square ve RS gibi klasik yöntemlerin standart uygulamaları orijinal görüntü piksellerinin istatistiksel özelliklerine ihtiyaç duyar. Mevcut veri seti yalnızca 0. bit düzlemi görselleştirmelerini içerdiği için bu yöntemler mevcut veri biçimine standart hâlleriyle doğrudan uygulanamamıştır (önceki kayıtlardaki "uygulanamadı" ifadesinin teknik gerekçesi budur).

### B. Yazarın Açıkladığı Yöntemlere Özgü Görsel Örüntüler *(Henüz Bağımsız Doğrulanmadı)*
Yazarın açıklamasına göre yöntemlerin bit düzlemindeki tipik görsel örüntüleri şunlardır:
- **LSB:** Başlangıç noktasından itibaren yatay tarama çizgileri.
- **PVD:** Sol sınırda aralıklı 3×3 kümeler.
- **BPCS:** Dokulu 8×8 bloklar.

*(Not: Bu maddeler yazarın beyanı olarak kaydedilmiştir; bağımsız deneysel doğrulama olarak kabul edilmemektedir.)*

### C. Açık Sorular (Henüz Doğrulanmayan Konular)
- Gömmenin RGB kanallarına bağımsız uygulanıp uygulanmadığı.
- LSB sınıfındaki değişen piksel sayısının sabit mesaj uzunluğundan kaynaklanıp kaynaklanmadığı.
- Her cover görüntüsünün hangi stego görüntüsüyle eşleştiği.
- Renk sayısı farklılıklarının kesin üretim nedeni.

---

## 14. Salt Okunur Beyaz Piksel Konum Analizi (`train` + `validation`, N = 3.226)

Test kümesine erişilmeksizin, hiçbir dosya değiştirilmeden ve yeni model eğitimi yapılmadan yalnızca mevcut `train` (2.656 görsel) ve `validation` (570 görsel) bölmeleri üzerinde satır ve sütun bazlı yoğunluk profilleri incelenmiştir (`çıktı_klasörü/h3/konum_analizi/`). İkili `{0, 255}` temsilde tek kanallı değişimleri de görebilmek için hem **saf beyaz RGB** (`[255,255,255]`) hem de **kanal ortalama `255` oranı** (`mean(arr == 255)`) birlikte ölçülmüştür.

### A. CLEAN, LSB, PVD ve BPCS Sınıf Farklılıkları
- **Genel Saf Beyaz Yoğunluğu:**
  - `CLEAN` sınıfı her iki bölmede de en yüksek saf beyaz ortalamasına ve en yüksek medyan değerine sahiptir (`train`: ort. `0,3288 ± 0,1898`, medyan `0,4823`; `val`: ort. `0,3297 ± 0,1967`, medyan `0,4912`).
  - Stego sınıflarının genel saf beyaz ortalamaları birbirine yakın ve daha düşüktür (`train`: `LSB` `0,1921`, `PVD` `0,2070`, `BPCS` `0,2050`; `val`: `LSB` `0,1983`, `PVD` `0,2212`, `BPCS` `0,1946`), ancak sınıf içi standart sapma (`~0,15–0,18`) çok geniştir.
- **Train–Validation Tutarlılığı:** Tüm sınıflarda ve alt konum metriklerinde `train` ve `validation` profilleri neredeyse özdeş dağılım göstermektedir.

### B. Kaynak Ailelerinin Etkisi
- Sınıf içi yüksek varyansın ana nedeni kaynak aileleri arasındaki temel yoğunluk farklarıdır: `gray_` ailesi ortalama `~0,47–0,49` saf beyaz yoğunluğuna sahipken, `pokemon_` (`~0,055–0,085`), `full-color_` (`~0,104–0,130`) ve `android-icon_` (`~0,121–0,158`) çok daha düşük saf beyaz yoğunluğuna sahiptir.
- Aynı yoğunluk değişimi farklı ailelerde zıt yönde saf beyaz etkisi oluşturabilmektedir: Örneğin `gray_` `LSB`'de ilk 8 satırda (`y = 0..7`) saf beyaz `0,4985`'ten `0,0566`'ya düşerken (`R=G=B` eşitliğinin bozulması), siyah zemini baskın `pokemon_` `LSB`'de kanal=`255` yoğunluğu ilk 8 satırda `0,2128`'den `0,4618`'e yükselmektedir.

### C. Satır ve Sütun Örüntüleri
- **LSB (İlk Satır Odaklı Örüntü):** `train` ve `validation` genelinde ilk 8 satır (`y = 0..7`) saf beyaz ortalaması `0,0577` (train) / `0,0576` (val) iken `y ≥ 16` bölgesinde `0,2006` / `0,2061` düzeyindedir. Kanal=`255` ortalamasında ise ilk 8 satır daha yüksektir (`0,4379` vs `0,3451` train; `0,4350` vs `0,3538` val). Keskin geçiş sınırı aile/çözünürlüğe göre değişmektedir (`full-color_`: `y = 0..2`, `pokemon_` ve `gray_`: `y = 0..7`, `android-icon_`: `y = 0..15`).
- **PVD (Sol Sınır Odaklı Örüntü):** Sol sütunlarda (`x = 0..8`) PVD'ye özgü periyodik bir fark gözlenmiştir. `gray_` PVD'de `x = 0..2` saf beyazı `0,3294` iken `x ≥ 16`'da `0,4988` düzeyindedir; `pokemon_` PVD'de `x = 0, 2, 3, 5, 6, 8` sütunlarında kanal=`255` ortalaması ~`0,33` olup `x ≥ 9`'da ~`0,04–0,06`'ya düşmektedir; `full-color_` PVD'de `x = 0, 2, 5` sütunlarında belirgin tepe noktaları görülmektedir (`c0_3_c = 0,2915`, `c_rest16_c = 0,4124`).

### D. BPCS İçin 8 Piksel Periyodik Örüntü
- BPCS sınıfında tüm stego kaynak ailelerinde (`android-icon_`, `full-color_`, `gray_`, `pokemon_`) sütun indeksine göre **8 piksellik periyodik (`x mod 8`) testere örüntüsü** gözlenmiştir. Bu nedenle BPCS'de görüntü içi sütun profili standart sapması (`col_std_mean`: train `0,1524`, val `0,1493`) diğer üç sınıfın (`0,048–0,061`) yaklaşık 3 katıdır.
- Örneğin `gray_` BPCS'de `x = 0, 8, 16` sütunlarında kanal=`255` ortalaması `0,134–0,135` iken `x = 1, 9`'da `0,717–0,719`, `x = 2, 10`'da `0,834–0,835` düzeyindedir. Ek olarak `full-color_` BPCS görsellerinin %98,11'inde (`208/212`) ilk 8 satır (`y = 0..7`) saf beyaz yoğunluğu (`0,1916`), `y ≥ 16` bölgesinden (`0,1287`) yüksektir.

### E. Gözlemsel Sınırlılık ve Bilimsel Konumlandırma
> [!IMPORTANT]
> Yukarıdaki satır, sütun ve 8 piksel periyodik örüntüler **yalnızca mevcut `train` ve `validation` verileri üzerindeki gözlemsel bulgulardır**. Birebir cover–stego eşleştirmesi bulunmadığından bu bulgular tek başına steganografi yöntemlerinin iç çalışma mekanizmasını kesin olarak kanıtlamaz ve bir derin öğrenme (CNN) modelinin eğitim sırasında bu örüntüleri öğrendiğini göstermez.

---

## 15. H3 Durum Uzlaştırması ve Yama Konumu Değerlendirmesi

### A. H3 Dosyaları ve Deney Kayıtlarının Uzlaştırması *(8 Aralık 2026 — Eğitim Öncesi Durum Tespiti)*
*(Not: Aşağıdaki 3 madde, Colab tam eğitimi başlatılmadan önceki 8 Aralık 2026 tarihli yerel çalışma alanı tespitidir; 9 Aralık 2026'da tamamlanan tam kapsamlı H3 deney sonuçları Bölüm 16'ya işlenmiştir.)*
1. **Tamamlanan H3 Hazırlık ve Küçük Ölçekli Yerel Testler:**
   - H3 protokolü (`h3_deney_plani.md`), yama hattı (`h3_yama_veri_hatti.py`, `h3_yama_baseline.py`), parametrik Colab defteri (`make_notebook.py` -> `h3_cnn_steganalysis.ipynb`, varsayılan `QUICK_TEST = True`) ve Colab veri paketi (`çıktı_klasörü/h3/H3_Colab_Paketi.zip`) hazırlanmıştır.
   - Birim ve kuru doğrulama betikleri (`scratch/test_pipeline_unit.py`, `scratch/dry_run_pipeline.py`, `scratch/dry_run_post_fix.py`, `scratch/audit_test_isolation.py`, `scratch/verify_notebook_content.py`) ile 48 train / 24 validation görselli 1 epoch'luk `rgb` duman testi (`scratch/micro_run_test.py` -> `çıktı_klasörü/h3/micro_run/`) ve küçük ölçekli RF testi (`scratch/micro_run_with_rf.py`) yürütülmüştür.
2. **Önceki CNN Deneyleri ve Doğrulama Kayıtları (Bulunmadı):**
   - Hem `h3_cnn_steganalysis.ipynb` hem de `çıktı_klasörü/h3/backup_pre_fix/h3_cnn_steganalysis.ipynb` dosyalarında tüm kod hücrelerinin çıktıları boştur (`outputs: []`).
   - `çıktı_klasörü/h3/` altında planlanan **12 CNN deney koşuluna** (`4 varyant × 3 tohum`) veya tam kapsamlı Yama Düzeyi RF Baseline'a ait hiçbir `logs/history_*.csv`, `checkpoints/best_model_*.pt`, `predictions/*.csv` veya özet CSV (`h3_cnn_tum_deney_sonuclari.csv`, `h3_rf_baseline_sonuclari_seed_42.csv`) bulunmamaktadır (`micro_run/logs/` klasörü de boştur).
   - Yalnızca `micro_run` duman testinde üretilen `micro_best_model_rgb.pt`, `micro_image_predictions_rgb.csv` ve `micro_patch_predictions_rgb.csv` mevcuttur; bu 1 epoch'luk testte model 216 doğrulama yamasının tamamını `1` (STEGO) olarak tahmin etmiştir (`pos_name` doğruluğu tüm konumlarda `0,6667`, `full-color_` `is_upper_72` doğruluğu her iki grupta `1,0`).
3. **Tam Kapsamlı CNN Eğitimi ve H4 Test Değerlendirmesi:**
   - Tam kapsamlı H3 CNN eğitimi ve tam RF yama baseline henüz çalıştırılmamıştır.
   - H4 test kümesi değerlendirmesi henüz yapılmamıştır; `test/` kümesi kilitli tutulmaktadır.

### B. Yama Konumu Analizinin Yazar Bilgileri Işığında Yorumlanması
- `h3_deney_plani.md` ve `h3_cnn_steganalysis.ipynb` içindeki `is_upper_72` (`crop_y < 72`) metriği, H1'deki 35 `full-color_` LSB–BPCS çifti gözlemi üzerine kurgulanmıştı.
- Mevcut gözlemsel konum analiziyle birlikte değerlendirildiğinde: büyük görsellerde (`256×256`, `590×445`) 9 deterministik `64×64` doğrulama yamasından yalnızca `top_*` konumları LSB'nin üst satır yoğunlaşmasını (`y < 16`), yalnızca `*_left` konumları PVD'nin sol sınır yoğunlaşmasını (`x < 9`) kapsarken BPCS'nin `x mod 8` periyodik örüntüsü tüm konumlarda yer alabilmektedir (`64×64` görsellerde ise 9 yamanın tamamı tüm görseli kapsar).
- Rastgele `64×64` eğitim yamalarının çoğunluğunun üst/sol sınır dışına düşmesi yama düzeyinde etiket gürültüsü riski doğurabileceği gibi, sınır yamalarında da konum/kenar artefaktlarının kestirme özellik olarak öğrenilme olasılığını gündeme getirmektedir. Bu nedenle tam H3 eğitimi yürütüldüğünde `pos_accs` yalnızca `is_upper_72` ile değil, **yöntem (`LSB`, `PVD`, `BPCS`) × kaynak ailesi × yama konumu** kırılımında incelenmelidir.

### C. H3 Öncesi Veri Sızıntısı Duyarlılık Planı ve Hazırlık Denetimi (8 Aralık 2026)

1. **Train–Validation MD5 Kopyaları İçin Ayrı Raporlama Planı (Split Değiştirilmeden):**
   - PVD sınıfındaki 33 birebir MD5 kopya çiftinin **7 tanesi** `train` ile `validation` arasındadır ve 7 validation görüntüsünün tamamı H3 validation kümesi (`N = 566`) içinde yer almaktadır (`validation/PVD/android-icon_7496.png`, `full-color_00954.png`, `full-color_3-00980.png`, `full-color_4-00973.png`, `full-color_4-00974.png`, `full-color_4-00977.png`, `full-color_5-00966.png`). Bu 7 görsel aynı zamanda `clean20` (7 MD5 + 13 `SSIM >= 0,90`) kümesinin tam alt kümesidir.
   - Mevcut split yapısı değiştirilmeden ve `test/` klasörüne erişilmeden H3 değerlendirmesinde üç rapor düzeyinin ayrı sunulması planlanmaktadır:
     1. **Normal Validation (`N = 566`):** Tüm geçerli doğrulama kümesi.
     2. **Birebir MD5 Kopyalarından Arındırılmış Validation (`N = 559`):** Yalnızca train–validation arasındaki 7 birebir PVD MD5 kopyası çıkarılarak hesaplanan duyarlılık değerlendirmesi.
     3. **MD5 + Yüksek SSIM'den Arındırılmış Validation (`clean20`, `N = 546`):** 7 MD5 + 13 yüksek SSIM (`>= 0,90`) eşleşmesi çıkarılarak hesaplanan genişletilmiş duyarlılık değerlendirmesi.
2. **H3 Eğitim Hazırlığı Teknik Denetim Bulguları:**
   - **Doğrulananlar:** `H3_Colab_Paketi.zip` (3.231 öğe) içindeki notebook, Python modülleri ve CSV'ler yerel dosyalarla birebir uyumludur; `test/` klasörü veya test satırı içermez (`0` eksik görüntü). `QUICK_TEST = True` ve `USE_COLAB = False` ayarları yerindedir; 4 varyant (`rgb`, `channel_r`, `channel_g`, `channel_b`), 3 seed (`42, 100, 2024`) ve Drive kayıt dizinleri (`YZM365_H3_OUTPUT/{checkpoints,logs,predictions}`) tanımlıdır.
   - **Eğitim Öncesi Düzeltilmesi Gereken Teknik Noktalar:**
     1. `compute_validation_report` şu an yalnızca `clean20` (`N = 546`) hesaplamakta, tek başına 7 MD5 kopyası çıkarılmış `md5_clean` (`N = 559`) alt kümesini ayrı raporlamamaktadır (ayrıca `h3_cnn_tum_deney_sonuclari.csv` içine `clean20_acc`, `clean20_auc` ve `md5_clean` metrikleri yazılmamaktadır).
     2. `patch_predictions_*.csv` ve `image_predictions_*.csv` dosyalarına doğrudan `class` (`CLEAN`, `LSB`, `PVD`, `BPCS`) sütunu eklenmemekte ve `pos_accs` (9 konum doğruluğu) özet CSV'ye kaydedilmemektedir.
     3. `ZIP_PATH` notebookta `/content/drive/MyDrive/DATASET_SPLIT.zip` beklerken yerel arşivin adı `H3_Colab_Paketi.zip`'tir; ayrıca `README_COLAB.md`'de `QUICK_TEST` için "Hücre 7" yazarken notebooktaki gerçek sıra 0-indeksli 8. hücredir (9. hücre).
     4. `DataLoader(num_workers=2)` içinde `np.random.randint` kullanan `StegoPatchTrainDataset` için `worker_init_fn` tanımlanmamıştır (sıkı seed tekrarlanabilirliği açısından not edilmiştir).

---

## 16. Tam Kapsamlı H3 Deney Sonuçları ve Bağımsız Denetim Özeti (9 Aralık 2026)

Google Colab (`Tesla T4` GPU, `QUICK_TEST = False`, `Train = 2.640`, `Val = 566`) üzerinde yürütülen `12` CNN koşulu (`MiniStegNet`, `102.082` parametre; `4` varyant × `3` tohum: `42, 100, 2024`) ve `RF_Patch_Baseline` (`seed = 42`, `5.094` doğrulama yaması) sonuçları, eğitim geçmişleri (`history_*.csv`) ve görsel/yama tahmin dosyalarıyla birlikte bağımsız olarak denetlenmiştir. Tüm ayrıntılar [`H3_OZET_RAPORU.md`](H3_OZET_RAPORU.md) belgesinde raporlanmıştır.

### A. Ana Performans Özeti (Validation, 3-Seed Ortalaması ± Std)

| Model / Varyant | `all` (`N=566`) BAcc / F1 / AUC | `md5_clean` (`N=559`) BAcc / AUC | `clean20` (`N=546`) BAcc / AUC | `8color` (`N=427`) BAcc / F1 / AUC |
| :--- | :---: | :---: | :---: | :---: |
| `rgb` (`3-seed`) | **`0.8514±0.0205`** / `0.8175±0.0229` / **`0.9461±0.0179`** | `0.8501±0.0206` / `0.9452±0.0182` | `0.8650±0.0215` / `0.9527±0.0190` | `0.6440±0.0617` / `0.5794±0.0389` / **`0.8346±0.0392`** |
| `channel_r` (`3-seed`) | `0.7022±0.0367` / `0.7272±0.0346` / `0.9102±0.0026` | `0.7018±0.0365` / `0.9095±0.0026` | `0.7107±0.0374` / `0.9187±0.0021` | `0.6693±0.0377` / `0.6703±0.0447` / `0.8247±0.0139` |
| `channel_g` (`3-seed`) | `0.7504±0.0441` / `0.7617±0.0248` / `0.9057±0.0069` | `0.7497±0.0437` / `0.9052±0.0070` | `0.7603±0.0449` / `0.9176±0.0070` | `0.6805±0.0123` / `0.6511±0.0429` / `0.7915±0.0174` |
| `channel_b` (`3-seed`) | `0.7342±0.1024` / `0.7393±0.0750` / `0.9116±0.0119` | `0.7336±0.1018` / `0.9111±0.0119` | `0.7434±0.1061` / `0.9219±0.0115` | `0.6688±0.0298` / `0.6476±0.0436` / `0.8096±0.0275` |
| `RF_Patch_Baseline` (`seed=42`) | `0.6880` / `0.7177` / `0.8970` | `0.6877` / `0.8953` | `0.6929` / `0.9042` | `0.4956` / `0.4901` / `0.7213` |

### B. Doğrulanan Çekirdek H3 Bulguları
1. **Renk / Kanal Kısayolunun Sürmesi:** `rgb` ile tek kanallı modeller (`channel_r/g/b`) arasındaki ~`0.10–0.15` `all BAcc` farkı, `MiniStegNet`'in kanallar arası renk ilişkilerinden yararlandığını göstermektedir. `BPCS` (`1.0000`), `pokemon_` (`1.0000`) ve `full-color_` (`0.9968–1.0000`) tüm varyantlarda neredeyse hatasız ayrılırken; renk kestirmesi kaldırıldığında (`8color`, `N=427`), `rgb` `2c_CLEAN`'den (`0.9813`) `8c_CLEAN`'e (`0.4510`) ve `8c_gray`'e (`0.2456`) keskin biçimde düşmektedir.
2. **Sızıntı Duyarlılığı:** 12 CNN koşulunun tamamında `all - md5_clean` farkı tam olarak `(0 TN, 0 FP, 0 FN, 7 TP)` olup `clean20` (`N=546`) çıkarıldığında da performans düşmemektedir; dolayısıyla sonuçlar train–validation kopyalarıyla yapay olarak şişmemiştir.
3. **Kalibrasyon Kayması ve `channel_b seed=100` Açıklaması:** Tek kanallı modellerde `AUC` tohumlar arası kararlıdır (`~0.906–0.912`); ancak `CLEAN` olasılık ortalaması `0.50` karar sınırına yakın veya üzerinde seyrettiği için sabit `0.50` eşiğinde büyük `BAcc` varyansı oluşmaktadır (`channel_b seed=100` `BAcc = 0.8443` vs `seed=42` `0.6419` ve `seed=2024` `0.7165`).
4. **Yerel Yama Konumu Gözlemi (Sınırlı Bilimsel Yorum):** `patch_predictions` üzerinde `LSB` doğruluğu üst satır yamalarında (`rgb`: `0.953–0.960`, `gray_ LSB`: `0.825–0.851`) orta/alt satırlardan (`rgb`: `0.653–0.690`, `gray_ LSB`: `0.044–0.140`) belirgin biçimde yüksektir. `PVD` doğruluğu ise sol sütunda (`rgb`: `0.816–0.850`, `gray_ PVD`: `0.333–0.456`) orta/sağ konumlara (`rgb`: `0.684–0.722`, `gray_ PVD`: `0.035–0.123`) kıyasla daha yüksektir (`top_left` her iki bölgenin kesişimi olarak `0.9040` ile birincidir). Bu bulgular mevcut veri seti üzerindeki gözlemsel konum örüntüleriyle tutarlıdır; ancak birebir `cover–stego` çiftleri bulunmadığı ve farklı gömme düzenleri test edilmediği için **evrensel veya kesin steganografik tespit kanıtı olarak yorumlanmamaktadır**.
5. **H2–H3 Karşılaştırması ve H4 Duruşu:** H3 (`8color N=427`, `64×64` yama) ile H2 (`8color N=428`, tam görüntü) protokol ve örneklem farkları korunarak kıyaslandığında: CNN'ler `8color`'da `RF_Patch_Baseline`'ı (`BAcc = 0.4956`) ve H2 RF modellerini (`0.5122–0.5576`) geçmekle birlikte H2 tam görüntü Logistic Regression modellerinin (`Doku LR = 0.7620`, `C1 LR = 0.7001`) altında kalmaktadır. `H4_protokol.md` birincil protokolü (`12` CNN koşulu + `RF_Patch_Baseline` + H2 `C1`/`Tam C`, `9`-yama aritmetik ortalama ve sabit `0.50` eşiği) **değiştirilmeden korunmaktadır**. Yalnızca validation metrikleri temelinde `rgb seed=42` (`best_val_loss = 0.3104`, `all BAcc = 0.8739`, `8color BAcc = 0.7152`, `8color AUC = 0.8783`) temsili model adayı olarak not edilmiştir; diğer modeller H4 değerlendirmesinden çıkarılmamış ve H3 deneyleri kapsamında test verisine erişilmemiştir.

---

### Yeni Yazar Veri Paketi – İnceleme Bekliyor

- **Yerel Klasör Yolu:** `C:\Users\ravza\Desktop\Mendeley_Yeni_Verı_Paketi` *(Not: Disk üzerindeki klasör adında küçük noktasız `ı` karakteri bulunmaktadır: `Verı`.)*
- **Paylaşım Kaynağı:** Veri paketi, Mendeley veri setinin yazarı Christopher Limawan tarafından Google Drive üzerinden paylaşıldı.
- **Klasör Yapısı:** Paket içerisinde `raw/`, `stegano/` klasörleri ve `mapping_raw_to_stegano.csv` dosyası bulunuyor.
- **CSV İlk İnceleme Gözlemleri:** `mapping_raw_to_stegano.csv` dosyasının ilk incelemesinde 960 benzersiz RAW görsel ve 11.520 eşleştirme satırı gözlemlendi.
- **Eşleştirme Yapısı:** CSV'ye göre her RAW görsel için 12 stego varyantı bulunuyor.
- **Piksel Formatı Belirsizliği:** Görsellerin orijinal piksel değerlerini mi yoksa bit düzlemi görselleştirmelerini mi içerdiği henüz doğrulanmadı.
- **Veri Seti Sürüm Durumu:** Yeni paketin mevcut Mendeley veri setinin düzeltilmiş sürümü mü yoksa ek/farklı bir veri paketi mi olduğu henüz bilinmiyor.


---

## 17. Güncel Durum Özeti – EXP3-v4, MiaForensics Web Uygulaması ve EXP5 Kararı (18 Aralık 2026)

### A. EXP3-v4 Nihai Test Sonuçları (Tamamlandı)
- **Model ve Yapılandırma:** `SRMStegNet` (`groups=3` sabit 30×3 SRM filtresi, `TLU T=3`), `stride64_edge` `64×64` yama çıkarımı, `Norm-LSE` (`tau=1.0`) MIL pooling, sabit karar eşiği `0.50`, Checkpoint `Epoch 19`.
- **Nihai Test Değerlendirmesi (`n = 1.872` görüntü: `144` RAW + `1.728` STEGO, `49.062` yama):**
  - **Accuracy:** `%99.41` (`0.994124`)
  - **ROC-AUC:** `%99.947` (`0.999470`)
  - **Balanced Accuracy:** `%99.36` (`0.993634`)
  - **Macro F1:** `%97.99` (`0.979886`)
  - **RAW Recall:** `%99.31` (`143 / 144`) | **STEGO Recall:** `%99.42` (`1.718 / 1.728`)
  - **Confusion Matrix:** `[[143, 1], [10, 1718]]` (`1` FP, `10` FN)
- **Kayıt Konumu:** `yeni_veri_calismasi/EXP3_V4_FINAL_TEST/` (`EXP3_V4_FINAL_TEST_RAPORU.md`, `test_metrics.json`, `test_predictions.csv`, `test_misclassified.csv`).

### B. MiaForensics Web Uygulaması Mevcut Durumu (Aşama 1–5 Tamamlandı)
- **Aşama 1 – Inference Servisi (`webapp/backend/inference.py`):** `Exp3V4InferenceService`, `stride64_edge`, `Norm-LSE`, chunked inference, `<64×64` doğrulaması ve `NaN/Inf` kontrolü tamamlandı.
- **Aşama 2 – FastAPI REST API (`webapp/backend/main.py`):** `GET /`, `GET /health`, `POST /api/analyze` endpoint'leri, `20 MB` dosya sınırı, PNG/JPG/JPEG doğrulaması, `lifespan` model yükleme ve `threading.Lock` eşzamanlılık koruması tamamlandı.
- **Aşama 3 – Frontend Arayüzü (`webapp/frontend/`):** React + TypeScript + Vite + Tailwind CSS + React Router; *Graphite & Lime – Mineral Lime* paleti, mobil uyumlu sol sidebar, bileşik `MiaForensicsLogo` (büyüteç + piksel matrisi + entegre Mia pati izi) ve Dashboard sağ alt köşe pati detayı tamamlandı.
- **Aşama 4 – Canlı Entegrasyon & Yerel Geçmiş:** `src/services/api.ts` + `src/services/historyDb.ts` (IndexedDB `miaforensics_db`) ile gerçek API bağlantısı, kalıcı analiz geçmişi, arama/filtreleme, kayıt silme ve canlı Dashboard istatistikleri tamamlandı.
- **Aşama 5 – PDF Raporlama (`src/services/pdfReport.ts`):** `jsPDF` + `jspdf-autotable` + yerel `DejaVuSans` Unicode fontlarıyla tam Türkçe karakter destekli, çok sayfalı A4 adli bilişim PDF raporu (Analiz, Geçmiş ve Raporlama sayfalarından indirme) tamamlandı.

### C. 12.480 Görsellik Yeni Veri Seti Etiket Doğrulaması (Tamamlandı)
- **Doğrulanan Yapı (`C:\Users\ravza\Desktop\Mendeley_Yeni_Verı_Paketi` & `yeni_paket_split_manifest.csv`):**
  - Toplam `12.480` PNG: `RAW = 960`, `LSB = 3.840`, `BPCS = 3.840`, `PVD = 3.840`.
  - Her 4 domain (`BCC_pokemon`, `FC_full_color`, `Gray`, `SSC_android_icon`) için `3.120` görüntü (`240` RAW + `2.880` STEGO).
  - Disk–manifest uyuşmazlığı: `0`, eksik/ekstra dosya: `0`, boş etiket: `0`, mükerrer kayıt: `0`.
  - Yöntem etiketleri tam doğrulanmış olup yöntem sınıflandırması için uygundur.

### D. EXP5 Kararı ve Yarın Devam Edilecek Nokta
- **Alınan Karar:** **EXP5 – 4 Sınıflı Yöntem Sınıflandırması (`RAW / LSB / BPCS / PVD`)** yapılmasına karar verildi.
- **Mevcut Durum:** EXP5 henüz başlatılmadı; hiçbir eğitim kodu veya model değiştirilmedi.
- **Yarın Yapılacak İlk İşler:**
  1. EXP5 için teknik tasarımın hazırlanması (4 sınıflı etiket eşlemesi, `60×60` `raw_id=195` boyut filtresi, mevcut `train/validation` bölmesinin korunması, `test` izolasyonu, `SRMStegNet(num_classes=4)` veya uygun başlık/kayıp fonksiyonu seçimi).
  2. Tasarım onayı sonrası izole `exp5_method_classification/` klasörünün oluşturulması ve küçük smoke test doğrulaması.

### E. Önemli Dosya, Model ve Veri Seti Konumları
- **Yeni Veri Seti:** `C:\Users\ravza\Desktop\Mendeley_Yeni_Verı_Paketi`
- **Ana Split Manifesti:** `C:\Users\ravza\Downloads\DATASET_SPLIT-20260302T083826Z-1-001\DATASET_SPLIT\yeni_paket_split_manifest.csv`
- **Train+Val Manifesti:** `yeni_veri_calismasi/colab_exp1/yeni_paket_manifest_train_val.csv`
- **EXP3-v4 Checkpoint (Orijinal):** `c:\Users\ravza\Downloads\best_model (1).pt`
- **EXP3-v4 Checkpoint (Backend Kopyası):** `webapp/backend/weights/best_model.pt` (`SHA256: 3d8f376014c1f4abe0b90f03c3dcb1924bffc9a8d0cb831fd65bea4c96c2eda6`)
- **EXP3-v4 Eğitim & Değerlendirme:** `yeni_veri_calismasi/exp3_v4_full/` ve `yeni_veri_calismasi/EXP3_V4_FINAL_TEST/`
- **MiaForensics Web Uygulaması:** `webapp/backend/` (`inference.py`, `main.py`) ve `webapp/frontend/`
