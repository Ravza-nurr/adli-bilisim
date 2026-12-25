# DENEY 2 (AŞAMA 2 – MIL V2) KOD VE SMOKE TEST DENETİM RAPORU (`EXP2_MIL_V2_KOD_DENETIMI.md`)

**Tarih:** 13 Aralık 2026  
**Denetlenen Dosyalar:**
- `yeni_veri_calismasi/exp2_mil_raw_vs_stego/dataset_mil_v2.py`
- `yeni_veri_calismasi/exp2_mil_raw_vs_stego/train_exp2_mil_v2.py`
- `yeni_veri_calismasi/exp2_mil_raw_vs_stego/exp2_mil_v2_colab.ipynb`
- `yeni_veri_calismasi/exp2_mil_raw_vs_stego/smoke_test_v2_outputs/` (`best_model.pt`, `history.csv`, `metrics.json`, `val_predictions.csv`, `config.json`)

**Denetim Sınırları:** Tam eğitim başlatılmamıştır; mevcut dosyalarda değişiklik yapılmamıştır; `test` manifesti ve `test` görselleri okunmamıştır; Deney 1, MIL v1 ve H1–H3 çıktılarına dokunulmamıştır.

---

## 1. İlk Doğrulama Çalıştırmasındaki `Exited with code 1` Hatası

- **Gözlenen Hata Mesajı:**
  ```text
  Command exited with code 1.
    File "<string>", line 53
      print(f'  {pm:9s} | acc={vals[" accuracy\]:.4f}
                                    ^
  SyntaxError: unterminated string literal (detected at line 53)
  ```
- **Kök Neden:** Doğrulama komutu PowerShell `python -c "..."` (çift tırnaklı inline komut) içinde çağrıldığında, PowerShell'in çift tırnak ayrıştırıcısı Python f-string içindeki `\"` kaçış karakterlerini bozarak `vals[" accuracy\]` biçiminde sonlanmamış bir string hatasına yol açmıştır.
- **Uygulanan Düzeltme:** Komut, tırnak yorumlaması yapmayan PowerShell tek tırnaklı here-string (`@' ... '@ | python -`) biçimine çevrilerek yeniden çalıştırılmış ve `Command exited with code 0` ile hatasız tamamlanmıştır.
- **Sonuç:** Hata yalnızca terminal çağrı sözdiziminde gerçekleşmiştir; `dataset_mil_v2.py`, `train_exp2_mil_v2.py` ve `exp2_mil_v2_colab.ipynb` dosyalarında söz konusu sözdizimi hatası **yoktur**.

---

## 2. `max` ve `top1` Yöntemlerinin Matematiksel Özdeşliği

- **Kod Kanıtı (`train_exp2_mil_v2.py`, `pool_bag_scores`):**
  ```python
  if method in ("max", "top1"):
      out_scores.append(torch.max(sp))
  ```
- **Çıktı Kanıtı (`smoke_test_v2_outputs/val_predictions.csv` & `metrics.json`):**
  - `val_predictions.csv` içindeki **104/104** satırın tamamında `pred_max == pred_top1` ve `prob_max == prob_top1` eşitliği `True` çıkmıştır.
  - `metrics.json` değerleri iki anahtarda da birebir aynıdır (`acc=0.288462`, `bacc=0.500000`, `roc_auc=0.501302`, `macro_f1=0.266489`, `sel=0.500651`).
- **Raporlama Kuralı:** `max` ve `top1` matematiksel olarak tek ve aynı yöntemdir (**`Max (Top-1)`**); yalnızca kod içi doğrulama tutarlılığı amacıyla alias olarak yer almaktadır ve raporlarda **iki bağımsız pooling yöntemi gibi sunulmayacaktır**. Karşılaştırılan üç bağımsız pooling yöntemi şunlardır:
  1. `Max (Top-1)`
  2. `Top-2`
  3. `Normalize LogSumExp (norm_lse)`

---

## 3. Eğitimde `TRAIN_POOLING` ve Doğrulamada Çoklu Pooling Akışı

- **Eğitim Akışı (`train_exp2_mil_v2.py`):** Eğitim döngüsünde her mini-batch yalnızca tek bir seçili pooling fonksiyonuyla (`method=train_pooling`) çalıştırılır (`bag_scores = pool_bag_scores(patch_scores, bag_lengths, method=train_pooling, lse_tau=lse_tau)`) ve `BCEWithLogitsLoss` yalnızca bu birleştirilmiş bag skoruna uygulanır.
- **Doğrulama Akışı (`evaluate_all_poolings`):** Doğrulama aşamasında `val_loader` üzerinden **tek bir ileri besleme** ile tüm yama log-odds skorları (`cat_scores`) toplanır; ardından `max` (`top1`), `top2` ve `norm_lse` yöntemleri **aynı modelin aynı yama skorları** üzerine uygulanır.
- **Yorumlama Notu:** Dolayısıyla örneğin `TRAIN_POOLING = 'max'` ile eğitilen bir koşuda `metrics.json` içindeki `top2` ve `norm_lse` sonuçları, `max` ile eğitilmiş ağırlıkların çıkarım (inference) anında farklı pooling'lerle nasıl davrandığını gösterir; `top2` veya `norm_lse` ile sıfırdan eğitilmiş modellerin yerini tutmaz.

---

## 4. `det9` ve `stride64_edge` Deneylerinin İzolasyonu

