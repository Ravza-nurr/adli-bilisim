# DENEY 3 – SRM / HIGH-PASS MİMARİSİ SON DOĞRULAMA RAPORU (`EXP3_SRM_SON_DOGRULAMA.md`)

**Tarih:** 13 Aralık 2026  
**Kapsam:** EXP3 kodlaması öncesinde istenen 2 düzeltme ve 3 sayısal/yapısal doğrulama.  
**Sınırlar:** Mevcut hiçbir dosya (`EXP3_SRM_TEKNIK_DENETIM.md`, Deney 1, Deney 2 ve H1–H3 çıktıları) değiştirilmemiş, EXP3 kod dosyası oluşturulmamış, eğitim başlatılmamış ve `test` verisine erişilmemiştir.

---

## 1. Düzeltilmiş `groups=3` Gerekçesi (Bilimsel Dil Düzeltmesi)

- **Düzeltilen İfade:** Ön doğrulama raporunda (`YENI_VERI_PAKETI_ON_DOGRULAMA.md`) gözlemlenen olgu, `11.519 / 11.520` RAW–STEGO çiftinde R, G ve B kanallarında değişen piksel sayılarının farklı olması ve `Gray` grubunda stego sonrası `R == G == B` eşitliğinin bozulmasıdır. Ancak gömme kaynak kodu doğrudan incelenmeden bu gözlem, **"RGB kanallarına bağımsız gömme yapıldığı kesin olarak kanıtlanmıştır" biçiminde kesin bilgi olarak sunulmamalıdır** (gözlenen kanal farklılıkları kanal-bağımsız gömme dışında farklı kanal işleme sırası veya ön/son işlem adımlarından da kaynaklanabilir).
- **`groups=3` Tasarımının Gerçek Gerekçesi:** `nn.Conv2d(3, 90, ..., groups=3)` tasarımı, kesin bir gömme mekanizması varsayımına değil, **RGB kanallarının kendi yüksek frekanslı kalıntılarını ilk katmanda ayrı koruma tercihine** dayanır. Böylece:
  1. Farklı kanallarda zıt işaretli kalıntılar varsa ilk katman toplamında birbirini sıfırlamaz (`+ΔR` ve `-ΔG` kaybolmaz),
  2. Hemen ardından gelen `1×1` öğrenilen katman hem tek kanal içi kalıntıları hem de kanallar arası kalıntı farklılıklarını bozulmadan okuyabilir.

---

## 2. 30 Adet `5×5` SRM Filtresinin Tam Katsayı Matrisleri, Kaynakları ve Doğrulaması

- **Akademik Kaynak:** J. Fridrich & J. Kodovský (2012), *"Rich Models for Steganalysis of Digital Images"*, IEEE TIFS, Vol. 7, No. 3 (`1st-order`, `2nd-order`, `3rd-order`, `EDGE 3×3`, `SQUARE 3×3`, `EDGE 5×5`, `SQUARE 5×5 / KV`); CNN ön katmanı standardı olarak J. Ye, J. Ni & Y. Yi (2017), IEEE TIFS (`30` normalize `5×5` çekirdek).
- **Tam 30 Çekirdek Doğrulaması:** Aşağıdaki 30 çekirdeğin tamamı Python ile tek tek oluşturulup test edildi:
  - **Benzersiz çekirdek sayısı:** `30 / 30` (tekrar yok)
  - **Sıfır toplam (DC bastırma):** `30 / 30` (`|sum| < 1e-5`)
  - **Bölenle normalizasyon sonrası merkez piksel `(2, 2)` yanıtı:** `30 / 30` (`|center| = 1,0000`)

*(Her satırdaki `Tam 5×5 Pay Matrisi`, belirtilen `Bölen` değerine bölünerek nihai float32 çekirdek elde edilir.)*

