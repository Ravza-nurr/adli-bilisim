# Steganografi Veri Seti Adli Bilişim Analiz Raporu

Kök klasör: `C:\Users\ravza\Downloads\DATASET_SPLIT-20260302T083826Z-1-001\DATASET_SPLIT`

## 1. README özeti

README toplam 2.835 görsel bildiriyor: train 1.984 (%70), validation 426 (%15), test 425 (%15). Bildirilen yöntemler BPCS, LSB ve PVD; seed 42 ve split yapısını koruma bilgisi verilmiş.
README’de verinin üretim kaynağı/iş akışı, gömme oranı veya payload, görsel boyutu ya da lisans belirtilmemiş. CLEAN klasörünün README’deki ağaç ve sınıf adetleri listesinde olmaması bir dokümantasyon tutarsızlığıdır.

## 2. Görsel istatistikleri

| Split | Sınıf | Görsel | Uzantılar | Boyutlar (en yaygın 3) | Renk modları | Dosya KB ort/min/maks |
| --- | --- | --- | --- | --- | --- | --- |
| train | CLEAN | 672 | .png (672) | 256x256 (373), 64x64 (161), 128x128 (118) | RGB (672) | 10.37 / 0.16 / 27.19 |
| train | LSB | 672 | .png (672) | 256x256 (338), 590x445 (162), 128x128 (87) | RGB (672) | 44.26 / 1.44 / 151.09 |
| train | PVD | 640 | .png (640) | 256x256 (335), 590x445 (133), 64x64 (118) | RGB (640) | 37.30 / 1.04 / 165.42 |
| train | BPCS | 672 | .png (672) | 256x256 (329), 590x445 (178), 64x64 (106) | RGB (672) | 45.77 / 0.18 / 148.96 |
| validation | CLEAN | 144 | .png (144) | 256x256 (89), 64x64 (35), 128x128 (14) | RGB (144) | 11.10 / 0.35 / 21.85 |
| validation | LSB | 144 | .png (144) | 256x256 (73), 590x445 (38), 128x128 (16) | RGB (144) | 47.26 / 1.48 / 150.02 |
| validation | PVD | 138 | .png (138) | 256x256 (70), 64x64 (31), 590x445 (31) | RGB (138) | 41.31 / 1.13 / 456.09 |
| validation | BPCS | 144 | .png (144) | 256x256 (69), 590x445 (34), 64x64 (23) | RGB (144) | 42.03 / 0.86 / 149.83 |
| test | CLEAN | 144 | .png (144) | 256x256 (87), 128x128 (27), 64x64 (26) | RGB (144) | 11.12 / 0.27 / 24.58 |
| test | LSB | 144 | .png (144) | 256x256 (75), 590x445 (40), 128x128 (16) | RGB (144) | 49.67 / 1.58 / 150.58 |
| test | PVD | 137 | .png (137) | 256x256 (75), 590x445 (30), 64x64 (25) | RGB (137) | 40.69 / 1.26 / 165.06 |
| test | BPCS | 144 | .png (144) | 256x256 (82), 590x445 (28), 64x64 (22) | RGB (144) | 38.37 / 0.59 / 149.78 |

## 3. Sınıf dengesi

| split | CLEAN | LSB | PVD | BPCS |
| --- | --- | --- | --- | --- |
| train | 672 | 672 | 640 | 672 |
| validation | 144 | 144 | 138 | 144 |
| test | 144 | 144 | 137 | 144 |

| Split | CLEAN | Stego toplam | Stego/CLEAN |
| --- | --- | --- | --- |
| test | 144 | 425 | 2.951 |
| train | 672 | 1984 | 2.952 |
| validation | 144 | 426 | 2.958 |

Sayım oranları her splitte CLEAN ile toplam stego sayısını karşılaştırır. Sınıflar arasındaki farkı yorumlarken mutlak adetler ve oranlar birlikte değerlendirilmelidir.

## 4. Veri sızıntısı kontrolleri

- MD5 ile farklı splitlerde aynı byte içeriği bulunan hash grubu: **17**.
- Aynı dosya adına sahip olup farklı splitlerde ve farklı sınıflarda görülen kaynak adayı grubu: **185**.
- Dosya adı kontrolü sezgiseldir: yeniden adlandırılmış türevleri bulamaz ve aynı adın tesadüfen kullanılmış olabileceğini dışlamaz.

### Eşleşme ayrıntıları