- `exp2_mil_v2_colab.ipynb` içinde çıktı klasörleri doğrudan `(PATCH_MODE, TRAIN_POOLING)` ikilisine göre parametrik olarak ayrılmıştır:
  - `OUT_SMOKE = DRIVE_EXP2_DIR / f'outputs_v2_smoke_{PATCH_MODE}_{TRAIN_POOLING}'`
  - `OUT_FULL  = DRIVE_EXP2_DIR / f'outputs_v2_full_{PATCH_MODE}_{TRAIN_POOLING}'`
- Buna göre:
  - `det9` + `max` → `outputs_v2_full_det9_max/`
  - `stride64` + `max` → `outputs_v2_full_stride64_max/`
  - `stride64_edge` + `max` → `outputs_v2_full_stride64_edge_max/`
- Ayrıca `config.json`, `metrics.json`, `best_model.pt` ve grafik başlıkları (`[det9/max]` vs `[stride64_edge/max]`) hangi koşuldan üretildiğini açıkça kaydeder; sonuçların birbirine karışması veya üzerine yazılması engellenmiştir.

---

## 5. Smoke Test Örneklemlerinde RAW–STEGO Grup Bütünlüğü ve Sınıf Varlığı

`_select_smoke_subset_by_raw_id` fonksiyonu ve `smoke_test_v2_outputs/val_predictions.csv` üzerinde yapılan doğrudan denetim sonuçları:

| Alt Küme | Toplam Görsel | Benzersiz `raw_id` | `raw_id` Başına Dosya | Sınıf Dağılımı (`0=RAW / 1=STEGO`) | Yama Sayısı Dağılımı (`K`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`smoke_train`** | `156` | `12` | `{13}` (`1` RAW + `12` STEGO) | `12 / 144` (her iki sınıf mevcut) | `K=1`: `39`, `K=4`: `13`, `K=16`: `78`, `K=70`: `26` |
| **`smoke_val`** | `104` | `8` | `{13}` (`1` RAW + `12` STEGO) | `8 / 96` (her iki sınıf mevcut) | `K=1`: `26`, `K=4`: `13`, `K=16`: `52`, `K=70`: `13` |

- `smoke_train` ve `smoke_val` arasında `raw_id` kesişimi **0** (`disjoint = True`); `val_predictions.csv` içinde `8` benzersiz `family_id` ve her `raw_id` için tam `13` kayıt mevcuttur.

---

## 6. `best_model.pt` Seçim Ölçütü ve ROC-AUC Hesaplama Doğrulaması

- **Checkpoint Seçim Ölçütü (`train_exp2_mil_v2.py`):**
  - `if primary["selection_score"] > best_sel_score + 1e-6:` koşuluyla `best_model.pt` kaydedilmektedir.
  - `smoke_test_v2_outputs/history.csv` ve `best_model.pt` kontrolü:
    - Epoch 1: `val_balanced_accuracy = 0.500000`, `val_roc_auc = 0.493490`, `val_selection_score = 0.496745`
    - Epoch 2: `val_balanced_accuracy = 0.500000`, `val_roc_auc = 0.501302`, `val_selection_score = 0.500651`
    - `best_model.pt` içeriği doğrudan doğrulanmıştır: `epoch = 2`, `selection_score = 0.5006510416666667`, `balanced_accuracy = 0.5`, `roc_auc = 0.5013020833333334`.
- **ROC-AUC Doğrulaması (`val_predictions.csv` vs `metrics.json`):**
  - `sklearn.metrics.roc_auc_score(y_true, probs_stego)` ile `val_predictions.csv` üzerinden yeniden hesaplanan değerler `max` (`0.501302`), `top1` (`0.501302`) ve `top2` (`0.497396`) için `metrics.json` ile 6 ondalık basamağa kadar **birebir eşleşmiştir**.
  - `norm_lse` için `metrics.json` tam `float64` dizisinden `0.482422` (`sel = 0.491211`) hesaplarken, `val_predictions.csv`'deki `6` basamağa yuvarlanmış `prob_norm_lse` sütunundan yeniden hesaplandığında `0.486328` (`sel = 0.493164`) çıkmaktadır. Bunun nedeni smoke testteki neredeyse sabit `~0.500xxx` olasılıkların 6 basamak yuvarlama sonrası sıralama bağlarını (tie) değiştirmesidir; `metrics.json` içindeki hesaplama tam hassasiyetli `float64` olasılıkları kullandığı için doğrudur.

---

## 7. Test Verisi İzolasyonu Doğrulaması

- **Kod İçi Koruma (`dataset_mil_v2.py`):**
  - `assert "split_manifest" not in manifest_path.name.lower()` ve `assert sp in ("train", "validation")` kontrolleri bulunmaktadır.
  - Denetim sırasında `yeni_paket_split_manifest.csv` dosya yolu `load_train_val_manifest` fonksiyonuna verilerek test edildiğinde, dosya okunmadan önce beklenen güvenlik hatası fırlatılmıştır:
    `AssertionError: Test satırları içeren ana manifest yerine train+val manifesti kullanılmalıdır: yeni_paket_split_manifest.csv`.
- **Manifest İçerik Kontrolü:** Kullanılan `yeni_paket_manifest_train_val.csv` (`10.608` satır) test satırı içermez; `config.json` içinde `"test_accessed": false` olarak kayıtlıdır ve `test` görsellerine hiçbir erişim yapılmamıştır.

---

## Denetim Özeti

- Kod mantığı, koordinat üretimi, grup bütünlüğü, `selection_score` checkpoint seçimi, tam hassasiyetli ROC-AUC hesabı ve test izolasyonu **doğrulanmıştır**; hiçbir yeni eğitim başlatılmamıştır.
- Raporlama ve gelecek deneylerde **`max` ve `top1` tek bir yöntem (`Max (Top-1)`) olarak** ele alınacaktır.