| ID | Ad | Aile / Kaynak | Yön / Dönüşüm | Bölen | Merkez Yanıtı (`+1` Girdi) | Tam `5×5` Pay Matrisi |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- |
| `K01` | `1st_E` | 1st-order (`Spam11`, Fridrich 2012) | `(0, +1)` | `1` | `-1,0` | `[[0,0,0,0,0],[0,0,0,0,0],[0,0,-1,1,0],[0,0,0,0,0],[0,0,0,0,0]]` |
| `K02` | `1st_SE` | 1st-order (`Spam11`, Fridrich 2012) | `(+1, +1)` | `1` | `-1,0` | `[[0,0,0,0,0],[0,0,0,0,0],[0,0,-1,0,0],[0,0,0,1,0],[0,0,0,0,0]]` |
| `K03` | `1st_S` | 1st-order (`Spam11`, Fridrich 2012) | `(+1, 0)` | `1` | `-1,0` | `[[0,0,0,0,0],[0,0,0,0,0],[0,0,-1,0,0],[0,0,1,0,0],[0,0,0,0,0]]` |
| `K04` | `1st_SW` | 1st-order (`Spam11`, Fridrich 2012) | `(+1, -1)` | `1` | `-1,0` | `[[0,0,0,0,0],[0,0,0,0,0],[0,0,-1,0,0],[0,1,0,0,0],[0,0,0,0,0]]` |
| `K05` | `1st_W` | 1st-order (`Spam11`, Fridrich 2012) | `(0, -1)` | `1` | `-1,0` | `[[0,0,0,0,0],[0,0,0,0,0],[0,1,-1,0,0],[0,0,0,0,0],[0,0,0,0,0]]` |
| `K06` | `1st_NW` | 1st-order (`Spam11`, Fridrich 2012) | `(-1, -1)` | `1` | `-1,0` | `[[0,0,0,0,0],[0,1,0,0,0],[0,0,-1,0,0],[0,0,0,0,0],[0,0,0,0,0]]` |
| `K07` | `1st_N` | 1st-order (`Spam11`, Fridrich 2012) | `(-1, 0)` | `1` | `-1,0` | `[[0,0,0,0,0],[0,0,1,0,0],[0,0,-1,0,0],[0,0,0,0,0],[0,0,0,0,0]]` |
| `K08` | `1st_NE` | 1st-order (`Spam11`, Fridrich 2012) | `(-1, +1)` | `1` | `-1,0` | `[[0,0,0,0,0],[0,0,0,1,0],[0,0,-1,0,0],[0,0,0,0,0],[0,0,0,0,0]]` |
| `K09` | `2nd_H` | 2nd-order (Fridrich 2012) | `±(0, 1)` | `2` | `+1,0` | `[[0,0,0,0,0],[0,0,0,0,0],[0,-1,2,-1,0],[0,0,0,0,0],[0,0,0,0,0]]` |
| `K10` | `2nd_V` | 2nd-order (Fridrich 2012) | `±(1, 0)` | `2` | `+1,0` | `[[0,0,0,0,0],[0,0,-1,0,0],[0,0,2,0,0],[0,0,-1,0,0],[0,0,0,0,0]]` |
| `K11` | `2nd_D1_NW_SE` | 2nd-order (Fridrich 2012) | `±(1, 1)` | `2` | `+1,0` | `[[0,0,0,0,0],[0,-1,0,0,0],[0,0,2,0,0],[0,0,0,-1,0],[0,0,0,0,0]]` |
| `K12` | `2nd_D2_NE_SW` | 2nd-order (Fridrich 2012) | `±(1, -1)` | `2` | `+1,0` | `[[0,0,0,0,0],[0,0,0,-1,0],[0,0,2,0,0],[0,-1,0,0,0],[0,0,0,0,0]]` |
| `K13` | `3rd_E` | 3rd-order (Fridrich 2012) | `(0, +1)` | `3` | `-1,0` | `[[0,0,0,0,0],[0,0,0,0,0],[0,1,-3,3,-1],[0,0,0,0,0],[0,0,0,0,0]]` |
| `K14` | `3rd_SE` | 3rd-order (Fridrich 2012) | `(+1, +1)` | `3` | `-1,0` | `[[0,0,0,0,0],[0,1,0,0,0],[0,0,-3,0,0],[0,0,0,3,0],[0,0,0,0,-1]]` |
| `K15` | `3rd_S` | 3rd-order (Fridrich 2012) | `(+1, 0)` | `3` | `-1,0` | `[[0,0,0,0,0],[0,0,1,0,0],[0,0,-3,0,0],[0,0,3,0,0],[0,0,-1,0,0]]` |
| `K16` | `3rd_SW` | 3rd-order (Fridrich 2012) | `(+1, -1)` | `3` | `-1,0` | `[[0,0,0,0,0],[0,0,0,1,0],[0,0,-3,0,0],[0,3,0,0,0],[-1,0,0,0,0]]` |
| `K17` | `3rd_W` | 3rd-order (Fridrich 2012) | `(0, -1)` | `3` | `-1,0` | `[[0,0,0,0,0],[0,0,0,0,0],[-1,3,-3,1,0],[0,0,0,0,0],[0,0,0,0,0]]` |
| `K18` | `3rd_NW` | 3rd-order (Fridrich 2012) | `(-1, -1)` | `3` | `-1,0` | `[[-1,0,0,0,0],[0,3,0,0,0],[0,0,-3,0,0],[0,0,0,1,0],[0,0,0,0,0]]` |
| `K19` | `3rd_N` | 3rd-order (Fridrich 2012) | `(-1, 0)` | `3` | `-1,0` | `[[0,0,-1,0,0],[0,0,3,0,0],[0,0,-3,0,0],[0,0,1,0,0],[0,0,0,0,0]]` |
| `K20` | `3rd_NE` | 3rd-order (Fridrich 2012) | `(-1, +1)` | `3` | `-1,0` | `[[0,0,0,0,-1],[0,0,0,3,0],[0,0,-3,0,0],[0,1,0,0,0],[0,0,0,0,0]]` |
| `K21` | `EDGE3x3_0` | EDGE `3×3` (Fridrich 2012) | `rot 0°` | `4` | `-1,0` | `[[0,0,0,0,0],[0,-1,2,-1,0],[0,2,-4,2,0],[0,0,0,0,0],[0,0,0,0,0]]` |
| `K22` | `EDGE3x3_90` | EDGE `3×3` (Fridrich 2012) | `rot 90°` | `4` | `-1,0` | `[[0,0,0,0,0],[0,-1,2,0,0],[0,2,-4,0,0],[0,-1,2,0,0],[0,0,0,0,0]]` |
| `K23` | `EDGE3x3_180` | EDGE `3×3` (Fridrich 2012) | `rot 180°` | `4` | `-1,0` | `[[0,0,0,0,0],[0,0,0,0,0],[0,2,-4,2,0],[0,-1,2,-1,0],[0,0,0,0,0]]` |
| `K24` | `EDGE3x3_270` | EDGE `3×3` (Fridrich 2012) | `rot 270°` | `4` | `-1,0` | `[[0,0,0,0,0],[0,0,2,-1,0],[0,0,-4,2,0],[0,0,2,-1,0],[0,0,0,0,0]]` |
| `K25` | `SQUARE3x3` | SQUARE `3×3` (Fridrich 2012) | İzotropik | `4` | `-1,0` | `[[0,0,0,0,0],[0,-1,2,-1,0],[0,2,-4,2,0],[0,-1,2,-1,0],[0,0,0,0,0]]` |
| `K26` | `EDGE5x5_0` | EDGE `5×5` (Fridrich 2012) | `rot 0°` | `12` | `-1,0` | `[[-1,2,-2,2,-1],[2,-6,8,-6,2],[-2,8,-12,8,-2],[0,0,0,0,0],[0,0,0,0,0]]` |
| `K27` | `EDGE5x5_90` | EDGE `5×5` (Fridrich 2012) | `rot 90°` | `12` | `-1,0` | `[[-1,2,-2,0,0],[2,-6,8,0,0],[-2,8,-12,0,0],[2,-6,8,0,0],[-1,2,-2,0,0]]` |
| `K28` | `EDGE5x5_180` | EDGE `5×5` (Fridrich 2012) | `rot 180°` | `12` | `-1,0` | `[[0,0,0,0,0],[0,0,0,0,0],[-2,8,-12,8,-2],[2,-6,8,-6,2],[-1,2,-2,2,-1]]` |
| `K29` | `EDGE5x5_270` | EDGE `5×5` (Fridrich 2012) | `rot 270°` | `12` | `-1,0` | `[[0,0,-2,2,-1],[0,0,8,-6,2],[0,0,-12,8,-2],[0,0,8,-6,2],[0,0,-2,2,-1]]` |
| `K30` | `SQUARE5x5_KV` | SQUARE `5×5` / KV (Fridrich 2012) | İzotropik | `12` | `-1,0` | `[[-1,2,-2,2,-1],[2,-6,8,-6,2],[-2,8,-12,8,-2],[2,-6,8,-6,2],[-1,2,-2,2,-1]]` |

