# DENEY 2 (EXP2 MIL V2) TAM GPU EĞİTİMİ DENETİM RAPORU (`EXP2_MIL_V2_TAM_EGITIM_RAPORU.md`)

**Tarih:** 13 Aralık 2026  
**Koşul:** `PATCH_MODE = stride64_edge`, `TRAIN_POOLING = max`, `seed = 42`, `MiniStegNet` (`102.082` parametre, SRM/high-pass yok)  
**Hedef Drive Klasörü:** `MyDrive/YZM365_YENI_VERI_EXP2/outputs_v2_full_stride64_edge_max/`  
**Durum:** **Kısmi Rapor (Drive Dosyalarına Yerel Erişim Yok — Doğrulama Eksikleri Mevcut)**

---

## 1. Başarısız Ayrım Performansı Özeti (Kullanıcı Tarafından Bildirilen Çıktı)

Kullanıcının paylaştığı Colab tam eğitim özetine göre, **`stride64_edge` + MIL `max` pooling + `MiniStegNet`** koşusu RAW ve STEGO sınıflarını **ayırt edememiştir (başarısız ayrım performansı)**:

| Parametre / Metrik | Bildirilen Değer | Değerlendirme |
| :--- | :---: | :--- |
| `PATCH_MODE` / `TRAIN_POOLING` / `seed` | `stride64_edge` / `max` / `42` | Sabit kontrol koşulu |
| Early stopping / Best epoch | Epoch `13` / Epoch `7` | `patience = 6` ile durdu |
| Eğitim süresi | `476,53` sn (~`7,94` dk) | Colab GPU |
| **Best ROC-AUC** | **`0,5232`** | Şans düzeyine (`0,50`) çok yakın — zayıf sıralama |
| **Balanced Accuracy** | **`0,5000`** | **Tam şans düzeyi (sıfır ayrım)** |
| **RAW Recall** | **`1,0000`** | Tüm `RAW` örnekleri `RAW` tahmin edildi |
| **STEGO Recall** | **`0,0000`** | Hiçbir `STEGO` örneği yakalanamadı (tümü `RAW` tahminine çöktü) |

> **Bilimsel Yorum:** Deney 1 (`MiniStegNet` bağımsız yama) ve Aşama 2 (`MiniStegNet` + yoğun `stride64_edge` + MIL `max` pooling) birlikte ele alındığında, `stride64_edge` ile tüm `BPCS` görünmez görsellerinin (`448 → 0`) ve yama etiket gürültüsünün ortadan kaldırılmasına rağmen ön filtresiz `MiniStegNet`'in 8-bit tam tonlu görüntülerdeki `±1/255` düzeyindeki steganografi artıklarını öğrenemediği görülmektedir (`Balanced Accuracy = 0,5000`, `ROC-AUC = 0,5232`).

---

## 2. Doğrulanamayan Maddeler ve Google Drive Erişim Boşluğu

Bu çalışma ortamında yalnızca yerel `C:\` sürücüsü erişilebilirdir (`Google Drive for Desktop` veya bağlı bir Drive eklentisi yoktur). Google Drive'daki `outputs_v2_full_stride64_edge_max/` klasörü yerel diske indirilmediği için **aşağıdaki denetim maddeleri henüz doğrulanamamıştır** ve rapora doğrulanmamış/ölçülmemiş hiçbir sayı eklenmemiştir:

| İstenen Denetim Maddesi | Durum | Eksik Kalan Bilgi |
| :--- | :---: | :--- |
| **1. `outputs_v2_full_stride64_edge_max` klasör incelemesi** | **Bekliyor** | Klasör Drive'da; yerel diskte bulunmuyor |
| **2. `best_model.pt`, `config.json`, `metrics.json`, `history.csv`, `val_predictions.csv` çapraz karşılaştırması** | **Bekliyor** | Dosya içerikleri okunamadı |
| **3. En iyi checkpoint'in gerçekten `7.` epoch olduğunun doğrulanması** | **Bekliyor** | `best_model.pt` (`epoch`) ve `history.csv` (`selection_score` max) okunamadı |
| **4. Üç pooling yönteminin (`Max (Top-1)`, `Top-2`, `norm_lse`) validation sonuçları** | **Bekliyor** | `metrics.json` içindeki `pooling_comparison_same_outputs` okunamadı |
| **5. Confusion matrix ve sınıf bazlı Precision / Recall / F1** | **Bekliyor** | Yalnızca kullanıcı tarafından bildirilen `RAW_R=1.0, STEGO_R=0.0` mevcuttur (`1.872` val içinde tümünün `RAW` tahmin edilmiş olması çıkarımdır; dosya üzerinden okunan `confusion_matrix` ve `precision`/`F1` değerleri eksiktir) |
| **6. Eğitim ve validation eğrileri (`history.csv` & PNG)** | **Bekliyor** | `history.csv` ve `loss_accuracy_curves.png` okunamadı |

---

## 3. Tam Doğrulama İçin Gereken Dosya Aktarımı / Colab Hücresi

Yukarıdaki 1–6. maddelerin gerçek verilerle eksiksiz doğrulanıp bu rapora işlenmesi için:
1. Drive'daki `MyDrive/YZM365_YENI_VERI_EXP2/outputs_v2_full_stride64_edge_max/` içinden `config.json`, `metrics.json`, `history.csv`, `val_predictions.csv` ve `best_model.pt` dosyalarını yerel workspace'te `yeni_veri_calismasi/exp2_mil_raw_vs_stego/colab_full_outputs_stride64_edge_max/` klasörüne indirmeniz, **veya**
2. Colab'da aşağıdaki salt okunur özet hücresini çalıştırıp çıktısını paylaşmanız yeterlidir:
   ```python
   import json, pandas as pd, torch
   d = Path('/content/drive/MyDrive/YZM365_YENI_VERI_EXP2/outputs_v2_full_stride64_edge_max')
   cfg = json.loads((d / 'config.json').read_text())
   m = json.loads((d / 'metrics.json').read_text())
   hist = pd.read_csv(d / 'history.csv')
   vp = pd.read_csv(d / 'val_predictions.csv')
   ckpt = torch.load(d / 'best_model.pt', map_location='cpu', weights_only=False)
   print('config:', cfg)
   print('ckpt:', {k: v for k, v in ckpt.items() if k != 'model_state_dict'})
   print('history:\n', hist.to_string(index=False))
   print('pooling_comparison:\n', json.dumps(m['pooling_comparison_same_outputs'], indent=2))
   ```

*(Not: Test verisine erişilmemiştir; H1–H3 ve Deney 1 çıktıları değiştirilmemiştir.)*