- MD5 `0abe8ba4a97eddd36fa2773288e644ad`; splitler test, train; `train\PVD\full-color_00959.png`, `test\PVD\full-color_2-00959.png`
- MD5 `10c6301c57787a1dd34ec4369651a945`; splitler train, validation; `train\PVD\full-color_2-00954.png`, `validation\PVD\full-color_00954.png`
- MD5 `110945820ceb22a8ab8b01209fa82f15`; splitler train, validation; `train\PVD\full-color_5-00974.png`, `validation\PVD\full-color_4-00974.png`
- MD5 `33dacabe2f2f529e4a8ac1030341430b`; splitler train, validation; `train\PVD\full-color_4-00980.png`, `validation\PVD\full-color_3-00980.png`
- MD5 `3e2a5c996323f85de552e1179142da7d`; splitler test, train; `train\PVD\full-color_6-00968.png`, `test\PVD\full-color_5-00968.png`
- MD5 `4255bb88aa6ff8345ab37f57af0f0c17`; splitler test, validation; `validation\PVD\full-color_00957.png`, `test\PVD\full-color_2-00957.png`
- MD5 `4257350879b72c8790ff71aa4371aa25`; splitler test, train; `train\PVD\full-color_00953.png`, `test\PVD\full-color_2-00953.png`
- MD5 `6b4b6186ef741026d259ea924df44c2b`; splitler train, validation; `train\PVD\full-color_6-00966.png`, `validation\PVD\full-color_5-00966.png`
- MD5 `7eff8f9e010884ca77469cfe0e00e0aa`; splitler test, train; `train\PVD\full-color_2-00950.png`, `test\PVD\full-color_00950.png`
- MD5 `93f1d1c70d9402fd2d210678d6b44c20`; splitler test, train; `train\PVD\full-color_4-00976.png`, `test\PVD\full-color_3-00976.png`
- MD5 `ae8e0b77b3d94c5f719f5f75618c132c`; splitler train, validation; `train\PVD\full-color_5-00977.png`, `validation\PVD\full-color_4-00977.png`
- MD5 `b25d4e093721509cd6d73b38a36ea3c8`; splitler test, train; `train\PVD\android-icon_7483.png`, `test\PVD\android-icon_7475.png`
- MD5 `b7fe75d685569e518ea7bd18f137bb9c`; splitler test, train; `train\PVD\android-icon_7491.png`, `test\PVD\android-icon_7473.png`
- MD5 `cc8681e7027c5788ee549447dda4b5a2`; splitler train, validation; `train\PVD\full-color_5-00973.png`, `validation\PVD\full-color_4-00973.png`
- MD5 `d06ade4f96c3debd13ed71e775f12c5f`; splitler test, train; `train\PVD\full-color_4-00975.png`, `test\PVD\full-color_3-00975.png`
- MD5 `d2c34b20877b785f572fc6af22958c3e`; splitler train, validation; `train\PVD\android-icon_7469.png`, `validation\PVD\android-icon_7496.png`
- MD5 `d94aa1c1b4ade649ebfabe8e21e3b9ec`; splitler test, train; `train\PVD\full-color_4-00979.png`, `test\PVD\full-color_3-00979.png`
- `full-color_0001.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0006.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0007.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0010.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0011.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0013.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0018.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0021.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0023.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0030.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0031.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0032.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0034.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0036.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0038.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0040.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0042.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0043.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0044.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0098.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0099.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0100.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0107.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0109.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0110.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0111.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0113.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0114.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0120.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0121.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0123.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0124.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0127.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0130.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0131.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0132.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0134.png`: splitler test, validation, sınıflar BPCS, LSB
- `full-color_0138.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0140.png`: splitler test, validation, sınıflar BPCS, LSB
- `full-color_0141.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0143.png`: splitler test, train, sınıflar BPCS, LSB
- `full-color_0144.png`: splitler train, validation, sınıflar BPCS, LSB
- `full-color_0145.png`: splitler test, train, sınıflar BPCS, LSB
- `gray_9779.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9780.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9781.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9782.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9785.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9787.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9789.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9791.png`: splitler test, validation, sınıflar BPCS, PVD
- `gray_9792.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9795.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9797.png`: splitler test, validation, sınıflar BPCS, PVD
- `gray_9798.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9799.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9800.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9806.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9807.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9809.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9813.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9818.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9819.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9820.png`: splitler test, validation, sınıflar BPCS, PVD
- `gray_9823.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9825.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9826.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9827.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9831.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9832.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9843.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9845.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9846.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9847.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9849.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9850.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9851.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9859.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9860.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9864.png`: splitler test, validation, sınıflar BPCS, PVD
- `gray_9866.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9867.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9869.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9870.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9871.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9874.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9876.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9877.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9878.png`: splitler test, validation, sınıflar BPCS, PVD
- `gray_9882.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9883.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9884.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9885.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9890.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9892.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9893.png`: splitler test, validation, sınıflar BPCS, PVD
- `gray_9894.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9895.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9896.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9897.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9898.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9901.png`: splitler test, validation, sınıflar BPCS, PVD
- `gray_9903.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9909.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9913.png`: splitler test, validation, sınıflar BPCS, PVD
- `gray_9917.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9920.png`: splitler test, validation, sınıflar BPCS, PVD
- `gray_9922.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9923.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9926.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9927.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9930.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9934.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9935.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9936.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9938.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9941.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9943.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9945.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9946.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9947.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9949.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9951.png`: splitler test, validation, sınıflar BPCS, PVD
- `gray_9952.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9954.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9957.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9958.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9959.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9961.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9965.png`: splitler test, validation, sınıflar BPCS, PVD
- `gray_9966.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9967.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9970.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9972.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9973.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9974.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9976.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9977.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9978.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9979.png`: splitler test, validation, sınıflar BPCS, PVD
- `gray_9980.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9981.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9982.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9984.png`: splitler test, validation, sınıflar BPCS, PVD
- `gray_9985.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9988.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9990.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9994.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9996.png`: splitler test, train, sınıflar BPCS, PVD
- `gray_9997.png`: splitler train, validation, sınıflar BPCS, PVD
- `gray_9998.png`: splitler train, validation, sınıflar BPCS, PVD
- `pokemon_57.png`: splitler train, validation, sınıflar BPCS, PVD
- `pokemon_58.png`: splitler test, train, sınıflar BPCS, PVD
- `pokemon_6.png`: splitler train, validation, sınıflar BPCS, PVD
- `pokemon_60.png`: splitler train, validation, sınıflar BPCS, PVD
- `pokemon_61.png`: splitler train, validation, sınıflar BPCS, PVD
- `pokemon_63.png`: splitler test, train, sınıflar BPCS, PVD
- `pokemon_65-mega.png`: splitler test, train, sınıflar BPCS, PVD
- `pokemon_65.png`: splitler test, train, sınıflar BPCS, PVD
- `pokemon_67.png`: splitler test, train, sınıflar BPCS, PVD
- `pokemon_68.png`: splitler test, train, sınıflar BPCS, PVD
- `pokemon_69.png`: splitler train, validation, sınıflar BPCS, PVD
- `pokemon_7.png`: splitler train, validation, sınıflar BPCS, PVD
- `pokemon_72.png`: splitler test, train, sınıflar BPCS, PVD
- `pokemon_73.png`: splitler train, validation, sınıflar BPCS, PVD
- `pokemon_75.png`: splitler train, validation, sınıflar BPCS, PVD
- `pokemon_76.png`: splitler test, train, sınıflar BPCS, PVD
- `pokemon_78.png`: splitler test, train, sınıflar BPCS, PVD
- `pokemon_79.png`: splitler test, train, sınıflar BPCS, PVD
- `pokemon_81.png`: splitler train, validation, sınıflar BPCS, PVD
- `pokemon_82.png`: splitler test, train, sınıflar BPCS, PVD
- `pokemon_83.png`: splitler train, validation, sınıflar BPCS, PVD
- `pokemon_85.png`: splitler test, validation, sınıflar BPCS, PVD
- `pokemon_86.png`: splitler test, validation, sınıflar BPCS, PVD
- `pokemon_87.png`: splitler test, train, sınıflar BPCS, PVD
- `pokemon_89.png`: splitler train, validation, sınıflar BPCS, PVD
- `pokemon_90.png`: splitler test, train, sınıflar BPCS, PVD
- `pokemon_91.png`: splitler train, validation, sınıflar BPCS, PVD
- `pokemon_92.png`: splitler test, train, sınıflar BPCS, PVD
- `pokemon_93.png`: splitler train, validation, sınıflar BPCS, PVD
- `pokemon_94.png`: splitler test, validation, sınıflar BPCS, PVD
- `pokemon_95.png`: splitler train, validation, sınıflar BPCS, PVD
- `pokemon_96.png`: splitler test, train, sınıflar BPCS, PVD
- `pokemon_98.png`: splitler test, train, sınıflar BPCS, PVD
- `pokemon_99.png`: splitler test, train, sınıflar BPCS, PVD

