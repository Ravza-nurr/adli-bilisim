# DENEY 3 – SRM / HIGH-PASS ÖN FİLTRELİ MİMARİ DENEY PLANI (`EXP3_SRM_HIGHPASS_DENEY_PLANI.md`)

**Tarih:** 13 Aralık 2026  
**Durum:** **Yalnızca Tasarım / Deney Planı** — Mevcut `MiniStegNet` kodları (`exp1_raw_vs_stego/`, `colab_exp1/`, `exp2_mil_raw_vs_stego/`) değiştirilmemiştir, yeni eğitim başlatılmamıştır ve `test` verisine erişilmemiştir.

---

## 1. Gerekçe ve Önceki Deneylerden Gelen Kanıtlar

1. **Veri Teşhisi (`EXP2_VERI_TESHISI.md`):**
   - Yeni paketteki `10.608` (`train + val`) görselin tamamı `uint8` `0..255` tam tonlu uzaydadır.
   - Ortalama mutlak piksel değişimi `LSB` için `0,0315–0,0483 / 255` (`±1`), `PVD` için `0,0656–0,0813 / 255` (`[-15..+15]`), `BPCS` için `0,1998–0,2189 / 255` düzeyindedir.
2. **Kontrol Deneylerinin Başarısızlığı (Deney 1 & Deney 2 MIL V2):**
   - Etiket gürültüsü ve görünmez `BPCS` yamaları `stride64_edge` + MIL `max` pooling ile giderilmiş olmasına rağmen, ön filtresiz `MiniStegNet` (`[0, 1]` ham RGB girdi + `3×3` rastgele `Conv2d` + `3× MaxPool2d` + `AdaptiveAvgPool2d`) ile tam GPU eğitiminde **`ROC-AUC = 0,5232`**, **`Balanced Accuracy = 0,5000`**, **`STEGO Recall = 0,0`** elde edilmiştir.
   - Bu durum, görüntü içeriğinin düşük frekanslı bileşenlerinin (`0..255`) steganografi gürültüsünden yüzlerce/binlerce kat güçlü olması ve erken `MaxPool2d` katmanlarının `±1` piksel artıklarını silmesiyle tutarlıdır.

---

## 2. Önerilen İzole Çalışma Yapısı (`exp3_srm_mil/`)

Mevcut hiçbir dosya üzerine yazılmadan yeni bir klasör açılacaktır:
- `yeni_veri_calismasi/exp3_srm_mil/`
  - `srm_filters.py` (sabit 30 adet 5×5 SRM yüksek geçirgen çekirdek bankası + TLU kırpma katmanı)
  - `model_srm_stegnet.py` (`SRMStegNet` mimarisi)
  - `train_exp3_srm_mil.py` (`dataset_mil_v2.py` ile tam uyumlu; mevcut `yeni_paket_manifest_train_val.csv` ve `stride64_edge` kullanır)
  - `exp3_srm_mil_colab.ipynb` (Colab Pro GPU)

---

## 3. Planlanan Mimari (`SRMStegNet`) ve Tasarım İlkeleri

| Katman / Bileşen | Tasarım Kararı | Bilimsel Gerekçe |
| :--- | :--- | :--- |
| **Girdi Ölçeği** | `[0, 255]` `float32` (HPF öncesi `/255` yapılmaz) | `±1` LSB değişimi `±1,0` tam birim kalıntı üretir |
| **Ön Filtre (Sabit SRM Bank)** | 30 adet sabit `5×5` SRM yüksek geçirgen çekirdek (`requires_grad=False`, grup/kanal bazlı `3 → 30` veya `3 → 90` kalıntı haritası) | Görüntü içeriğini (renk, parlaklık, düz nesne kenarları) bastırıp piksel-komşuluk gürültüsünü izole eder |
| **Truncated Linear Unit (TLU)** | `clamp(x, -T, T)` ($T = 3,0$ veya $T = 5,0$) + `BatchNorm2d` | Büyük doğal nesne kenarlarındaki `±50..±200` sıçramalarını kırparak `±1..±15` stego sinyalinin baskın kalmasını sağlar |
| **Erken Bloklar (Havuzlama Yok)** | Blok 1 ve Blok 2'de `MaxPool2d` YOK; `3×3` `Conv2d` (`stride=1, padding=1`) + `BatchNorm2d` + `ReLU` + artık bağlantı (residual skip) | Erken aşamada `MaxPool2d` kullanımı faz ve tek-piksel `±1` artık bilgisini bozar |
| **Orta/Üst Bloklar & Çıkış** | Blok 3–4'te `AvgPool2d(2, 2)` (veya `stride=2` conv) + `AdaptiveAvgPool2d(1)` → `Linear → Dropout(0,3) → Linear(2)` | Kalıntı öznitelikleri yüksek düzeyde öğrenildikten sonra boyut indirger |