---

## 3. PyTorch `Conv2d` (`groups=3`) Ağırlık Aktarımı ve Kanal İzolasyonu Testi

- `nn.Conv2d(3, 90, kernel_size=5, padding=2, padding_mode='reflect', groups=3, bias=False)` katmanında:
  - Ağırlık tensörü şekli: **`(90, 1, 5, 5)`** (`w_30.repeat(3, 1, 1, 1)` ile `0..29` → R, `30..59` → G, `60..89` → B).
  - Tüm parametreler `requires_grad = False` olarak kilitlenmiştir.
- **Sayısal Kanal İzolasyonu Doğrulaması:** `(1, 3, 64, 64)` sıfır tensörünün yalnızca R kanalında `(32, 32)` pikseli `+1,0` yapıldığında:
  - R çıkış kanallarının (`0..29`) `(32, 32)` noktasındaki mutlak yanıtları: **`min = 1,0000`, `max = 1,0000`**
  - G çıkış kanallarının (`30..59`) tamamında maksimum mutlak değer: **`0,0`**
  - B çıkış kanallarının (`60..89`) tamamında maksimum mutlak değer: **`0,0`**

---

## 4. `torch.round(x * 255.0)` Kayıpsızlık Sayısal Testi

- `uint8` `[0..255]` tam sayı dizisi önce `ManifestBagDataset.__getitem__` içindeki gibi `.float().div_(255.0)` dönüşümünden geçirilip ardından `torch.round(div_01 * 255.0)` ile geri çevrildi:
  - **Tam eşleşme sayısı:** **`256 / 256`** (`%100`)
  - **Maksimum mutlak hata (`max_abs_err`):** **`0,0`**