## 5. Dosya boyutu önyargısı testi

Train üzerinde eğitilen Random Forest, testte CLEAN/stego ikili ayrımı: **Accuracy 0.7364; F1 (stego) 0.8239**. Özellikler: dosya boyutu (KB), genişlik ve yükseklik.

```text
              precision    recall  f1-score   support

       CLEAN       0.48      0.47      0.48       144
       stego       0.82      0.83      0.82       425

    accuracy                           0.74       569
   macro avg       0.65      0.65      0.65       569
weighted avg       0.74      0.74      0.74       569
```

Baseline başarımı kayda değer; dosya boyutu/görsel boyutu sınıf sinyali taşıyor olabilir.

## 6. Sorunlar ve öneriler

- README’ye kaynak veri, üretim kodu/ayarları, payload ve gömme oranı, çözünürlük, lisans ve CLEAN sınıfı bilgileri eklenmeli.
- Splitler arası MD5 veya kaynak adı eşleşmeleri varsa aynı kaynak ailesi tek bir splitte tutulmalı; eşleşmeler manuel doğrulanmalı.
- Boyut baseline’ı yüksekse sınıf başına dosya boyutu/çözünürlük dağılımları dengelenmeli ve boyut eşleştirilmiş bir test setinde yeniden ölçülmeli.
- Dosya adına dayalı kontrol yeniden adlandırılmış türevleri yakalayamaz; gerektiğinde perceptual hash veya görsel benzerlik incelemesi eklenmeli.
- Bu rapor dosyaları yalnızca okur; `analiz_raporu.md` ve `analyze_dataset.py` üretir.