---

## 4. Deney Protokolü (Adım Adım ve Kontrollü)

### Ortak Kurallar (Sabit)
- **Veri ve Bölme:** `yeni_paket_manifest_train_val.csv` (`train = 8.723` bag, `validation = 1.872` bag; `seed = 42`; `0` test erişimi).
- **Yama Modu:** `stride64_edge` (`%100` yama görünürlüğü; `0` görünmez STEGO).
- **Sınıf Dengesizliği:** Bag düzeyinde `WeightedRandomSampler` (`RAW:STEGO` = `%50 / %50` eğitim yığını; `validation` `1:12` korunur).
- **Değerlendirme ve Seçim:** `0,5 * Balanced Accuracy + 0,5 * ROC-AUC` ile model seçimi; `Max (Top-1)`, `Top-2`, `norm_lse` eşzamanlı değerlendirmesi; `K=1` vs `K>1` yanlılık analizi; `LSB` / `PVD` / `BPCS` ve 4 `domain` kırılımı.

### Aşamalı Koşu Sırası

| Aşama | Koşul | Amaç | Tahmini Süre (Colab T4 — çıkarım) |
| :--- | :--- | :--- | :--- |
| **3A – Hızlı Teşhis Smoke Testi** | `SRMStegNet`, `stride64_edge`, `2` epoch, küçük alt küme | GPU bellek, TLU gradyan akışı ve çıktı şekillerini doğrulamak | ~`15–20` sn |
| **3B – Kontrollü Tek Yöntem Kontrolü *(Opsiyonel Hızlı Sinyal Testi)*** | `RAW` vs yalnızca `LSB` (veya `64×64` görseller) üzerinde `SRMStegNet` | Mimari darboğazı ayırmak için tüm 12 varyanttan önce `±1` LSB sinyalinin yakalanıp yakalanmadığını doğrulamak | ~`3–5` dk |
| **3C – Tam MIL Eğitimi (Ana Deney 3)** | `SRMStegNet`, `stride64_edge`, `train_pooling = 'max'`, `max_epochs = 25`, `patience = 7`, `lr = 1e-3` (`AdamW`) | Tüm `RAW` vs `STEGO` (`LSB + PVD + BPCS`) ayrımını ölçmek; aynı çıktı üzerinde `Max (Top-1)`, `Top-2`, `norm_lse` karşılaştırmak | ~`10–15` dk |
| **3D – Pooling Karşılaştırması *(3C başarılıysa)*** | `train_pooling = 'norm_lse'` veya `'top2'` (`stride64_edge`) | Eğitim anındaki pooling seçiminin `K=1` vs `K>1` yanlılığına etkisini ölçmek | ~`10–15` dk |

---

## 5. Başarı ve Durdurma Kriterleri

- **Sinyal Doğrulama Eşiği:** Deney 3C'de `validation` üzerinde `ROC-AUC > 0,65` ve `Balanced Accuracy > 0,60` (hem `RAW Recall > 0,50` hem `STEGO Recall > 0,50`, `pred_stego_rate` tek sınıfa çökmemiş) sağlanırsa `SRMStegNet` yüksek geçirgen yaklaşımı doğrulanmış sayılır ve yöntem/kaynak kırılımları incelenir.
- **Test Verisi Kuralı:** `test` bölümü (`144` RAW + `1.728` STEGO) Aşama 3 tamamlanıp model dondurulana kadar kesinlikle kapalı tutulmaya devam eder.