- **Sonuç:** Mevcut `dataset_mil_v2.py` hiç değiştirilmeden `[0, 255]` tam sayı piksel değerleri kayıpsız geri kazanılmaktadır.

---

## 5. `TLU`, `BatchNorm` ve `90 → 32` Kanal Daraltması İleri Geçiş Şekil Doğrulaması

`(4, 3, 64, 64)` boyutlu sentetik `[0, 1]` girdi tensörü üzerinde yürütülen ileri geçiş izlemesi:

| Aşama | İşlem | Çıkış Tensör Şekli | Gözlenen Değer Aralığı |
| :--- | :--- | :---: | :---: |
| 1. Veri Yükleyici Çıktısı | `ManifestBagDataset` | `(4, 3, 64, 64)` | `[0,0 .. 1,0]` |
| 2. Ölçek Geri Kazanımı | `torch.round(x * 255.0)` | `(4, 3, 64, 64)` | `[0 .. 255]` |
| 3. Sabit SRM Bank (`groups=3`) | `Conv2d(3→90, k=5, pad=2, reflect)` | `(4, 90, 64, 64)` | `[-667,17 .. +602,17]` |
| 4. TLU Kırpma (`T=3`) | `torch.clamp(r, -3.0, 3.0)` | `(4, 90, 64, 64)` | `[-3,00 .. +3,00]` |
| 5. Ölçek Kararlılığı | `BatchNorm2d(90)` | `(4, 90, 64, 64)` | Normalize kalıntılar |
| 6. Kanal Daraltma | `Conv1x1(90→32) + BN(32) + ReLU` | `(4, 32, 64, 64)` | — |
| 7. Erken Blok (`stride=1`, `MaxPool` yok) | `Conv3x3(32→32) + BN(32) + ReLU` | `(4, 32, 64, 64)` | — |
| 8. Boyut İndirgeme (`AvgPool`) | `Conv3x3(32→64) + BN(64) + ReLU + AvgPool(2)` | `(4, 64, 32, 32)` | — |
| 9. Havuzlama & Sınıflandırıcı | `AdaptiveAvgPool2d(1) → Linear(64→2)` | `(4, 64)` → `(4, 2)` | Yama logitleri (`z_0, z_1`) |

- **Sonuç:** Tüm düzeltmeler ve sayısal/boyutsal doğrulamalar hatasız geçmiştir; EXP3 kodlaması için teknik onay hazırdır.
