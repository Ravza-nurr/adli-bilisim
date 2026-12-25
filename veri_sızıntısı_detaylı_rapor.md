# Veri Sızıntısı Detaylı İnceleme Raporu

Kök klasör: `C:\Users\ravza\Downloads\DATASET_SPLIT-20260302T083826Z-1-001\DATASET_SPLIT`

Bu inceleme görselleri yalnızca okur. MD5 byte düzeyinde kesin eşitliği gösterir; pHash görsel görünüş benzerliği için aday bulur ve tek başına aynı kaynağı ispatlamaz.

## 1. MD5 eşleşmeleri

İlk analizdeki farklı splitler arası 17 grup yeniden bulundu: **17**. Aynı MD5, dosya içeriğinin byte düzeyinde aynı olduğunu gösterir. Sınıf ve split konumları aşağıda.

| # | MD5 | Splitler | Sınıflar | Dosyalar |
| --- | --- | --- | --- | --- |
| 1 | 0abe8ba4a97eddd36fa2773288e644ad | test, train | PVD | train\PVD\full-color_00959.png<br>test\PVD\full-color_2-00959.png |
| 2 | 10c6301c57787a1dd34ec4369651a945 | train, validation | PVD | train\PVD\full-color_2-00954.png<br>validation\PVD\full-color_00954.png |
| 3 | 110945820ceb22a8ab8b01209fa82f15 | train, validation | PVD | train\PVD\full-color_5-00974.png<br>validation\PVD\full-color_4-00974.png |
| 4 | 33dacabe2f2f529e4a8ac1030341430b | train, validation | PVD | train\PVD\full-color_4-00980.png<br>validation\PVD\full-color_3-00980.png |
| 5 | 3e2a5c996323f85de552e1179142da7d | test, train | PVD | train\PVD\full-color_6-00968.png<br>test\PVD\full-color_5-00968.png |
| 6 | 4255bb88aa6ff8345ab37f57af0f0c17 | test, validation | PVD | validation\PVD\full-color_00957.png<br>test\PVD\full-color_2-00957.png |
| 7 | 4257350879b72c8790ff71aa4371aa25 | test, train | PVD | train\PVD\full-color_00953.png<br>test\PVD\full-color_2-00953.png |
| 8 | 6b4b6186ef741026d259ea924df44c2b | train, validation | PVD | train\PVD\full-color_6-00966.png<br>validation\PVD\full-color_5-00966.png |
| 9 | 7eff8f9e010884ca77469cfe0e00e0aa | test, train | PVD | train\PVD\full-color_2-00950.png<br>test\PVD\full-color_00950.png |
| 10 | 93f1d1c70d9402fd2d210678d6b44c20 | test, train | PVD | train\PVD\full-color_4-00976.png<br>test\PVD\full-color_3-00976.png |
| 11 | ae8e0b77b3d94c5f719f5f75618c132c | train, validation | PVD | train\PVD\full-color_5-00977.png<br>validation\PVD\full-color_4-00977.png |
| 12 | b25d4e093721509cd6d73b38a36ea3c8 | test, train | PVD | train\PVD\android-icon_7483.png<br>test\PVD\android-icon_7475.png |
| 13 | b7fe75d685569e518ea7bd18f137bb9c | test, train | PVD | train\PVD\android-icon_7491.png<br>test\PVD\android-icon_7473.png |
| 14 | cc8681e7027c5788ee549447dda4b5a2 | train, validation | PVD | train\PVD\full-color_5-00973.png<br>validation\PVD\full-color_4-00973.png |
| 15 | d06ade4f96c3debd13ed71e775f12c5f | test, train | PVD | train\PVD\full-color_4-00975.png<br>test\PVD\full-color_3-00975.png |
| 16 | d2c34b20877b785f572fc6af22958c3e | train, validation | PVD | train\PVD\android-icon_7469.png<br>validation\PVD\android-icon_7496.png |
| 17 | d94aa1c1b4ade649ebfabe8e21e3b9ec | test, train | PVD | train\PVD\full-color_4-00979.png<br>test\PVD\full-color_3-00979.png |

## 2. Aynı temel dosya adına sahip kaynak adayları

Farklı sınıflarda ve birden fazla splitte görülen filename adayları: **185**. Pairwise pHash karşılaştırma eşiği ≤6/64 bit olarak kullanıldı; bu eşik yalnızca görsel benzerlik adayıdır.

| Filename anahtarı | Dosya A | Dosya B | Sınıf A/B | Split A/B | Aynı MD5 | pHash uzaklığı | Yorum |
| --- | --- | --- | --- | --- | --- | --- | --- |
| clean_00001.png | train\CLEAN\CLEAN_00001.png | validation\CLEAN\CLEAN_00001.png | CLEAN | CLEAN | train | validation | no | 26 | pHash uzak / belirsiz |
| clean_00001.png | train\CLEAN\CLEAN_00001.png | test\CLEAN\CLEAN_00001.png | CLEAN | CLEAN | train | test | no | 32 | pHash uzak / belirsiz |
| clean_00001.png | validation\CLEAN\CLEAN_00001.png | test\CLEAN\CLEAN_00001.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00002.png | train\CLEAN\CLEAN_00002.png | validation\CLEAN\CLEAN_00002.png | CLEAN | CLEAN | train | validation | no | 34 | pHash uzak / belirsiz |
| clean_00002.png | train\CLEAN\CLEAN_00002.png | test\CLEAN\CLEAN_00002.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00002.png | validation\CLEAN\CLEAN_00002.png | test\CLEAN\CLEAN_00002.png | CLEAN | CLEAN | validation | test | no | 16 | pHash uzak / belirsiz |
| clean_00003.png | train\CLEAN\CLEAN_00003.png | validation\CLEAN\CLEAN_00003.png | CLEAN | CLEAN | train | validation | no | 8 | pHash uzak / belirsiz |
| clean_00003.png | train\CLEAN\CLEAN_00003.png | test\CLEAN\CLEAN_00003.png | CLEAN | CLEAN | train | test | no | 6 | pHash yakın, aday |
| clean_00003.png | validation\CLEAN\CLEAN_00003.png | test\CLEAN\CLEAN_00003.png | CLEAN | CLEAN | validation | test | no | 6 | pHash yakın, aday |
| clean_00004.png | train\CLEAN\CLEAN_00004.png | validation\CLEAN\CLEAN_00004.png | CLEAN | CLEAN | train | validation | no | 28 | pHash uzak / belirsiz |
| clean_00004.png | train\CLEAN\CLEAN_00004.png | test\CLEAN\CLEAN_00004.png | CLEAN | CLEAN | train | test | no | 24 | pHash uzak / belirsiz |
| clean_00004.png | validation\CLEAN\CLEAN_00004.png | test\CLEAN\CLEAN_00004.png | CLEAN | CLEAN | validation | test | no | 28 | pHash uzak / belirsiz |
| clean_00005.png | train\CLEAN\CLEAN_00005.png | validation\CLEAN\CLEAN_00005.png | CLEAN | CLEAN | train | validation | no | 4 | pHash yakın, aday |
| clean_00005.png | train\CLEAN\CLEAN_00005.png | test\CLEAN\CLEAN_00005.png | CLEAN | CLEAN | train | test | no | 36 | pHash uzak / belirsiz |
| clean_00005.png | validation\CLEAN\CLEAN_00005.png | test\CLEAN\CLEAN_00005.png | CLEAN | CLEAN | validation | test | no | 38 | pHash uzak / belirsiz |
| clean_00006.png | train\CLEAN\CLEAN_00006.png | validation\CLEAN\CLEAN_00006.png | CLEAN | CLEAN | train | validation | no | 10 | pHash uzak / belirsiz |
| clean_00006.png | train\CLEAN\CLEAN_00006.png | test\CLEAN\CLEAN_00006.png | CLEAN | CLEAN | train | test | no | 36 | pHash uzak / belirsiz |
| clean_00006.png | validation\CLEAN\CLEAN_00006.png | test\CLEAN\CLEAN_00006.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00007.png | train\CLEAN\CLEAN_00007.png | validation\CLEAN\CLEAN_00007.png | CLEAN | CLEAN | train | validation | no | 38 | pHash uzak / belirsiz |
| clean_00007.png | train\CLEAN\CLEAN_00007.png | test\CLEAN\CLEAN_00007.png | CLEAN | CLEAN | train | test | no | 16 | pHash uzak / belirsiz |
| clean_00007.png | validation\CLEAN\CLEAN_00007.png | test\CLEAN\CLEAN_00007.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00008.png | train\CLEAN\CLEAN_00008.png | validation\CLEAN\CLEAN_00008.png | CLEAN | CLEAN | train | validation | no | 26 | pHash uzak / belirsiz |
| clean_00008.png | train\CLEAN\CLEAN_00008.png | test\CLEAN\CLEAN_00008.png | CLEAN | CLEAN | train | test | no | 22 | pHash uzak / belirsiz |
| clean_00008.png | validation\CLEAN\CLEAN_00008.png | test\CLEAN\CLEAN_00008.png | CLEAN | CLEAN | validation | test | no | 26 | pHash uzak / belirsiz |
| clean_00009.png | train\CLEAN\CLEAN_00009.png | validation\CLEAN\CLEAN_00009.png | CLEAN | CLEAN | train | validation | no | 28 | pHash uzak / belirsiz |
| clean_00009.png | train\CLEAN\CLEAN_00009.png | test\CLEAN\CLEAN_00009.png | CLEAN | CLEAN | train | test | no | 6 | pHash yakın, aday |
| clean_00009.png | validation\CLEAN\CLEAN_00009.png | test\CLEAN\CLEAN_00009.png | CLEAN | CLEAN | validation | test | no | 26 | pHash uzak / belirsiz |
| clean_00010.png | train\CLEAN\CLEAN_00010.png | validation\CLEAN\CLEAN_00010.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00010.png | train\CLEAN\CLEAN_00010.png | test\CLEAN\CLEAN_00010.png | CLEAN | CLEAN | train | test | no | 28 | pHash uzak / belirsiz |
| clean_00010.png | validation\CLEAN\CLEAN_00010.png | test\CLEAN\CLEAN_00010.png | CLEAN | CLEAN | validation | test | no | 12 | pHash uzak / belirsiz |
| clean_00011.png | train\CLEAN\CLEAN_00011.png | validation\CLEAN\CLEAN_00011.png | CLEAN | CLEAN | train | validation | no | 32 | pHash uzak / belirsiz |
| clean_00011.png | train\CLEAN\CLEAN_00011.png | test\CLEAN\CLEAN_00011.png | CLEAN | CLEAN | train | test | no | 34 | pHash uzak / belirsiz |
| clean_00011.png | validation\CLEAN\CLEAN_00011.png | test\CLEAN\CLEAN_00011.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00012.png | train\CLEAN\CLEAN_00012.png | validation\CLEAN\CLEAN_00012.png | CLEAN | CLEAN | train | validation | no | 22 | pHash uzak / belirsiz |
| clean_00012.png | train\CLEAN\CLEAN_00012.png | test\CLEAN\CLEAN_00012.png | CLEAN | CLEAN | train | test | no | 28 | pHash uzak / belirsiz |
| clean_00012.png | validation\CLEAN\CLEAN_00012.png | test\CLEAN\CLEAN_00012.png | CLEAN | CLEAN | validation | test | no | 12 | pHash uzak / belirsiz |
| clean_00013.png | train\CLEAN\CLEAN_00013.png | validation\CLEAN\CLEAN_00013.png | CLEAN | CLEAN | train | validation | no | 24 | pHash uzak / belirsiz |
| clean_00013.png | train\CLEAN\CLEAN_00013.png | test\CLEAN\CLEAN_00013.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00013.png | validation\CLEAN\CLEAN_00013.png | test\CLEAN\CLEAN_00013.png | CLEAN | CLEAN | validation | test | no | 22 | pHash uzak / belirsiz |
| clean_00014.png | train\CLEAN\CLEAN_00014.png | validation\CLEAN\CLEAN_00014.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00014.png | train\CLEAN\CLEAN_00014.png | test\CLEAN\CLEAN_00014.png | CLEAN | CLEAN | train | test | no | 34 | pHash uzak / belirsiz |
| clean_00014.png | validation\CLEAN\CLEAN_00014.png | test\CLEAN\CLEAN_00014.png | CLEAN | CLEAN | validation | test | no | 24 | pHash uzak / belirsiz |
| clean_00015.png | train\CLEAN\CLEAN_00015.png | validation\CLEAN\CLEAN_00015.png | CLEAN | CLEAN | train | validation | no | 2 | pHash yakın, aday |
| clean_00015.png | train\CLEAN\CLEAN_00015.png | test\CLEAN\CLEAN_00015.png | CLEAN | CLEAN | train | test | no | 4 | pHash yakın, aday |
| clean_00015.png | validation\CLEAN\CLEAN_00015.png | test\CLEAN\CLEAN_00015.png | CLEAN | CLEAN | validation | test | no | 4 | pHash yakın, aday |
| clean_00016.png | train\CLEAN\CLEAN_00016.png | validation\CLEAN\CLEAN_00016.png | CLEAN | CLEAN | train | validation | no | 32 | pHash uzak / belirsiz |
| clean_00016.png | train\CLEAN\CLEAN_00016.png | test\CLEAN\CLEAN_00016.png | CLEAN | CLEAN | train | test | no | 34 | pHash uzak / belirsiz |
| clean_00016.png | validation\CLEAN\CLEAN_00016.png | test\CLEAN\CLEAN_00016.png | CLEAN | CLEAN | validation | test | no | 28 | pHash uzak / belirsiz |
| clean_00017.png | train\CLEAN\CLEAN_00017.png | validation\CLEAN\CLEAN_00017.png | CLEAN | CLEAN | train | validation | no | 8 | pHash uzak / belirsiz |
| clean_00017.png | train\CLEAN\CLEAN_00017.png | test\CLEAN\CLEAN_00017.png | CLEAN | CLEAN | train | test | no | 26 | pHash uzak / belirsiz |
| clean_00017.png | validation\CLEAN\CLEAN_00017.png | test\CLEAN\CLEAN_00017.png | CLEAN | CLEAN | validation | test | no | 28 | pHash uzak / belirsiz |
| clean_00018.png | train\CLEAN\CLEAN_00018.png | validation\CLEAN\CLEAN_00018.png | CLEAN | CLEAN | train | validation | no | 16 | pHash uzak / belirsiz |
| clean_00018.png | train\CLEAN\CLEAN_00018.png | test\CLEAN\CLEAN_00018.png | CLEAN | CLEAN | train | test | no | 10 | pHash uzak / belirsiz |
| clean_00018.png | validation\CLEAN\CLEAN_00018.png | test\CLEAN\CLEAN_00018.png | CLEAN | CLEAN | validation | test | no | 10 | pHash uzak / belirsiz |
| clean_00019.png | train\CLEAN\CLEAN_00019.png | validation\CLEAN\CLEAN_00019.png | CLEAN | CLEAN | train | validation | no | 12 | pHash uzak / belirsiz |
| clean_00019.png | train\CLEAN\CLEAN_00019.png | test\CLEAN\CLEAN_00019.png | CLEAN | CLEAN | train | test | no | 8 | pHash uzak / belirsiz |
| clean_00019.png | validation\CLEAN\CLEAN_00019.png | test\CLEAN\CLEAN_00019.png | CLEAN | CLEAN | validation | test | no | 18 | pHash uzak / belirsiz |
| clean_00020.png | train\CLEAN\CLEAN_00020.png | validation\CLEAN\CLEAN_00020.png | CLEAN | CLEAN | train | validation | no | 24 | pHash uzak / belirsiz |
| clean_00020.png | train\CLEAN\CLEAN_00020.png | test\CLEAN\CLEAN_00020.png | CLEAN | CLEAN | train | test | no | 28 | pHash uzak / belirsiz |
| clean_00020.png | validation\CLEAN\CLEAN_00020.png | test\CLEAN\CLEAN_00020.png | CLEAN | CLEAN | validation | test | no | 24 | pHash uzak / belirsiz |
| clean_00021.png | train\CLEAN\CLEAN_00021.png | validation\CLEAN\CLEAN_00021.png | CLEAN | CLEAN | train | validation | no | 26 | pHash uzak / belirsiz |
| clean_00021.png | train\CLEAN\CLEAN_00021.png | test\CLEAN\CLEAN_00021.png | CLEAN | CLEAN | train | test | no | 28 | pHash uzak / belirsiz |
| clean_00021.png | validation\CLEAN\CLEAN_00021.png | test\CLEAN\CLEAN_00021.png | CLEAN | CLEAN | validation | test | no | 16 | pHash uzak / belirsiz |
| clean_00022.png | train\CLEAN\CLEAN_00022.png | validation\CLEAN\CLEAN_00022.png | CLEAN | CLEAN | train | validation | no | 20 | pHash uzak / belirsiz |
| clean_00022.png | train\CLEAN\CLEAN_00022.png | test\CLEAN\CLEAN_00022.png | CLEAN | CLEAN | train | test | no | 20 | pHash uzak / belirsiz |
| clean_00022.png | validation\CLEAN\CLEAN_00022.png | test\CLEAN\CLEAN_00022.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00023.png | train\CLEAN\CLEAN_00023.png | validation\CLEAN\CLEAN_00023.png | CLEAN | CLEAN | train | validation | no | 32 | pHash uzak / belirsiz |
| clean_00023.png | train\CLEAN\CLEAN_00023.png | test\CLEAN\CLEAN_00023.png | CLEAN | CLEAN | train | test | no | 28 | pHash uzak / belirsiz |
| clean_00023.png | validation\CLEAN\CLEAN_00023.png | test\CLEAN\CLEAN_00023.png | CLEAN | CLEAN | validation | test | no | 14 | pHash uzak / belirsiz |
| clean_00024.png | train\CLEAN\CLEAN_00024.png | validation\CLEAN\CLEAN_00024.png | CLEAN | CLEAN | train | validation | no | 34 | pHash uzak / belirsiz |
| clean_00024.png | train\CLEAN\CLEAN_00024.png | test\CLEAN\CLEAN_00024.png | CLEAN | CLEAN | train | test | no | 28 | pHash uzak / belirsiz |
| clean_00024.png | validation\CLEAN\CLEAN_00024.png | test\CLEAN\CLEAN_00024.png | CLEAN | CLEAN | validation | test | no | 14 | pHash uzak / belirsiz |
| clean_00025.png | train\CLEAN\CLEAN_00025.png | validation\CLEAN\CLEAN_00025.png | CLEAN | CLEAN | train | validation | no | 10 | pHash uzak / belirsiz |
| clean_00025.png | train\CLEAN\CLEAN_00025.png | test\CLEAN\CLEAN_00025.png | CLEAN | CLEAN | train | test | no | 14 | pHash uzak / belirsiz |
| clean_00025.png | validation\CLEAN\CLEAN_00025.png | test\CLEAN\CLEAN_00025.png | CLEAN | CLEAN | validation | test | no | 14 | pHash uzak / belirsiz |
| clean_00026.png | train\CLEAN\CLEAN_00026.png | validation\CLEAN\CLEAN_00026.png | CLEAN | CLEAN | train | validation | no | 14 | pHash uzak / belirsiz |
| clean_00026.png | train\CLEAN\CLEAN_00026.png | test\CLEAN\CLEAN_00026.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00026.png | validation\CLEAN\CLEAN_00026.png | test\CLEAN\CLEAN_00026.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00027.png | train\CLEAN\CLEAN_00027.png | validation\CLEAN\CLEAN_00027.png | CLEAN | CLEAN | train | validation | no | 24 | pHash uzak / belirsiz |
| clean_00027.png | train\CLEAN\CLEAN_00027.png | test\CLEAN\CLEAN_00027.png | CLEAN | CLEAN | train | test | no | 40 | pHash uzak / belirsiz |
| clean_00027.png | validation\CLEAN\CLEAN_00027.png | test\CLEAN\CLEAN_00027.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00028.png | train\CLEAN\CLEAN_00028.png | validation\CLEAN\CLEAN_00028.png | CLEAN | CLEAN | train | validation | no | 16 | pHash uzak / belirsiz |
| clean_00028.png | train\CLEAN\CLEAN_00028.png | test\CLEAN\CLEAN_00028.png | CLEAN | CLEAN | train | test | no | 10 | pHash uzak / belirsiz |
| clean_00028.png | validation\CLEAN\CLEAN_00028.png | test\CLEAN\CLEAN_00028.png | CLEAN | CLEAN | validation | test | no | 14 | pHash uzak / belirsiz |
| clean_00029.png | train\CLEAN\CLEAN_00029.png | validation\CLEAN\CLEAN_00029.png | CLEAN | CLEAN | train | validation | no | 28 | pHash uzak / belirsiz |
| clean_00029.png | train\CLEAN\CLEAN_00029.png | test\CLEAN\CLEAN_00029.png | CLEAN | CLEAN | train | test | no | 32 | pHash uzak / belirsiz |
| clean_00029.png | validation\CLEAN\CLEAN_00029.png | test\CLEAN\CLEAN_00029.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00030.png | train\CLEAN\CLEAN_00030.png | validation\CLEAN\CLEAN_00030.png | CLEAN | CLEAN | train | validation | no | 34 | pHash uzak / belirsiz |
| clean_00030.png | train\CLEAN\CLEAN_00030.png | test\CLEAN\CLEAN_00030.png | CLEAN | CLEAN | train | test | no | 34 | pHash uzak / belirsiz |
| clean_00030.png | validation\CLEAN\CLEAN_00030.png | test\CLEAN\CLEAN_00030.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00031.png | train\CLEAN\CLEAN_00031.png | validation\CLEAN\CLEAN_00031.png | CLEAN | CLEAN | train | validation | no | 16 | pHash uzak / belirsiz |
| clean_00031.png | train\CLEAN\CLEAN_00031.png | test\CLEAN\CLEAN_00031.png | CLEAN | CLEAN | train | test | no | 12 | pHash uzak / belirsiz |
| clean_00031.png | validation\CLEAN\CLEAN_00031.png | test\CLEAN\CLEAN_00031.png | CLEAN | CLEAN | validation | test | no | 12 | pHash uzak / belirsiz |
| clean_00032.png | train\CLEAN\CLEAN_00032.png | validation\CLEAN\CLEAN_00032.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00032.png | train\CLEAN\CLEAN_00032.png | test\CLEAN\CLEAN_00032.png | CLEAN | CLEAN | train | test | no | 22 | pHash uzak / belirsiz |
| clean_00032.png | validation\CLEAN\CLEAN_00032.png | test\CLEAN\CLEAN_00032.png | CLEAN | CLEAN | validation | test | no | 24 | pHash uzak / belirsiz |
| clean_00033.png | train\CLEAN\CLEAN_00033.png | validation\CLEAN\CLEAN_00033.png | CLEAN | CLEAN | train | validation | no | 32 | pHash uzak / belirsiz |
| clean_00033.png | train\CLEAN\CLEAN_00033.png | test\CLEAN\CLEAN_00033.png | CLEAN | CLEAN | train | test | no | 28 | pHash uzak / belirsiz |
| clean_00033.png | validation\CLEAN\CLEAN_00033.png | test\CLEAN\CLEAN_00033.png | CLEAN | CLEAN | validation | test | no | 22 | pHash uzak / belirsiz |
| clean_00034.png | train\CLEAN\CLEAN_00034.png | validation\CLEAN\CLEAN_00034.png | CLEAN | CLEAN | train | validation | no | 32 | pHash uzak / belirsiz |
| clean_00034.png | train\CLEAN\CLEAN_00034.png | test\CLEAN\CLEAN_00034.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00034.png | validation\CLEAN\CLEAN_00034.png | test\CLEAN\CLEAN_00034.png | CLEAN | CLEAN | validation | test | no | 4 | pHash yakın, aday |
| clean_00035.png | train\CLEAN\CLEAN_00035.png | validation\CLEAN\CLEAN_00035.png | CLEAN | CLEAN | train | validation | no | 10 | pHash uzak / belirsiz |
| clean_00035.png | train\CLEAN\CLEAN_00035.png | test\CLEAN\CLEAN_00035.png | CLEAN | CLEAN | train | test | no | 4 | pHash yakın, aday |
| clean_00035.png | validation\CLEAN\CLEAN_00035.png | test\CLEAN\CLEAN_00035.png | CLEAN | CLEAN | validation | test | no | 10 | pHash uzak / belirsiz |
| clean_00036.png | train\CLEAN\CLEAN_00036.png | validation\CLEAN\CLEAN_00036.png | CLEAN | CLEAN | train | validation | no | 28 | pHash uzak / belirsiz |
| clean_00036.png | train\CLEAN\CLEAN_00036.png | test\CLEAN\CLEAN_00036.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00036.png | validation\CLEAN\CLEAN_00036.png | test\CLEAN\CLEAN_00036.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00037.png | train\CLEAN\CLEAN_00037.png | validation\CLEAN\CLEAN_00037.png | CLEAN | CLEAN | train | validation | no | 32 | pHash uzak / belirsiz |
| clean_00037.png | train\CLEAN\CLEAN_00037.png | test\CLEAN\CLEAN_00037.png | CLEAN | CLEAN | train | test | no | 34 | pHash uzak / belirsiz |
| clean_00037.png | validation\CLEAN\CLEAN_00037.png | test\CLEAN\CLEAN_00037.png | CLEAN | CLEAN | validation | test | no | 18 | pHash uzak / belirsiz |
| clean_00038.png | train\CLEAN\CLEAN_00038.png | validation\CLEAN\CLEAN_00038.png | CLEAN | CLEAN | train | validation | no | 12 | pHash uzak / belirsiz |
| clean_00038.png | train\CLEAN\CLEAN_00038.png | test\CLEAN\CLEAN_00038.png | CLEAN | CLEAN | train | test | no | 14 | pHash uzak / belirsiz |
| clean_00038.png | validation\CLEAN\CLEAN_00038.png | test\CLEAN\CLEAN_00038.png | CLEAN | CLEAN | validation | test | no | 8 | pHash uzak / belirsiz |
| clean_00039.png | train\CLEAN\CLEAN_00039.png | validation\CLEAN\CLEAN_00039.png | CLEAN | CLEAN | train | validation | no | 4 | pHash yakın, aday |
| clean_00039.png | train\CLEAN\CLEAN_00039.png | test\CLEAN\CLEAN_00039.png | CLEAN | CLEAN | train | test | no | 32 | pHash uzak / belirsiz |
| clean_00039.png | validation\CLEAN\CLEAN_00039.png | test\CLEAN\CLEAN_00039.png | CLEAN | CLEAN | validation | test | no | 34 | pHash uzak / belirsiz |
| clean_00040.png | train\CLEAN\CLEAN_00040.png | validation\CLEAN\CLEAN_00040.png | CLEAN | CLEAN | train | validation | no | 28 | pHash uzak / belirsiz |
| clean_00040.png | train\CLEAN\CLEAN_00040.png | test\CLEAN\CLEAN_00040.png | CLEAN | CLEAN | train | test | no | 26 | pHash uzak / belirsiz |
| clean_00040.png | validation\CLEAN\CLEAN_00040.png | test\CLEAN\CLEAN_00040.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00041.png | train\CLEAN\CLEAN_00041.png | validation\CLEAN\CLEAN_00041.png | CLEAN | CLEAN | train | validation | no | 28 | pHash uzak / belirsiz |
| clean_00041.png | train\CLEAN\CLEAN_00041.png | test\CLEAN\CLEAN_00041.png | CLEAN | CLEAN | train | test | no | 10 | pHash uzak / belirsiz |
| clean_00041.png | validation\CLEAN\CLEAN_00041.png | test\CLEAN\CLEAN_00041.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00042.png | train\CLEAN\CLEAN_00042.png | validation\CLEAN\CLEAN_00042.png | CLEAN | CLEAN | train | validation | no | 26 | pHash uzak / belirsiz |
| clean_00042.png | train\CLEAN\CLEAN_00042.png | test\CLEAN\CLEAN_00042.png | CLEAN | CLEAN | train | test | no | 12 | pHash uzak / belirsiz |
| clean_00042.png | validation\CLEAN\CLEAN_00042.png | test\CLEAN\CLEAN_00042.png | CLEAN | CLEAN | validation | test | no | 28 | pHash uzak / belirsiz |
| clean_00043.png | train\CLEAN\CLEAN_00043.png | validation\CLEAN\CLEAN_00043.png | CLEAN | CLEAN | train | validation | no | 24 | pHash uzak / belirsiz |
| clean_00043.png | train\CLEAN\CLEAN_00043.png | test\CLEAN\CLEAN_00043.png | CLEAN | CLEAN | train | test | no | 28 | pHash uzak / belirsiz |
| clean_00043.png | validation\CLEAN\CLEAN_00043.png | test\CLEAN\CLEAN_00043.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00044.png | train\CLEAN\CLEAN_00044.png | validation\CLEAN\CLEAN_00044.png | CLEAN | CLEAN | train | validation | no | 18 | pHash uzak / belirsiz |
| clean_00044.png | train\CLEAN\CLEAN_00044.png | test\CLEAN\CLEAN_00044.png | CLEAN | CLEAN | train | test | no | 24 | pHash uzak / belirsiz |
| clean_00044.png | validation\CLEAN\CLEAN_00044.png | test\CLEAN\CLEAN_00044.png | CLEAN | CLEAN | validation | test | no | 10 | pHash uzak / belirsiz |
| clean_00045.png | train\CLEAN\CLEAN_00045.png | validation\CLEAN\CLEAN_00045.png | CLEAN | CLEAN | train | validation | no | 34 | pHash uzak / belirsiz |
| clean_00045.png | train\CLEAN\CLEAN_00045.png | test\CLEAN\CLEAN_00045.png | CLEAN | CLEAN | train | test | no | 28 | pHash uzak / belirsiz |
| clean_00045.png | validation\CLEAN\CLEAN_00045.png | test\CLEAN\CLEAN_00045.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00046.png | train\CLEAN\CLEAN_00046.png | validation\CLEAN\CLEAN_00046.png | CLEAN | CLEAN | train | validation | no | 24 | pHash uzak / belirsiz |
| clean_00046.png | train\CLEAN\CLEAN_00046.png | test\CLEAN\CLEAN_00046.png | CLEAN | CLEAN | train | test | no | 26 | pHash uzak / belirsiz |
| clean_00046.png | validation\CLEAN\CLEAN_00046.png | test\CLEAN\CLEAN_00046.png | CLEAN | CLEAN | validation | test | no | 18 | pHash uzak / belirsiz |
| clean_00047.png | train\CLEAN\CLEAN_00047.png | validation\CLEAN\CLEAN_00047.png | CLEAN | CLEAN | train | validation | no | 16 | pHash uzak / belirsiz |
| clean_00047.png | train\CLEAN\CLEAN_00047.png | test\CLEAN\CLEAN_00047.png | CLEAN | CLEAN | train | test | no | 16 | pHash uzak / belirsiz |
| clean_00047.png | validation\CLEAN\CLEAN_00047.png | test\CLEAN\CLEAN_00047.png | CLEAN | CLEAN | validation | test | no | 28 | pHash uzak / belirsiz |
| clean_00048.png | train\CLEAN\CLEAN_00048.png | validation\CLEAN\CLEAN_00048.png | CLEAN | CLEAN | train | validation | no | 26 | pHash uzak / belirsiz |
| clean_00048.png | train\CLEAN\CLEAN_00048.png | test\CLEAN\CLEAN_00048.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00048.png | validation\CLEAN\CLEAN_00048.png | test\CLEAN\CLEAN_00048.png | CLEAN | CLEAN | validation | test | no | 28 | pHash uzak / belirsiz |
| clean_00049.png | train\CLEAN\CLEAN_00049.png | validation\CLEAN\CLEAN_00049.png | CLEAN | CLEAN | train | validation | no | 18 | pHash uzak / belirsiz |
| clean_00049.png | train\CLEAN\CLEAN_00049.png | test\CLEAN\CLEAN_00049.png | CLEAN | CLEAN | train | test | no | 14 | pHash uzak / belirsiz |
| clean_00049.png | validation\CLEAN\CLEAN_00049.png | test\CLEAN\CLEAN_00049.png | CLEAN | CLEAN | validation | test | no | 12 | pHash uzak / belirsiz |
| clean_00050.png | train\CLEAN\CLEAN_00050.png | validation\CLEAN\CLEAN_00050.png | CLEAN | CLEAN | train | validation | no | 26 | pHash uzak / belirsiz |
| clean_00050.png | train\CLEAN\CLEAN_00050.png | test\CLEAN\CLEAN_00050.png | CLEAN | CLEAN | train | test | no | 12 | pHash uzak / belirsiz |
| clean_00050.png | validation\CLEAN\CLEAN_00050.png | test\CLEAN\CLEAN_00050.png | CLEAN | CLEAN | validation | test | no | 26 | pHash uzak / belirsiz |
| clean_00051.png | train\CLEAN\CLEAN_00051.png | validation\CLEAN\CLEAN_00051.png | CLEAN | CLEAN | train | validation | no | 10 | pHash uzak / belirsiz |
| clean_00051.png | train\CLEAN\CLEAN_00051.png | test\CLEAN\CLEAN_00051.png | CLEAN | CLEAN | train | test | no | 10 | pHash uzak / belirsiz |
| clean_00051.png | validation\CLEAN\CLEAN_00051.png | test\CLEAN\CLEAN_00051.png | CLEAN | CLEAN | validation | test | no | 8 | pHash uzak / belirsiz |
| clean_00052.png | train\CLEAN\CLEAN_00052.png | validation\CLEAN\CLEAN_00052.png | CLEAN | CLEAN | train | validation | no | 24 | pHash uzak / belirsiz |
| clean_00052.png | train\CLEAN\CLEAN_00052.png | test\CLEAN\CLEAN_00052.png | CLEAN | CLEAN | train | test | no | 26 | pHash uzak / belirsiz |
| clean_00052.png | validation\CLEAN\CLEAN_00052.png | test\CLEAN\CLEAN_00052.png | CLEAN | CLEAN | validation | test | no | 8 | pHash uzak / belirsiz |
| clean_00053.png | train\CLEAN\CLEAN_00053.png | validation\CLEAN\CLEAN_00053.png | CLEAN | CLEAN | train | validation | no | 12 | pHash uzak / belirsiz |
| clean_00053.png | train\CLEAN\CLEAN_00053.png | test\CLEAN\CLEAN_00053.png | CLEAN | CLEAN | train | test | no | 32 | pHash uzak / belirsiz |
| clean_00053.png | validation\CLEAN\CLEAN_00053.png | test\CLEAN\CLEAN_00053.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00054.png | train\CLEAN\CLEAN_00054.png | validation\CLEAN\CLEAN_00054.png | CLEAN | CLEAN | train | validation | no | 38 | pHash uzak / belirsiz |
| clean_00054.png | train\CLEAN\CLEAN_00054.png | test\CLEAN\CLEAN_00054.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00054.png | validation\CLEAN\CLEAN_00054.png | test\CLEAN\CLEAN_00054.png | CLEAN | CLEAN | validation | test | no | 22 | pHash uzak / belirsiz |
| clean_00055.png | train\CLEAN\CLEAN_00055.png | validation\CLEAN\CLEAN_00055.png | CLEAN | CLEAN | train | validation | no | 26 | pHash uzak / belirsiz |
| clean_00055.png | train\CLEAN\CLEAN_00055.png | test\CLEAN\CLEAN_00055.png | CLEAN | CLEAN | train | test | no | 8 | pHash uzak / belirsiz |
| clean_00055.png | validation\CLEAN\CLEAN_00055.png | test\CLEAN\CLEAN_00055.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00056.png | train\CLEAN\CLEAN_00056.png | validation\CLEAN\CLEAN_00056.png | CLEAN | CLEAN | train | validation | no | 32 | pHash uzak / belirsiz |
| clean_00056.png | train\CLEAN\CLEAN_00056.png | test\CLEAN\CLEAN_00056.png | CLEAN | CLEAN | train | test | no | 34 | pHash uzak / belirsiz |
| clean_00056.png | validation\CLEAN\CLEAN_00056.png | test\CLEAN\CLEAN_00056.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00057.png | train\CLEAN\CLEAN_00057.png | validation\CLEAN\CLEAN_00057.png | CLEAN | CLEAN | train | validation | no | 12 | pHash uzak / belirsiz |
| clean_00057.png | train\CLEAN\CLEAN_00057.png | test\CLEAN\CLEAN_00057.png | CLEAN | CLEAN | train | test | no | 12 | pHash uzak / belirsiz |
| clean_00057.png | validation\CLEAN\CLEAN_00057.png | test\CLEAN\CLEAN_00057.png | CLEAN | CLEAN | validation | test | no | 10 | pHash uzak / belirsiz |
| clean_00058.png | train\CLEAN\CLEAN_00058.png | validation\CLEAN\CLEAN_00058.png | CLEAN | CLEAN | train | validation | no | 32 | pHash uzak / belirsiz |
| clean_00058.png | train\CLEAN\CLEAN_00058.png | test\CLEAN\CLEAN_00058.png | CLEAN | CLEAN | train | test | no | 18 | pHash uzak / belirsiz |
| clean_00058.png | validation\CLEAN\CLEAN_00058.png | test\CLEAN\CLEAN_00058.png | CLEAN | CLEAN | validation | test | no | 28 | pHash uzak / belirsiz |
| clean_00059.png | train\CLEAN\CLEAN_00059.png | validation\CLEAN\CLEAN_00059.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00059.png | train\CLEAN\CLEAN_00059.png | test\CLEAN\CLEAN_00059.png | CLEAN | CLEAN | train | test | no | 8 | pHash uzak / belirsiz |
| clean_00059.png | validation\CLEAN\CLEAN_00059.png | test\CLEAN\CLEAN_00059.png | CLEAN | CLEAN | validation | test | no | 34 | pHash uzak / belirsiz |
| clean_00060.png | train\CLEAN\CLEAN_00060.png | validation\CLEAN\CLEAN_00060.png | CLEAN | CLEAN | train | validation | no | 22 | pHash uzak / belirsiz |
| clean_00060.png | train\CLEAN\CLEAN_00060.png | test\CLEAN\CLEAN_00060.png | CLEAN | CLEAN | train | test | no | 22 | pHash uzak / belirsiz |
| clean_00060.png | validation\CLEAN\CLEAN_00060.png | test\CLEAN\CLEAN_00060.png | CLEAN | CLEAN | validation | test | no | 8 | pHash uzak / belirsiz |
| clean_00061.png | train\CLEAN\CLEAN_00061.png | validation\CLEAN\CLEAN_00061.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00061.png | train\CLEAN\CLEAN_00061.png | test\CLEAN\CLEAN_00061.png | CLEAN | CLEAN | train | test | no | 6 | pHash yakın, aday |
| clean_00061.png | validation\CLEAN\CLEAN_00061.png | test\CLEAN\CLEAN_00061.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00062.png | train\CLEAN\CLEAN_00062.png | validation\CLEAN\CLEAN_00062.png | CLEAN | CLEAN | train | validation | no | 24 | pHash uzak / belirsiz |
| clean_00062.png | train\CLEAN\CLEAN_00062.png | test\CLEAN\CLEAN_00062.png | CLEAN | CLEAN | train | test | no | 16 | pHash uzak / belirsiz |
| clean_00062.png | validation\CLEAN\CLEAN_00062.png | test\CLEAN\CLEAN_00062.png | CLEAN | CLEAN | validation | test | no | 14 | pHash uzak / belirsiz |
| clean_00063.png | train\CLEAN\CLEAN_00063.png | validation\CLEAN\CLEAN_00063.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00063.png | train\CLEAN\CLEAN_00063.png | test\CLEAN\CLEAN_00063.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00063.png | validation\CLEAN\CLEAN_00063.png | test\CLEAN\CLEAN_00063.png | CLEAN | CLEAN | validation | test | no | 34 | pHash uzak / belirsiz |
| clean_00064.png | train\CLEAN\CLEAN_00064.png | validation\CLEAN\CLEAN_00064.png | CLEAN | CLEAN | train | validation | no | 32 | pHash uzak / belirsiz |
| clean_00064.png | train\CLEAN\CLEAN_00064.png | test\CLEAN\CLEAN_00064.png | CLEAN | CLEAN | train | test | no | 16 | pHash uzak / belirsiz |
| clean_00064.png | validation\CLEAN\CLEAN_00064.png | test\CLEAN\CLEAN_00064.png | CLEAN | CLEAN | validation | test | no | 28 | pHash uzak / belirsiz |
| clean_00065.png | train\CLEAN\CLEAN_00065.png | validation\CLEAN\CLEAN_00065.png | CLEAN | CLEAN | train | validation | no | 14 | pHash uzak / belirsiz |
| clean_00065.png | train\CLEAN\CLEAN_00065.png | test\CLEAN\CLEAN_00065.png | CLEAN | CLEAN | train | test | no | 32 | pHash uzak / belirsiz |
| clean_00065.png | validation\CLEAN\CLEAN_00065.png | test\CLEAN\CLEAN_00065.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00066.png | train\CLEAN\CLEAN_00066.png | validation\CLEAN\CLEAN_00066.png | CLEAN | CLEAN | train | validation | no | 34 | pHash uzak / belirsiz |
| clean_00066.png | train\CLEAN\CLEAN_00066.png | test\CLEAN\CLEAN_00066.png | CLEAN | CLEAN | train | test | no | 34 | pHash uzak / belirsiz |
| clean_00066.png | validation\CLEAN\CLEAN_00066.png | test\CLEAN\CLEAN_00066.png | CLEAN | CLEAN | validation | test | no | 14 | pHash uzak / belirsiz |
| clean_00067.png | train\CLEAN\CLEAN_00067.png | validation\CLEAN\CLEAN_00067.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00067.png | train\CLEAN\CLEAN_00067.png | test\CLEAN\CLEAN_00067.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00067.png | validation\CLEAN\CLEAN_00067.png | test\CLEAN\CLEAN_00067.png | CLEAN | CLEAN | validation | test | no | 10 | pHash uzak / belirsiz |
| clean_00068.png | train\CLEAN\CLEAN_00068.png | validation\CLEAN\CLEAN_00068.png | CLEAN | CLEAN | train | validation | no | 28 | pHash uzak / belirsiz |
| clean_00068.png | train\CLEAN\CLEAN_00068.png | test\CLEAN\CLEAN_00068.png | CLEAN | CLEAN | train | test | no | 34 | pHash uzak / belirsiz |
| clean_00068.png | validation\CLEAN\CLEAN_00068.png | test\CLEAN\CLEAN_00068.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00069.png | train\CLEAN\CLEAN_00069.png | validation\CLEAN\CLEAN_00069.png | CLEAN | CLEAN | train | validation | no | 28 | pHash uzak / belirsiz |
| clean_00069.png | train\CLEAN\CLEAN_00069.png | test\CLEAN\CLEAN_00069.png | CLEAN | CLEAN | train | test | no | 28 | pHash uzak / belirsiz |
| clean_00069.png | validation\CLEAN\CLEAN_00069.png | test\CLEAN\CLEAN_00069.png | CLEAN | CLEAN | validation | test | no | 4 | pHash yakın, aday |
| clean_00070.png | train\CLEAN\CLEAN_00070.png | validation\CLEAN\CLEAN_00070.png | CLEAN | CLEAN | train | validation | no | 32 | pHash uzak / belirsiz |
| clean_00070.png | train\CLEAN\CLEAN_00070.png | test\CLEAN\CLEAN_00070.png | CLEAN | CLEAN | train | test | no | 34 | pHash uzak / belirsiz |
| clean_00070.png | validation\CLEAN\CLEAN_00070.png | test\CLEAN\CLEAN_00070.png | CLEAN | CLEAN | validation | test | no | 28 | pHash uzak / belirsiz |
| clean_00071.png | train\CLEAN\CLEAN_00071.png | validation\CLEAN\CLEAN_00071.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00071.png | train\CLEAN\CLEAN_00071.png | test\CLEAN\CLEAN_00071.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00071.png | validation\CLEAN\CLEAN_00071.png | test\CLEAN\CLEAN_00071.png | CLEAN | CLEAN | validation | test | no | 34 | pHash uzak / belirsiz |
| clean_00072.png | train\CLEAN\CLEAN_00072.png | validation\CLEAN\CLEAN_00072.png | CLEAN | CLEAN | train | validation | no | 40 | pHash uzak / belirsiz |
| clean_00072.png | train\CLEAN\CLEAN_00072.png | test\CLEAN\CLEAN_00072.png | CLEAN | CLEAN | train | test | no | 36 | pHash uzak / belirsiz |
| clean_00072.png | validation\CLEAN\CLEAN_00072.png | test\CLEAN\CLEAN_00072.png | CLEAN | CLEAN | validation | test | no | 24 | pHash uzak / belirsiz |
| clean_00073.png | train\CLEAN\CLEAN_00073.png | validation\CLEAN\CLEAN_00073.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00073.png | train\CLEAN\CLEAN_00073.png | test\CLEAN\CLEAN_00073.png | CLEAN | CLEAN | train | test | no | 32 | pHash uzak / belirsiz |
| clean_00073.png | validation\CLEAN\CLEAN_00073.png | test\CLEAN\CLEAN_00073.png | CLEAN | CLEAN | validation | test | no | 22 | pHash uzak / belirsiz |
| clean_00074.png | train\CLEAN\CLEAN_00074.png | validation\CLEAN\CLEAN_00074.png | CLEAN | CLEAN | train | validation | no | 34 | pHash uzak / belirsiz |
| clean_00074.png | train\CLEAN\CLEAN_00074.png | test\CLEAN\CLEAN_00074.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00074.png | validation\CLEAN\CLEAN_00074.png | test\CLEAN\CLEAN_00074.png | CLEAN | CLEAN | validation | test | no | 8 | pHash uzak / belirsiz |
| clean_00075.png | train\CLEAN\CLEAN_00075.png | validation\CLEAN\CLEAN_00075.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00075.png | train\CLEAN\CLEAN_00075.png | test\CLEAN\CLEAN_00075.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00075.png | validation\CLEAN\CLEAN_00075.png | test\CLEAN\CLEAN_00075.png | CLEAN | CLEAN | validation | test | no | 34 | pHash uzak / belirsiz |
| clean_00076.png | train\CLEAN\CLEAN_00076.png | validation\CLEAN\CLEAN_00076.png | CLEAN | CLEAN | train | validation | no | 28 | pHash uzak / belirsiz |
| clean_00076.png | train\CLEAN\CLEAN_00076.png | test\CLEAN\CLEAN_00076.png | CLEAN | CLEAN | train | test | no | 38 | pHash uzak / belirsiz |
| clean_00076.png | validation\CLEAN\CLEAN_00076.png | test\CLEAN\CLEAN_00076.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00077.png | train\CLEAN\CLEAN_00077.png | validation\CLEAN\CLEAN_00077.png | CLEAN | CLEAN | train | validation | no | 28 | pHash uzak / belirsiz |
| clean_00077.png | train\CLEAN\CLEAN_00077.png | test\CLEAN\CLEAN_00077.png | CLEAN | CLEAN | train | test | no | 18 | pHash uzak / belirsiz |
| clean_00077.png | validation\CLEAN\CLEAN_00077.png | test\CLEAN\CLEAN_00077.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00078.png | train\CLEAN\CLEAN_00078.png | validation\CLEAN\CLEAN_00078.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00078.png | train\CLEAN\CLEAN_00078.png | test\CLEAN\CLEAN_00078.png | CLEAN | CLEAN | train | test | no | 8 | pHash uzak / belirsiz |
| clean_00078.png | validation\CLEAN\CLEAN_00078.png | test\CLEAN\CLEAN_00078.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00079.png | train\CLEAN\CLEAN_00079.png | validation\CLEAN\CLEAN_00079.png | CLEAN | CLEAN | train | validation | no | 26 | pHash uzak / belirsiz |
| clean_00079.png | train\CLEAN\CLEAN_00079.png | test\CLEAN\CLEAN_00079.png | CLEAN | CLEAN | train | test | no | 28 | pHash uzak / belirsiz |
| clean_00079.png | validation\CLEAN\CLEAN_00079.png | test\CLEAN\CLEAN_00079.png | CLEAN | CLEAN | validation | test | no | 12 | pHash uzak / belirsiz |
| clean_00080.png | train\CLEAN\CLEAN_00080.png | validation\CLEAN\CLEAN_00080.png | CLEAN | CLEAN | train | validation | no | 24 | pHash uzak / belirsiz |
| clean_00080.png | train\CLEAN\CLEAN_00080.png | test\CLEAN\CLEAN_00080.png | CLEAN | CLEAN | train | test | no | 36 | pHash uzak / belirsiz |
| clean_00080.png | validation\CLEAN\CLEAN_00080.png | test\CLEAN\CLEAN_00080.png | CLEAN | CLEAN | validation | test | no | 36 | pHash uzak / belirsiz |
| clean_00081.png | train\CLEAN\CLEAN_00081.png | validation\CLEAN\CLEAN_00081.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00081.png | train\CLEAN\CLEAN_00081.png | test\CLEAN\CLEAN_00081.png | CLEAN | CLEAN | train | test | no | 34 | pHash uzak / belirsiz |
| clean_00081.png | validation\CLEAN\CLEAN_00081.png | test\CLEAN\CLEAN_00081.png | CLEAN | CLEAN | validation | test | no | 10 | pHash uzak / belirsiz |
| clean_00082.png | train\CLEAN\CLEAN_00082.png | validation\CLEAN\CLEAN_00082.png | CLEAN | CLEAN | train | validation | no | 34 | pHash uzak / belirsiz |
| clean_00082.png | train\CLEAN\CLEAN_00082.png | test\CLEAN\CLEAN_00082.png | CLEAN | CLEAN | train | test | no | 12 | pHash uzak / belirsiz |
| clean_00082.png | validation\CLEAN\CLEAN_00082.png | test\CLEAN\CLEAN_00082.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00083.png | train\CLEAN\CLEAN_00083.png | validation\CLEAN\CLEAN_00083.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00083.png | train\CLEAN\CLEAN_00083.png | test\CLEAN\CLEAN_00083.png | CLEAN | CLEAN | train | test | no | 26 | pHash uzak / belirsiz |
| clean_00083.png | validation\CLEAN\CLEAN_00083.png | test\CLEAN\CLEAN_00083.png | CLEAN | CLEAN | validation | test | no | 10 | pHash uzak / belirsiz |
| clean_00084.png | train\CLEAN\CLEAN_00084.png | validation\CLEAN\CLEAN_00084.png | CLEAN | CLEAN | train | validation | no | 10 | pHash uzak / belirsiz |
| clean_00084.png | train\CLEAN\CLEAN_00084.png | test\CLEAN\CLEAN_00084.png | CLEAN | CLEAN | train | test | no | 32 | pHash uzak / belirsiz |
| clean_00084.png | validation\CLEAN\CLEAN_00084.png | test\CLEAN\CLEAN_00084.png | CLEAN | CLEAN | validation | test | no | 28 | pHash uzak / belirsiz |
| clean_00085.png | train\CLEAN\CLEAN_00085.png | validation\CLEAN\CLEAN_00085.png | CLEAN | CLEAN | train | validation | no | 6 | pHash yakın, aday |
| clean_00085.png | train\CLEAN\CLEAN_00085.png | test\CLEAN\CLEAN_00085.png | CLEAN | CLEAN | train | test | no | 6 | pHash yakın, aday |
| clean_00085.png | validation\CLEAN\CLEAN_00085.png | test\CLEAN\CLEAN_00085.png | CLEAN | CLEAN | validation | test | no | 10 | pHash uzak / belirsiz |
| clean_00086.png | train\CLEAN\CLEAN_00086.png | validation\CLEAN\CLEAN_00086.png | CLEAN | CLEAN | train | validation | no | 24 | pHash uzak / belirsiz |
| clean_00086.png | train\CLEAN\CLEAN_00086.png | test\CLEAN\CLEAN_00086.png | CLEAN | CLEAN | train | test | no | 10 | pHash uzak / belirsiz |
| clean_00086.png | validation\CLEAN\CLEAN_00086.png | test\CLEAN\CLEAN_00086.png | CLEAN | CLEAN | validation | test | no | 24 | pHash uzak / belirsiz |
| clean_00087.png | train\CLEAN\CLEAN_00087.png | validation\CLEAN\CLEAN_00087.png | CLEAN | CLEAN | train | validation | no | 8 | pHash uzak / belirsiz |
| clean_00087.png | train\CLEAN\CLEAN_00087.png | test\CLEAN\CLEAN_00087.png | CLEAN | CLEAN | train | test | no | 10 | pHash uzak / belirsiz |
| clean_00087.png | validation\CLEAN\CLEAN_00087.png | test\CLEAN\CLEAN_00087.png | CLEAN | CLEAN | validation | test | no | 12 | pHash uzak / belirsiz |
| clean_00088.png | train\CLEAN\CLEAN_00088.png | validation\CLEAN\CLEAN_00088.png | CLEAN | CLEAN | train | validation | no | 12 | pHash uzak / belirsiz |
| clean_00088.png | train\CLEAN\CLEAN_00088.png | test\CLEAN\CLEAN_00088.png | CLEAN | CLEAN | train | test | no | 18 | pHash uzak / belirsiz |
| clean_00088.png | validation\CLEAN\CLEAN_00088.png | test\CLEAN\CLEAN_00088.png | CLEAN | CLEAN | validation | test | no | 14 | pHash uzak / belirsiz |
| clean_00089.png | train\CLEAN\CLEAN_00089.png | validation\CLEAN\CLEAN_00089.png | CLEAN | CLEAN | train | validation | no | 34 | pHash uzak / belirsiz |
| clean_00089.png | train\CLEAN\CLEAN_00089.png | test\CLEAN\CLEAN_00089.png | CLEAN | CLEAN | train | test | no | 4 | pHash yakın, aday |
| clean_00089.png | validation\CLEAN\CLEAN_00089.png | test\CLEAN\CLEAN_00089.png | CLEAN | CLEAN | validation | test | no | 34 | pHash uzak / belirsiz |
| clean_00090.png | train\CLEAN\CLEAN_00090.png | validation\CLEAN\CLEAN_00090.png | CLEAN | CLEAN | train | validation | no | 36 | pHash uzak / belirsiz |
| clean_00090.png | train\CLEAN\CLEAN_00090.png | test\CLEAN\CLEAN_00090.png | CLEAN | CLEAN | train | test | no | 22 | pHash uzak / belirsiz |
| clean_00090.png | validation\CLEAN\CLEAN_00090.png | test\CLEAN\CLEAN_00090.png | CLEAN | CLEAN | validation | test | no | 24 | pHash uzak / belirsiz |
| clean_00091.png | train\CLEAN\CLEAN_00091.png | validation\CLEAN\CLEAN_00091.png | CLEAN | CLEAN | train | validation | no | 16 | pHash uzak / belirsiz |
| clean_00091.png | train\CLEAN\CLEAN_00091.png | test\CLEAN\CLEAN_00091.png | CLEAN | CLEAN | train | test | no | 16 | pHash uzak / belirsiz |
| clean_00091.png | validation\CLEAN\CLEAN_00091.png | test\CLEAN\CLEAN_00091.png | CLEAN | CLEAN | validation | test | no | 10 | pHash uzak / belirsiz |
| clean_00092.png | train\CLEAN\CLEAN_00092.png | validation\CLEAN\CLEAN_00092.png | CLEAN | CLEAN | train | validation | no | 34 | pHash uzak / belirsiz |
| clean_00092.png | train\CLEAN\CLEAN_00092.png | test\CLEAN\CLEAN_00092.png | CLEAN | CLEAN | train | test | no | 32 | pHash uzak / belirsiz |
| clean_00092.png | validation\CLEAN\CLEAN_00092.png | test\CLEAN\CLEAN_00092.png | CLEAN | CLEAN | validation | test | no | 28 | pHash uzak / belirsiz |
| clean_00093.png | train\CLEAN\CLEAN_00093.png | validation\CLEAN\CLEAN_00093.png | CLEAN | CLEAN | train | validation | no | 34 | pHash uzak / belirsiz |
| clean_00093.png | train\CLEAN\CLEAN_00093.png | test\CLEAN\CLEAN_00093.png | CLEAN | CLEAN | train | test | no | 38 | pHash uzak / belirsiz |
| clean_00093.png | validation\CLEAN\CLEAN_00093.png | test\CLEAN\CLEAN_00093.png | CLEAN | CLEAN | validation | test | no | 14 | pHash uzak / belirsiz |
| clean_00094.png | train\CLEAN\CLEAN_00094.png | validation\CLEAN\CLEAN_00094.png | CLEAN | CLEAN | train | validation | no | 24 | pHash uzak / belirsiz |
| clean_00094.png | train\CLEAN\CLEAN_00094.png | test\CLEAN\CLEAN_00094.png | CLEAN | CLEAN | train | test | no | 24 | pHash uzak / belirsiz |
| clean_00094.png | validation\CLEAN\CLEAN_00094.png | test\CLEAN\CLEAN_00094.png | CLEAN | CLEAN | validation | test | no | 34 | pHash uzak / belirsiz |
| clean_00095.png | train\CLEAN\CLEAN_00095.png | validation\CLEAN\CLEAN_00095.png | CLEAN | CLEAN | train | validation | no | 36 | pHash uzak / belirsiz |
| clean_00095.png | train\CLEAN\CLEAN_00095.png | test\CLEAN\CLEAN_00095.png | CLEAN | CLEAN | train | test | no | 34 | pHash uzak / belirsiz |
| clean_00095.png | validation\CLEAN\CLEAN_00095.png | test\CLEAN\CLEAN_00095.png | CLEAN | CLEAN | validation | test | no | 14 | pHash uzak / belirsiz |
| clean_00096.png | train\CLEAN\CLEAN_00096.png | validation\CLEAN\CLEAN_00096.png | CLEAN | CLEAN | train | validation | no | 32 | pHash uzak / belirsiz |
| clean_00096.png | train\CLEAN\CLEAN_00096.png | test\CLEAN\CLEAN_00096.png | CLEAN | CLEAN | train | test | no | 26 | pHash uzak / belirsiz |
| clean_00096.png | validation\CLEAN\CLEAN_00096.png | test\CLEAN\CLEAN_00096.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00097.png | train\CLEAN\CLEAN_00097.png | validation\CLEAN\CLEAN_00097.png | CLEAN | CLEAN | train | validation | no | 16 | pHash uzak / belirsiz |
| clean_00097.png | train\CLEAN\CLEAN_00097.png | test\CLEAN\CLEAN_00097.png | CLEAN | CLEAN | train | test | no | 2 | pHash yakın, aday |
| clean_00097.png | validation\CLEAN\CLEAN_00097.png | test\CLEAN\CLEAN_00097.png | CLEAN | CLEAN | validation | test | no | 18 | pHash uzak / belirsiz |
| clean_00098.png | train\CLEAN\CLEAN_00098.png | validation\CLEAN\CLEAN_00098.png | CLEAN | CLEAN | train | validation | no | 18 | pHash uzak / belirsiz |
| clean_00098.png | train\CLEAN\CLEAN_00098.png | test\CLEAN\CLEAN_00098.png | CLEAN | CLEAN | train | test | no | 32 | pHash uzak / belirsiz |
| clean_00098.png | validation\CLEAN\CLEAN_00098.png | test\CLEAN\CLEAN_00098.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00099.png | train\CLEAN\CLEAN_00099.png | validation\CLEAN\CLEAN_00099.png | CLEAN | CLEAN | train | validation | no | 32 | pHash uzak / belirsiz |
| clean_00099.png | train\CLEAN\CLEAN_00099.png | test\CLEAN\CLEAN_00099.png | CLEAN | CLEAN | train | test | no | 32 | pHash uzak / belirsiz |
| clean_00099.png | validation\CLEAN\CLEAN_00099.png | test\CLEAN\CLEAN_00099.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00100.png | train\CLEAN\CLEAN_00100.png | validation\CLEAN\CLEAN_00100.png | CLEAN | CLEAN | train | validation | no | 32 | pHash uzak / belirsiz |
| clean_00100.png | train\CLEAN\CLEAN_00100.png | test\CLEAN\CLEAN_00100.png | CLEAN | CLEAN | train | test | no | 4 | pHash yakın, aday |
| clean_00100.png | validation\CLEAN\CLEAN_00100.png | test\CLEAN\CLEAN_00100.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00101.png | train\CLEAN\CLEAN_00101.png | validation\CLEAN\CLEAN_00101.png | CLEAN | CLEAN | train | validation | no | 24 | pHash uzak / belirsiz |
| clean_00101.png | train\CLEAN\CLEAN_00101.png | test\CLEAN\CLEAN_00101.png | CLEAN | CLEAN | train | test | no | 10 | pHash uzak / belirsiz |
| clean_00101.png | validation\CLEAN\CLEAN_00101.png | test\CLEAN\CLEAN_00101.png | CLEAN | CLEAN | validation | test | no | 20 | pHash uzak / belirsiz |
| clean_00102.png | train\CLEAN\CLEAN_00102.png | validation\CLEAN\CLEAN_00102.png | CLEAN | CLEAN | train | validation | no | 10 | pHash uzak / belirsiz |
| clean_00102.png | train\CLEAN\CLEAN_00102.png | test\CLEAN\CLEAN_00102.png | CLEAN | CLEAN | train | test | no | 16 | pHash uzak / belirsiz |
| clean_00102.png | validation\CLEAN\CLEAN_00102.png | test\CLEAN\CLEAN_00102.png | CLEAN | CLEAN | validation | test | no | 16 | pHash uzak / belirsiz |
| clean_00103.png | train\CLEAN\CLEAN_00103.png | validation\CLEAN\CLEAN_00103.png | CLEAN | CLEAN | train | validation | no | 14 | pHash uzak / belirsiz |
| clean_00103.png | train\CLEAN\CLEAN_00103.png | test\CLEAN\CLEAN_00103.png | CLEAN | CLEAN | train | test | no | 10 | pHash uzak / belirsiz |
| clean_00103.png | validation\CLEAN\CLEAN_00103.png | test\CLEAN\CLEAN_00103.png | CLEAN | CLEAN | validation | test | no | 20 | pHash uzak / belirsiz |
| clean_00104.png | train\CLEAN\CLEAN_00104.png | validation\CLEAN\CLEAN_00104.png | CLEAN | CLEAN | train | validation | no | 4 | pHash yakın, aday |
| clean_00104.png | train\CLEAN\CLEAN_00104.png | test\CLEAN\CLEAN_00104.png | CLEAN | CLEAN | train | test | no | 34 | pHash uzak / belirsiz |
| clean_00104.png | validation\CLEAN\CLEAN_00104.png | test\CLEAN\CLEAN_00104.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00105.png | train\CLEAN\CLEAN_00105.png | validation\CLEAN\CLEAN_00105.png | CLEAN | CLEAN | train | validation | no | 28 | pHash uzak / belirsiz |
| clean_00105.png | train\CLEAN\CLEAN_00105.png | test\CLEAN\CLEAN_00105.png | CLEAN | CLEAN | train | test | no | 16 | pHash uzak / belirsiz |
| clean_00105.png | validation\CLEAN\CLEAN_00105.png | test\CLEAN\CLEAN_00105.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00106.png | train\CLEAN\CLEAN_00106.png | validation\CLEAN\CLEAN_00106.png | CLEAN | CLEAN | train | validation | no | 26 | pHash uzak / belirsiz |
| clean_00106.png | train\CLEAN\CLEAN_00106.png | test\CLEAN\CLEAN_00106.png | CLEAN | CLEAN | train | test | no | 32 | pHash uzak / belirsiz |
| clean_00106.png | validation\CLEAN\CLEAN_00106.png | test\CLEAN\CLEAN_00106.png | CLEAN | CLEAN | validation | test | no | 16 | pHash uzak / belirsiz |
| clean_00107.png | train\CLEAN\CLEAN_00107.png | validation\CLEAN\CLEAN_00107.png | CLEAN | CLEAN | train | validation | no | 38 | pHash uzak / belirsiz |
| clean_00107.png | train\CLEAN\CLEAN_00107.png | test\CLEAN\CLEAN_00107.png | CLEAN | CLEAN | train | test | no | 24 | pHash uzak / belirsiz |
| clean_00107.png | validation\CLEAN\CLEAN_00107.png | test\CLEAN\CLEAN_00107.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00108.png | train\CLEAN\CLEAN_00108.png | validation\CLEAN\CLEAN_00108.png | CLEAN | CLEAN | train | validation | no | 36 | pHash uzak / belirsiz |
| clean_00108.png | train\CLEAN\CLEAN_00108.png | test\CLEAN\CLEAN_00108.png | CLEAN | CLEAN | train | test | no | 28 | pHash uzak / belirsiz |
| clean_00108.png | validation\CLEAN\CLEAN_00108.png | test\CLEAN\CLEAN_00108.png | CLEAN | CLEAN | validation | test | no | 28 | pHash uzak / belirsiz |
| clean_00109.png | train\CLEAN\CLEAN_00109.png | validation\CLEAN\CLEAN_00109.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00109.png | train\CLEAN\CLEAN_00109.png | test\CLEAN\CLEAN_00109.png | CLEAN | CLEAN | train | test | no | 8 | pHash uzak / belirsiz |
| clean_00109.png | validation\CLEAN\CLEAN_00109.png | test\CLEAN\CLEAN_00109.png | CLEAN | CLEAN | validation | test | no | 24 | pHash uzak / belirsiz |
| clean_00110.png | train\CLEAN\CLEAN_00110.png | validation\CLEAN\CLEAN_00110.png | CLEAN | CLEAN | train | validation | no | 36 | pHash uzak / belirsiz |
| clean_00110.png | train\CLEAN\CLEAN_00110.png | test\CLEAN\CLEAN_00110.png | CLEAN | CLEAN | train | test | no | 34 | pHash uzak / belirsiz |
| clean_00110.png | validation\CLEAN\CLEAN_00110.png | test\CLEAN\CLEAN_00110.png | CLEAN | CLEAN | validation | test | no | 8 | pHash uzak / belirsiz |
| clean_00111.png | train\CLEAN\CLEAN_00111.png | validation\CLEAN\CLEAN_00111.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00111.png | train\CLEAN\CLEAN_00111.png | test\CLEAN\CLEAN_00111.png | CLEAN | CLEAN | train | test | no | 16 | pHash uzak / belirsiz |
| clean_00111.png | validation\CLEAN\CLEAN_00111.png | test\CLEAN\CLEAN_00111.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00112.png | train\CLEAN\CLEAN_00112.png | validation\CLEAN\CLEAN_00112.png | CLEAN | CLEAN | train | validation | no | 22 | pHash uzak / belirsiz |
| clean_00112.png | train\CLEAN\CLEAN_00112.png | test\CLEAN\CLEAN_00112.png | CLEAN | CLEAN | train | test | no | 28 | pHash uzak / belirsiz |
| clean_00112.png | validation\CLEAN\CLEAN_00112.png | test\CLEAN\CLEAN_00112.png | CLEAN | CLEAN | validation | test | no | 26 | pHash uzak / belirsiz |
| clean_00113.png | train\CLEAN\CLEAN_00113.png | validation\CLEAN\CLEAN_00113.png | CLEAN | CLEAN | train | validation | no | 26 | pHash uzak / belirsiz |
| clean_00113.png | train\CLEAN\CLEAN_00113.png | test\CLEAN\CLEAN_00113.png | CLEAN | CLEAN | train | test | no | 26 | pHash uzak / belirsiz |
| clean_00113.png | validation\CLEAN\CLEAN_00113.png | test\CLEAN\CLEAN_00113.png | CLEAN | CLEAN | validation | test | no | 28 | pHash uzak / belirsiz |
| clean_00114.png | train\CLEAN\CLEAN_00114.png | validation\CLEAN\CLEAN_00114.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00114.png | train\CLEAN\CLEAN_00114.png | test\CLEAN\CLEAN_00114.png | CLEAN | CLEAN | train | test | no | 14 | pHash uzak / belirsiz |
| clean_00114.png | validation\CLEAN\CLEAN_00114.png | test\CLEAN\CLEAN_00114.png | CLEAN | CLEAN | validation | test | no | 28 | pHash uzak / belirsiz |
| clean_00115.png | train\CLEAN\CLEAN_00115.png | validation\CLEAN\CLEAN_00115.png | CLEAN | CLEAN | train | validation | no | 32 | pHash uzak / belirsiz |
| clean_00115.png | train\CLEAN\CLEAN_00115.png | test\CLEAN\CLEAN_00115.png | CLEAN | CLEAN | train | test | no | 28 | pHash uzak / belirsiz |
| clean_00115.png | validation\CLEAN\CLEAN_00115.png | test\CLEAN\CLEAN_00115.png | CLEAN | CLEAN | validation | test | no | 26 | pHash uzak / belirsiz |
| clean_00116.png | train\CLEAN\CLEAN_00116.png | validation\CLEAN\CLEAN_00116.png | CLEAN | CLEAN | train | validation | no | 32 | pHash uzak / belirsiz |
| clean_00116.png | train\CLEAN\CLEAN_00116.png | test\CLEAN\CLEAN_00116.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00116.png | validation\CLEAN\CLEAN_00116.png | test\CLEAN\CLEAN_00116.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00117.png | train\CLEAN\CLEAN_00117.png | validation\CLEAN\CLEAN_00117.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00117.png | train\CLEAN\CLEAN_00117.png | test\CLEAN\CLEAN_00117.png | CLEAN | CLEAN | train | test | no | 34 | pHash uzak / belirsiz |
| clean_00117.png | validation\CLEAN\CLEAN_00117.png | test\CLEAN\CLEAN_00117.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00118.png | train\CLEAN\CLEAN_00118.png | validation\CLEAN\CLEAN_00118.png | CLEAN | CLEAN | train | validation | no | 28 | pHash uzak / belirsiz |
| clean_00118.png | train\CLEAN\CLEAN_00118.png | test\CLEAN\CLEAN_00118.png | CLEAN | CLEAN | train | test | no | 24 | pHash uzak / belirsiz |
| clean_00118.png | validation\CLEAN\CLEAN_00118.png | test\CLEAN\CLEAN_00118.png | CLEAN | CLEAN | validation | test | no | 12 | pHash uzak / belirsiz |
| clean_00119.png | train\CLEAN\CLEAN_00119.png | validation\CLEAN\CLEAN_00119.png | CLEAN | CLEAN | train | validation | no | 36 | pHash uzak / belirsiz |
| clean_00119.png | train\CLEAN\CLEAN_00119.png | test\CLEAN\CLEAN_00119.png | CLEAN | CLEAN | train | test | no | 14 | pHash uzak / belirsiz |
| clean_00119.png | validation\CLEAN\CLEAN_00119.png | test\CLEAN\CLEAN_00119.png | CLEAN | CLEAN | validation | test | no | 36 | pHash uzak / belirsiz |
| clean_00120.png | train\CLEAN\CLEAN_00120.png | validation\CLEAN\CLEAN_00120.png | CLEAN | CLEAN | train | validation | no | 34 | pHash uzak / belirsiz |
| clean_00120.png | train\CLEAN\CLEAN_00120.png | test\CLEAN\CLEAN_00120.png | CLEAN | CLEAN | train | test | no | 32 | pHash uzak / belirsiz |
| clean_00120.png | validation\CLEAN\CLEAN_00120.png | test\CLEAN\CLEAN_00120.png | CLEAN | CLEAN | validation | test | no | 2 | pHash yakın, aday |
| clean_00121.png | train\CLEAN\CLEAN_00121.png | validation\CLEAN\CLEAN_00121.png | CLEAN | CLEAN | train | validation | no | 36 | pHash uzak / belirsiz |
| clean_00121.png | train\CLEAN\CLEAN_00121.png | test\CLEAN\CLEAN_00121.png | CLEAN | CLEAN | train | test | no | 14 | pHash uzak / belirsiz |
| clean_00121.png | validation\CLEAN\CLEAN_00121.png | test\CLEAN\CLEAN_00121.png | CLEAN | CLEAN | validation | test | no | 38 | pHash uzak / belirsiz |
| clean_00122.png | train\CLEAN\CLEAN_00122.png | validation\CLEAN\CLEAN_00122.png | CLEAN | CLEAN | train | validation | no | 22 | pHash uzak / belirsiz |
| clean_00122.png | train\CLEAN\CLEAN_00122.png | test\CLEAN\CLEAN_00122.png | CLEAN | CLEAN | train | test | no | 22 | pHash uzak / belirsiz |
| clean_00122.png | validation\CLEAN\CLEAN_00122.png | test\CLEAN\CLEAN_00122.png | CLEAN | CLEAN | validation | test | no | 6 | pHash yakın, aday |
| clean_00123.png | train\CLEAN\CLEAN_00123.png | validation\CLEAN\CLEAN_00123.png | CLEAN | CLEAN | train | validation | no | 28 | pHash uzak / belirsiz |
| clean_00123.png | train\CLEAN\CLEAN_00123.png | test\CLEAN\CLEAN_00123.png | CLEAN | CLEAN | train | test | no | 32 | pHash uzak / belirsiz |
| clean_00123.png | validation\CLEAN\CLEAN_00123.png | test\CLEAN\CLEAN_00123.png | CLEAN | CLEAN | validation | test | no | 16 | pHash uzak / belirsiz |
| clean_00124.png | train\CLEAN\CLEAN_00124.png | validation\CLEAN\CLEAN_00124.png | CLEAN | CLEAN | train | validation | no | 26 | pHash uzak / belirsiz |
| clean_00124.png | train\CLEAN\CLEAN_00124.png | test\CLEAN\CLEAN_00124.png | CLEAN | CLEAN | train | test | no | 32 | pHash uzak / belirsiz |
| clean_00124.png | validation\CLEAN\CLEAN_00124.png | test\CLEAN\CLEAN_00124.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00125.png | train\CLEAN\CLEAN_00125.png | validation\CLEAN\CLEAN_00125.png | CLEAN | CLEAN | train | validation | no | 10 | pHash uzak / belirsiz |
| clean_00125.png | train\CLEAN\CLEAN_00125.png | test\CLEAN\CLEAN_00125.png | CLEAN | CLEAN | train | test | no | 10 | pHash uzak / belirsiz |
| clean_00125.png | validation\CLEAN\CLEAN_00125.png | test\CLEAN\CLEAN_00125.png | CLEAN | CLEAN | validation | test | no | 6 | pHash yakın, aday |
| clean_00126.png | train\CLEAN\CLEAN_00126.png | validation\CLEAN\CLEAN_00126.png | CLEAN | CLEAN | train | validation | no | 12 | pHash uzak / belirsiz |
| clean_00126.png | train\CLEAN\CLEAN_00126.png | test\CLEAN\CLEAN_00126.png | CLEAN | CLEAN | train | test | no | 28 | pHash uzak / belirsiz |
| clean_00126.png | validation\CLEAN\CLEAN_00126.png | test\CLEAN\CLEAN_00126.png | CLEAN | CLEAN | validation | test | no | 28 | pHash uzak / belirsiz |
| clean_00127.png | train\CLEAN\CLEAN_00127.png | validation\CLEAN\CLEAN_00127.png | CLEAN | CLEAN | train | validation | no | 34 | pHash uzak / belirsiz |
| clean_00127.png | train\CLEAN\CLEAN_00127.png | test\CLEAN\CLEAN_00127.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00127.png | validation\CLEAN\CLEAN_00127.png | test\CLEAN\CLEAN_00127.png | CLEAN | CLEAN | validation | test | no | 30 | pHash uzak / belirsiz |
| clean_00128.png | train\CLEAN\CLEAN_00128.png | validation\CLEAN\CLEAN_00128.png | CLEAN | CLEAN | train | validation | no | 12 | pHash uzak / belirsiz |
| clean_00128.png | train\CLEAN\CLEAN_00128.png | test\CLEAN\CLEAN_00128.png | CLEAN | CLEAN | train | test | no | 8 | pHash uzak / belirsiz |
| clean_00128.png | validation\CLEAN\CLEAN_00128.png | test\CLEAN\CLEAN_00128.png | CLEAN | CLEAN | validation | test | no | 6 | pHash yakın, aday |
| clean_00129.png | train\CLEAN\CLEAN_00129.png | validation\CLEAN\CLEAN_00129.png | CLEAN | CLEAN | train | validation | no | 20 | pHash uzak / belirsiz |
| clean_00129.png | train\CLEAN\CLEAN_00129.png | test\CLEAN\CLEAN_00129.png | CLEAN | CLEAN | train | test | no | 0 | pHash yakın, aday |
| clean_00129.png | validation\CLEAN\CLEAN_00129.png | test\CLEAN\CLEAN_00129.png | CLEAN | CLEAN | validation | test | no | 20 | pHash uzak / belirsiz |
| clean_00130.png | train\CLEAN\CLEAN_00130.png | validation\CLEAN\CLEAN_00130.png | CLEAN | CLEAN | train | validation | no | 6 | pHash yakın, aday |
| clean_00130.png | train\CLEAN\CLEAN_00130.png | test\CLEAN\CLEAN_00130.png | CLEAN | CLEAN | train | test | no | 12 | pHash uzak / belirsiz |
| clean_00130.png | validation\CLEAN\CLEAN_00130.png | test\CLEAN\CLEAN_00130.png | CLEAN | CLEAN | validation | test | no | 8 | pHash uzak / belirsiz |
| clean_00131.png | train\CLEAN\CLEAN_00131.png | validation\CLEAN\CLEAN_00131.png | CLEAN | CLEAN | train | validation | no | 28 | pHash uzak / belirsiz |
| clean_00131.png | train\CLEAN\CLEAN_00131.png | test\CLEAN\CLEAN_00131.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00131.png | validation\CLEAN\CLEAN_00131.png | test\CLEAN\CLEAN_00131.png | CLEAN | CLEAN | validation | test | no | 24 | pHash uzak / belirsiz |
| clean_00132.png | train\CLEAN\CLEAN_00132.png | validation\CLEAN\CLEAN_00132.png | CLEAN | CLEAN | train | validation | no | 10 | pHash uzak / belirsiz |
| clean_00132.png | train\CLEAN\CLEAN_00132.png | test\CLEAN\CLEAN_00132.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00132.png | validation\CLEAN\CLEAN_00132.png | test\CLEAN\CLEAN_00132.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00133.png | train\CLEAN\CLEAN_00133.png | validation\CLEAN\CLEAN_00133.png | CLEAN | CLEAN | train | validation | no | 34 | pHash uzak / belirsiz |
| clean_00133.png | train\CLEAN\CLEAN_00133.png | test\CLEAN\CLEAN_00133.png | CLEAN | CLEAN | train | test | no | 36 | pHash uzak / belirsiz |
| clean_00133.png | validation\CLEAN\CLEAN_00133.png | test\CLEAN\CLEAN_00133.png | CLEAN | CLEAN | validation | test | no | 28 | pHash uzak / belirsiz |
| clean_00134.png | train\CLEAN\CLEAN_00134.png | validation\CLEAN\CLEAN_00134.png | CLEAN | CLEAN | train | validation | no | 16 | pHash uzak / belirsiz |
| clean_00134.png | train\CLEAN\CLEAN_00134.png | test\CLEAN\CLEAN_00134.png | CLEAN | CLEAN | train | test | no | 14 | pHash uzak / belirsiz |
| clean_00134.png | validation\CLEAN\CLEAN_00134.png | test\CLEAN\CLEAN_00134.png | CLEAN | CLEAN | validation | test | no | 8 | pHash uzak / belirsiz |
| clean_00135.png | train\CLEAN\CLEAN_00135.png | validation\CLEAN\CLEAN_00135.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00135.png | train\CLEAN\CLEAN_00135.png | test\CLEAN\CLEAN_00135.png | CLEAN | CLEAN | train | test | no | 26 | pHash uzak / belirsiz |
| clean_00135.png | validation\CLEAN\CLEAN_00135.png | test\CLEAN\CLEAN_00135.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00136.png | train\CLEAN\CLEAN_00136.png | validation\CLEAN\CLEAN_00136.png | CLEAN | CLEAN | train | validation | no | 14 | pHash uzak / belirsiz |
| clean_00136.png | train\CLEAN\CLEAN_00136.png | test\CLEAN\CLEAN_00136.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00136.png | validation\CLEAN\CLEAN_00136.png | test\CLEAN\CLEAN_00136.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00137.png | train\CLEAN\CLEAN_00137.png | validation\CLEAN\CLEAN_00137.png | CLEAN | CLEAN | train | validation | no | 8 | pHash uzak / belirsiz |
| clean_00137.png | train\CLEAN\CLEAN_00137.png | test\CLEAN\CLEAN_00137.png | CLEAN | CLEAN | train | test | no | 34 | pHash uzak / belirsiz |
| clean_00137.png | validation\CLEAN\CLEAN_00137.png | test\CLEAN\CLEAN_00137.png | CLEAN | CLEAN | validation | test | no | 34 | pHash uzak / belirsiz |
| clean_00138.png | train\CLEAN\CLEAN_00138.png | validation\CLEAN\CLEAN_00138.png | CLEAN | CLEAN | train | validation | no | 30 | pHash uzak / belirsiz |
| clean_00138.png | train\CLEAN\CLEAN_00138.png | test\CLEAN\CLEAN_00138.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00138.png | validation\CLEAN\CLEAN_00138.png | test\CLEAN\CLEAN_00138.png | CLEAN | CLEAN | validation | test | no | 26 | pHash uzak / belirsiz |
| clean_00139.png | train\CLEAN\CLEAN_00139.png | validation\CLEAN\CLEAN_00139.png | CLEAN | CLEAN | train | validation | no | 18 | pHash uzak / belirsiz |
| clean_00139.png | train\CLEAN\CLEAN_00139.png | test\CLEAN\CLEAN_00139.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00139.png | validation\CLEAN\CLEAN_00139.png | test\CLEAN\CLEAN_00139.png | CLEAN | CLEAN | validation | test | no | 32 | pHash uzak / belirsiz |
| clean_00140.png | train\CLEAN\CLEAN_00140.png | validation\CLEAN\CLEAN_00140.png | CLEAN | CLEAN | train | validation | no | 22 | pHash uzak / belirsiz |
| clean_00140.png | train\CLEAN\CLEAN_00140.png | test\CLEAN\CLEAN_00140.png | CLEAN | CLEAN | train | test | no | 30 | pHash uzak / belirsiz |
| clean_00140.png | validation\CLEAN\CLEAN_00140.png | test\CLEAN\CLEAN_00140.png | CLEAN | CLEAN | validation | test | no | 36 | pHash uzak / belirsiz |
| clean_00141.png | train\CLEAN\CLEAN_00141.png | validation\CLEAN\CLEAN_00141.png | CLEAN | CLEAN | train | validation | no | 18 | pHash uzak / belirsiz |
| clean_00141.png | train\CLEAN\CLEAN_00141.png | test\CLEAN\CLEAN_00141.png | CLEAN | CLEAN | train | test | no | 20 | pHash uzak / belirsiz |
| clean_00141.png | validation\CLEAN\CLEAN_00141.png | test\CLEAN\CLEAN_00141.png | CLEAN | CLEAN | validation | test | no | 10 | pHash uzak / belirsiz |
| clean_00142.png | train\CLEAN\CLEAN_00142.png | validation\CLEAN\CLEAN_00142.png | CLEAN | CLEAN | train | validation | no | 16 | pHash uzak / belirsiz |
| clean_00142.png | train\CLEAN\CLEAN_00142.png | test\CLEAN\CLEAN_00142.png | CLEAN | CLEAN | train | test | no | 38 | pHash uzak / belirsiz |
| clean_00142.png | validation\CLEAN\CLEAN_00142.png | test\CLEAN\CLEAN_00142.png | CLEAN | CLEAN | validation | test | no | 34 | pHash uzak / belirsiz |
| clean_00143.png | train\CLEAN\CLEAN_00143.png | validation\CLEAN\CLEAN_00143.png | CLEAN | CLEAN | train | validation | no | 8 | pHash uzak / belirsiz |
| clean_00143.png | train\CLEAN\CLEAN_00143.png | test\CLEAN\CLEAN_00143.png | CLEAN | CLEAN | train | test | no | 10 | pHash uzak / belirsiz |
| clean_00143.png | validation\CLEAN\CLEAN_00143.png | test\CLEAN\CLEAN_00143.png | CLEAN | CLEAN | validation | test | no | 12 | pHash uzak / belirsiz |
| clean_00144.png | train\CLEAN\CLEAN_00144.png | validation\CLEAN\CLEAN_00144.png | CLEAN | CLEAN | train | validation | no | 8 | pHash uzak / belirsiz |
| clean_00144.png | train\CLEAN\CLEAN_00144.png | test\CLEAN\CLEAN_00144.png | CLEAN | CLEAN | train | test | no | 10 | pHash uzak / belirsiz |
| clean_00144.png | validation\CLEAN\CLEAN_00144.png | test\CLEAN\CLEAN_00144.png | CLEAN | CLEAN | validation | test | no | 6 | pHash yakın, aday |
| full-color_0001.png | train\BPCS\full-color_0001.png | test\LSB\full-color_0001.png | BPCS | LSB | train | test | no | 0 | pHash yakın, aday |
| full-color_0006.png | train\LSB\full-color_0006.png | test\BPCS\full-color_0006.png | LSB | BPCS | train | test | no | 0 | pHash yakın, aday |
| full-color_0007.png | train\LSB\full-color_0007.png | test\BPCS\full-color_0007.png | LSB | BPCS | train | test | no | 0 | pHash yakın, aday |
| full-color_0008.png | train\LSB\full-color_0008.png | train\BPCS\full-color_0008.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0009.png | test\LSB\full-color_0009.png | test\BPCS\full-color_0009.png | LSB | BPCS | test | test | no | 2 | pHash yakın, aday |
| full-color_0010.png | train\BPCS\full-color_0010.png | validation\LSB\full-color_0010.png | BPCS | LSB | train | validation | no | 0 | pHash yakın, aday |
| full-color_0011.png | train\LSB\full-color_0011.png | validation\BPCS\full-color_0011.png | LSB | BPCS | train | validation | no | 2 | pHash yakın, aday |
| full-color_0012.png | train\LSB\full-color_0012.png | train\BPCS\full-color_0012.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0013.png | train\LSB\full-color_0013.png | validation\BPCS\full-color_0013.png | LSB | BPCS | train | validation | no | 0 | pHash yakın, aday |
| full-color_0014.png | test\LSB\full-color_0014.png | test\BPCS\full-color_0014.png | LSB | BPCS | test | test | no | 0 | pHash yakın, aday |
| full-color_0015.png | train\LSB\full-color_0015.png | train\BPCS\full-color_0015.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0016.png | train\LSB\full-color_0016.png | train\BPCS\full-color_0016.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0017.png | train\LSB\full-color_0017.png | train\BPCS\full-color_0017.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0018.png | train\LSB\full-color_0018.png | test\BPCS\full-color_0018.png | LSB | BPCS | train | test | no | 0 | pHash yakın, aday |
| full-color_0019.png | train\LSB\full-color_0019.png | train\BPCS\full-color_0019.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0020.png | train\LSB\full-color_0020.png | train\BPCS\full-color_0020.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0021.png | train\BPCS\full-color_0021.png | validation\LSB\full-color_0021.png | BPCS | LSB | train | validation | no | 0 | pHash yakın, aday |
| full-color_0022.png | train\LSB\full-color_0022.png | train\BPCS\full-color_0022.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0023.png | train\BPCS\full-color_0023.png | validation\LSB\full-color_0023.png | BPCS | LSB | train | validation | no | 0 | pHash yakın, aday |
| full-color_0024.png | train\LSB\full-color_0024.png | train\BPCS\full-color_0024.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0025.png | train\LSB\full-color_0025.png | train\BPCS\full-color_0025.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0026.png | train\LSB\full-color_0026.png | train\BPCS\full-color_0026.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0027.png | train\LSB\full-color_0027.png | train\BPCS\full-color_0027.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0028.png | train\LSB\full-color_0028.png | train\BPCS\full-color_0028.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0029.png | train\LSB\full-color_0029.png | train\BPCS\full-color_0029.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0030.png | train\LSB\full-color_0030.png | test\BPCS\full-color_0030.png | LSB | BPCS | train | test | no | 0 | pHash yakın, aday |
| full-color_0031.png | train\LSB\full-color_0031.png | validation\BPCS\full-color_0031.png | LSB | BPCS | train | validation | no | 0 | pHash yakın, aday |
| full-color_0032.png | train\LSB\full-color_0032.png | validation\BPCS\full-color_0032.png | LSB | BPCS | train | validation | no | 2 | pHash yakın, aday |
| full-color_0033.png | train\LSB\full-color_0033.png | train\BPCS\full-color_0033.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0034.png | train\LSB\full-color_0034.png | validation\BPCS\full-color_0034.png | LSB | BPCS | train | validation | no | 0 | pHash yakın, aday |
| full-color_0035.png | validation\LSB\full-color_0035.png | validation\BPCS\full-color_0035.png | LSB | BPCS | validation | validation | no | 0 | pHash yakın, aday |
| full-color_0036.png | train\BPCS\full-color_0036.png | test\LSB\full-color_0036.png | BPCS | LSB | train | test | no | 2 | pHash yakın, aday |
| full-color_0037.png | validation\LSB\full-color_0037.png | validation\BPCS\full-color_0037.png | LSB | BPCS | validation | validation | no | 0 | pHash yakın, aday |
| full-color_0038.png | train\BPCS\full-color_0038.png | test\LSB\full-color_0038.png | BPCS | LSB | train | test | no | 0 | pHash yakın, aday |
| full-color_0039.png | train\LSB\full-color_0039.png | train\BPCS\full-color_0039.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0040.png | train\BPCS\full-color_0040.png | validation\LSB\full-color_0040.png | BPCS | LSB | train | validation | no | 2 | pHash yakın, aday |
| full-color_0041.png | train\LSB\full-color_0041.png | train\BPCS\full-color_0041.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0042.png | train\LSB\full-color_0042.png | validation\BPCS\full-color_0042.png | LSB | BPCS | train | validation | no | 0 | pHash yakın, aday |
| full-color_0043.png | train\BPCS\full-color_0043.png | validation\LSB\full-color_0043.png | BPCS | LSB | train | validation | no | 2 | pHash yakın, aday |
| full-color_0044.png | train\BPCS\full-color_0044.png | test\LSB\full-color_0044.png | BPCS | LSB | train | test | no | 0 | pHash yakın, aday |
| full-color_0096.png | train\LSB\full-color_0096.png | train\BPCS\full-color_0096.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0097.png | train\LSB\full-color_0097.png | train\BPCS\full-color_0097.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0098.png | train\BPCS\full-color_0098.png | test\LSB\full-color_0098.png | BPCS | LSB | train | test | no | 2 | pHash yakın, aday |
| full-color_0099.png | train\LSB\full-color_0099.png | test\BPCS\full-color_0099.png | LSB | BPCS | train | test | no | 2 | pHash yakın, aday |
| full-color_0100.png | train\BPCS\full-color_0100.png | validation\LSB\full-color_0100.png | BPCS | LSB | train | validation | no | 2 | pHash yakın, aday |
| full-color_0101.png | train\LSB\full-color_0101.png | train\BPCS\full-color_0101.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0102.png | train\LSB\full-color_0102.png | train\BPCS\full-color_0102.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0103.png | train\LSB\full-color_0103.png | train\BPCS\full-color_0103.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0104.png | train\LSB\full-color_0104.png | train\BPCS\full-color_0104.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0105.png | validation\LSB\full-color_0105.png | validation\BPCS\full-color_0105.png | LSB | BPCS | validation | validation | no | 0 | pHash yakın, aday |
| full-color_0106.png | train\LSB\full-color_0106.png | train\BPCS\full-color_0106.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0107.png | train\LSB\full-color_0107.png | test\BPCS\full-color_0107.png | LSB | BPCS | train | test | no | 0 | pHash yakın, aday |
| full-color_0108.png | train\LSB\full-color_0108.png | train\BPCS\full-color_0108.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0109.png | train\LSB\full-color_0109.png | validation\BPCS\full-color_0109.png | LSB | BPCS | train | validation | no | 0 | pHash yakın, aday |
| full-color_0110.png | train\BPCS\full-color_0110.png | test\LSB\full-color_0110.png | BPCS | LSB | train | test | no | 2 | pHash yakın, aday |
| full-color_0111.png | train\BPCS\full-color_0111.png | validation\LSB\full-color_0111.png | BPCS | LSB | train | validation | no | 4 | pHash yakın, aday |
| full-color_0112.png | train\LSB\full-color_0112.png | train\BPCS\full-color_0112.png | LSB | BPCS | train | train | no | 4 | pHash yakın, aday |
| full-color_0113.png | train\LSB\full-color_0113.png | validation\BPCS\full-color_0113.png | LSB | BPCS | train | validation | no | 4 | pHash yakın, aday |
| full-color_0114.png | train\BPCS\full-color_0114.png | validation\LSB\full-color_0114.png | BPCS | LSB | train | validation | no | 0 | pHash yakın, aday |
| full-color_0115.png | train\LSB\full-color_0115.png | train\BPCS\full-color_0115.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0116.png | train\LSB\full-color_0116.png | train\BPCS\full-color_0116.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0117.png | train\LSB\full-color_0117.png | train\BPCS\full-color_0117.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0118.png | train\LSB\full-color_0118.png | train\BPCS\full-color_0118.png | LSB | BPCS | train | train | no | 4 | pHash yakın, aday |
| full-color_0119.png | train\LSB\full-color_0119.png | train\BPCS\full-color_0119.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0120.png | train\BPCS\full-color_0120.png | validation\LSB\full-color_0120.png | BPCS | LSB | train | validation | no | 4 | pHash yakın, aday |
| full-color_0121.png | train\BPCS\full-color_0121.png | test\LSB\full-color_0121.png | BPCS | LSB | train | test | no | 2 | pHash yakın, aday |
| full-color_0122.png | train\LSB\full-color_0122.png | train\BPCS\full-color_0122.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0123.png | train\LSB\full-color_0123.png | test\BPCS\full-color_0123.png | LSB | BPCS | train | test | no | 0 | pHash yakın, aday |
| full-color_0124.png | train\LSB\full-color_0124.png | validation\BPCS\full-color_0124.png | LSB | BPCS | train | validation | no | 2 | pHash yakın, aday |
| full-color_0125.png | train\LSB\full-color_0125.png | train\BPCS\full-color_0125.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0126.png | train\LSB\full-color_0126.png | train\BPCS\full-color_0126.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0127.png | train\BPCS\full-color_0127.png | validation\LSB\full-color_0127.png | BPCS | LSB | train | validation | no | 2 | pHash yakın, aday |
| full-color_0128.png | validation\LSB\full-color_0128.png | validation\BPCS\full-color_0128.png | LSB | BPCS | validation | validation | no | 0 | pHash yakın, aday |
| full-color_0129.png | train\LSB\full-color_0129.png | train\BPCS\full-color_0129.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0130.png | train\BPCS\full-color_0130.png | validation\LSB\full-color_0130.png | BPCS | LSB | train | validation | no | 2 | pHash yakın, aday |
| full-color_0131.png | train\LSB\full-color_0131.png | validation\BPCS\full-color_0131.png | LSB | BPCS | train | validation | no | 2 | pHash yakın, aday |
| full-color_0132.png | train\LSB\full-color_0132.png | test\BPCS\full-color_0132.png | LSB | BPCS | train | test | no | 4 | pHash yakın, aday |
| full-color_0133.png | train\LSB\full-color_0133.png | train\BPCS\full-color_0133.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0134.png | validation\BPCS\full-color_0134.png | test\LSB\full-color_0134.png | BPCS | LSB | validation | test | no | 2 | pHash yakın, aday |
| full-color_0135.png | train\LSB\full-color_0135.png | train\BPCS\full-color_0135.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0136.png | train\LSB\full-color_0136.png | train\BPCS\full-color_0136.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0137.png | train\LSB\full-color_0137.png | train\BPCS\full-color_0137.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0138.png | train\BPCS\full-color_0138.png | validation\LSB\full-color_0138.png | BPCS | LSB | train | validation | no | 2 | pHash yakın, aday |
| full-color_0139.png | train\LSB\full-color_0139.png | train\BPCS\full-color_0139.png | LSB | BPCS | train | train | no | 0 | pHash yakın, aday |
| full-color_0140.png | validation\BPCS\full-color_0140.png | test\LSB\full-color_0140.png | BPCS | LSB | validation | test | no | 4 | pHash yakın, aday |
| full-color_0141.png | train\BPCS\full-color_0141.png | test\LSB\full-color_0141.png | BPCS | LSB | train | test | no | 2 | pHash yakın, aday |
| full-color_0142.png | train\LSB\full-color_0142.png | train\BPCS\full-color_0142.png | LSB | BPCS | train | train | no | 2 | pHash yakın, aday |
| full-color_0143.png | train\LSB\full-color_0143.png | test\BPCS\full-color_0143.png | LSB | BPCS | train | test | no | 2 | pHash yakın, aday |
| full-color_0144.png | train\BPCS\full-color_0144.png | validation\LSB\full-color_0144.png | BPCS | LSB | train | validation | no | 2 | pHash yakın, aday |
| full-color_0145.png | train\BPCS\full-color_0145.png | test\LSB\full-color_0145.png | BPCS | LSB | train | test | no | 2 | pHash yakın, aday |
| gray_9778.png | train\PVD\gray_9778.png | train\BPCS\gray_9778.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9779.png | train\BPCS\gray_9779.png | test\PVD\gray_9779.png | BPCS | PVD | train | test | no | 4 | pHash yakın, aday |
| gray_9780.png | train\PVD\gray_9780.png | test\BPCS\gray_9780.png | PVD | BPCS | train | test | no | 6 | pHash yakın, aday |
| gray_9781.png | train\BPCS\gray_9781.png | validation\PVD\gray_9781.png | BPCS | PVD | train | validation | no | 2 | pHash yakın, aday |
| gray_9782.png | train\BPCS\gray_9782.png | test\PVD\gray_9782.png | BPCS | PVD | train | test | no | 4 | pHash yakın, aday |
| gray_9783.png | train\PVD\gray_9783.png | train\BPCS\gray_9783.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9784.png | train\PVD\gray_9784.png | train\BPCS\gray_9784.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9785.png | train\PVD\gray_9785.png | test\BPCS\gray_9785.png | PVD | BPCS | train | test | no | 4 | pHash yakın, aday |
| gray_9786.png | train\PVD\gray_9786.png | train\BPCS\gray_9786.png | PVD | BPCS | train | train | no | 8 | pHash uzak / belirsiz |
| gray_9787.png | train\BPCS\gray_9787.png | test\PVD\gray_9787.png | BPCS | PVD | train | test | no | 2 | pHash yakın, aday |
| gray_9788.png | train\PVD\gray_9788.png | train\BPCS\gray_9788.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9789.png | train\BPCS\gray_9789.png | validation\PVD\gray_9789.png | BPCS | PVD | train | validation | no | 2 | pHash yakın, aday |
| gray_9790.png | train\PVD\gray_9790.png | train\BPCS\gray_9790.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9791.png | validation\BPCS\gray_9791.png | test\PVD\gray_9791.png | BPCS | PVD | validation | test | no | 2 | pHash yakın, aday |
| gray_9792.png | train\PVD\gray_9792.png | test\BPCS\gray_9792.png | PVD | BPCS | train | test | no | 4 | pHash yakın, aday |
| gray_9793.png | train\PVD\gray_9793.png | train\BPCS\gray_9793.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9794.png | train\PVD\gray_9794.png | train\BPCS\gray_9794.png | PVD | BPCS | train | train | no | 6 | pHash yakın, aday |
| gray_9795.png | train\BPCS\gray_9795.png | test\PVD\gray_9795.png | BPCS | PVD | train | test | no | 4 | pHash yakın, aday |
| gray_9796.png | train\PVD\gray_9796.png | train\BPCS\gray_9796.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9797.png | validation\BPCS\gray_9797.png | test\PVD\gray_9797.png | BPCS | PVD | validation | test | no | 2 | pHash yakın, aday |
| gray_9798.png | train\BPCS\gray_9798.png | test\PVD\gray_9798.png | BPCS | PVD | train | test | no | 2 | pHash yakın, aday |
| gray_9799.png | train\PVD\gray_9799.png | test\BPCS\gray_9799.png | PVD | BPCS | train | test | no | 0 | pHash yakın, aday |
| gray_9800.png | train\BPCS\gray_9800.png | validation\PVD\gray_9800.png | BPCS | PVD | train | validation | no | 4 | pHash yakın, aday |
| gray_9801.png | test\PVD\gray_9801.png | test\BPCS\gray_9801.png | PVD | BPCS | test | test | no | 2 | pHash yakın, aday |
| gray_9802.png | train\PVD\gray_9802.png | train\BPCS\gray_9802.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9803.png | train\PVD\gray_9803.png | train\BPCS\gray_9803.png | PVD | BPCS | train | train | no | 6 | pHash yakın, aday |
| gray_9804.png | train\PVD\gray_9804.png | train\BPCS\gray_9804.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9805.png | train\PVD\gray_9805.png | train\BPCS\gray_9805.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9806.png | train\PVD\gray_9806.png | test\BPCS\gray_9806.png | PVD | BPCS | train | test | no | 6 | pHash yakın, aday |
| gray_9807.png | train\BPCS\gray_9807.png | validation\PVD\gray_9807.png | BPCS | PVD | train | validation | no | 4 | pHash yakın, aday |
| gray_9808.png | train\PVD\gray_9808.png | train\BPCS\gray_9808.png | PVD | BPCS | train | train | no | 0 | pHash yakın, aday |
| gray_9809.png | train\PVD\gray_9809.png | test\BPCS\gray_9809.png | PVD | BPCS | train | test | no | 4 | pHash yakın, aday |
| gray_9810.png | train\PVD\gray_9810.png | train\BPCS\gray_9810.png | PVD | BPCS | train | train | no | 0 | pHash yakın, aday |
| gray_9811.png | train\PVD\gray_9811.png | train\BPCS\gray_9811.png | PVD | BPCS | train | train | no | 6 | pHash yakın, aday |
| gray_9812.png | train\PVD\gray_9812.png | train\BPCS\gray_9812.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9813.png | train\BPCS\gray_9813.png | test\PVD\gray_9813.png | BPCS | PVD | train | test | no | 6 | pHash yakın, aday |
| gray_9814.png | train\PVD\gray_9814.png | train\BPCS\gray_9814.png | PVD | BPCS | train | train | no | 6 | pHash yakın, aday |
| gray_9815.png | train\PVD\gray_9815.png | train\BPCS\gray_9815.png | PVD | BPCS | train | train | no | 6 | pHash yakın, aday |
| gray_9816.png | train\PVD\gray_9816.png | train\BPCS\gray_9816.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9817.png | train\PVD\gray_9817.png | train\BPCS\gray_9817.png | PVD | BPCS | train | train | no | 6 | pHash yakın, aday |
| gray_9818.png | train\BPCS\gray_9818.png | validation\PVD\gray_9818.png | BPCS | PVD | train | validation | no | 4 | pHash yakın, aday |
| gray_9819.png | train\BPCS\gray_9819.png | validation\PVD\gray_9819.png | BPCS | PVD | train | validation | no | 2 | pHash yakın, aday |
| gray_9820.png | validation\PVD\gray_9820.png | test\BPCS\gray_9820.png | PVD | BPCS | validation | test | no | 2 | pHash yakın, aday |
| gray_9821.png | test\PVD\gray_9821.png | test\BPCS\gray_9821.png | PVD | BPCS | test | test | no | 4 | pHash yakın, aday |
| gray_9822.png | train\PVD\gray_9822.png | train\BPCS\gray_9822.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9823.png | train\PVD\gray_9823.png | test\BPCS\gray_9823.png | PVD | BPCS | train | test | no | 2 | pHash yakın, aday |
| gray_9824.png | train\PVD\gray_9824.png | train\BPCS\gray_9824.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9825.png | train\PVD\gray_9825.png | test\BPCS\gray_9825.png | PVD | BPCS | train | test | no | 2 | pHash yakın, aday |
| gray_9826.png | train\PVD\gray_9826.png | validation\BPCS\gray_9826.png | PVD | BPCS | train | validation | no | 6 | pHash yakın, aday |
| gray_9827.png | train\BPCS\gray_9827.png | test\PVD\gray_9827.png | BPCS | PVD | train | test | no | 6 | pHash yakın, aday |
| gray_9828.png | train\PVD\gray_9828.png | train\BPCS\gray_9828.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9829.png | validation\PVD\gray_9829.png | validation\BPCS\gray_9829.png | PVD | BPCS | validation | validation | no | 4 | pHash yakın, aday |
| gray_9830.png | train\PVD\gray_9830.png | train\BPCS\gray_9830.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9831.png | train\PVD\gray_9831.png | test\BPCS\gray_9831.png | PVD | BPCS | train | test | no | 2 | pHash yakın, aday |
| gray_9832.png | train\PVD\gray_9832.png | test\BPCS\gray_9832.png | PVD | BPCS | train | test | no | 4 | pHash yakın, aday |
| gray_9833.png | train\PVD\gray_9833.png | train\BPCS\gray_9833.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9834.png | train\PVD\gray_9834.png | train\BPCS\gray_9834.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9835.png | train\PVD\gray_9835.png | train\BPCS\gray_9835.png | PVD | BPCS | train | train | no | 0 | pHash yakın, aday |
| gray_9836.png | train\PVD\gray_9836.png | train\BPCS\gray_9836.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9843.png | train\BPCS\gray_9843.png | test\PVD\gray_9843.png | BPCS | PVD | train | test | no | 4 | pHash yakın, aday |
| gray_9844.png | train\PVD\gray_9844.png | train\BPCS\gray_9844.png | PVD | BPCS | train | train | no | 0 | pHash yakın, aday |
| gray_9845.png | train\PVD\gray_9845.png | validation\BPCS\gray_9845.png | PVD | BPCS | train | validation | no | 2 | pHash yakın, aday |
| gray_9846.png | train\PVD\gray_9846.png | test\BPCS\gray_9846.png | PVD | BPCS | train | test | no | 0 | pHash yakın, aday |
| gray_9847.png | train\PVD\gray_9847.png | test\BPCS\gray_9847.png | PVD | BPCS | train | test | no | 4 | pHash yakın, aday |
| gray_9848.png | train\PVD\gray_9848.png | train\BPCS\gray_9848.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9849.png | train\BPCS\gray_9849.png | test\PVD\gray_9849.png | BPCS | PVD | train | test | no | 4 | pHash yakın, aday |
| gray_9850.png | train\PVD\gray_9850.png | validation\BPCS\gray_9850.png | PVD | BPCS | train | validation | no | 2 | pHash yakın, aday |
| gray_9851.png | train\BPCS\gray_9851.png | validation\PVD\gray_9851.png | BPCS | PVD | train | validation | no | 4 | pHash yakın, aday |
| gray_9852.png | train\PVD\gray_9852.png | train\BPCS\gray_9852.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9853.png | train\PVD\gray_9853.png | train\BPCS\gray_9853.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9854.png | validation\PVD\gray_9854.png | validation\BPCS\gray_9854.png | PVD | BPCS | validation | validation | no | 2 | pHash yakın, aday |
| gray_9855.png | train\PVD\gray_9855.png | train\BPCS\gray_9855.png | PVD | BPCS | train | train | no | 0 | pHash yakın, aday |
| gray_9856.png | train\PVD\gray_9856.png | train\BPCS\gray_9856.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9857.png | train\PVD\gray_9857.png | train\BPCS\gray_9857.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9858.png | train\PVD\gray_9858.png | train\BPCS\gray_9858.png | PVD | BPCS | train | train | no | 6 | pHash yakın, aday |
| gray_9859.png | train\BPCS\gray_9859.png | validation\PVD\gray_9859.png | BPCS | PVD | train | validation | no | 4 | pHash yakın, aday |
| gray_9860.png | train\PVD\gray_9860.png | validation\BPCS\gray_9860.png | PVD | BPCS | train | validation | no | 2 | pHash yakın, aday |
| gray_9861.png | train\PVD\gray_9861.png | train\BPCS\gray_9861.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9862.png | train\PVD\gray_9862.png | train\BPCS\gray_9862.png | PVD | BPCS | train | train | no | 6 | pHash yakın, aday |
| gray_9863.png | train\PVD\gray_9863.png | train\BPCS\gray_9863.png | PVD | BPCS | train | train | no | 0 | pHash yakın, aday |
| gray_9864.png | validation\PVD\gray_9864.png | test\BPCS\gray_9864.png | PVD | BPCS | validation | test | no | 2 | pHash yakın, aday |
| gray_9865.png | train\PVD\gray_9865.png | train\BPCS\gray_9865.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9866.png | train\BPCS\gray_9866.png | validation\PVD\gray_9866.png | BPCS | PVD | train | validation | no | 6 | pHash yakın, aday |
| gray_9867.png | train\BPCS\gray_9867.png | validation\PVD\gray_9867.png | BPCS | PVD | train | validation | no | 6 | pHash yakın, aday |
| gray_9868.png | train\PVD\gray_9868.png | train\BPCS\gray_9868.png | PVD | BPCS | train | train | no | 0 | pHash yakın, aday |
| gray_9869.png | train\BPCS\gray_9869.png | test\PVD\gray_9869.png | BPCS | PVD | train | test | no | 6 | pHash yakın, aday |
| gray_9870.png | train\PVD\gray_9870.png | test\BPCS\gray_9870.png | PVD | BPCS | train | test | no | 4 | pHash yakın, aday |
| gray_9871.png | train\PVD\gray_9871.png | validation\BPCS\gray_9871.png | PVD | BPCS | train | validation | no | 2 | pHash yakın, aday |
| gray_9872.png | train\PVD\gray_9872.png | train\BPCS\gray_9872.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9873.png | train\PVD\gray_9873.png | train\BPCS\gray_9873.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9874.png | train\BPCS\gray_9874.png | validation\PVD\gray_9874.png | BPCS | PVD | train | validation | no | 2 | pHash yakın, aday |
| gray_9875.png | train\PVD\gray_9875.png | train\BPCS\gray_9875.png | PVD | BPCS | train | train | no | 6 | pHash yakın, aday |
| gray_9876.png | train\BPCS\gray_9876.png | validation\PVD\gray_9876.png | BPCS | PVD | train | validation | no | 8 | pHash uzak / belirsiz |
| gray_9877.png | train\PVD\gray_9877.png | test\BPCS\gray_9877.png | PVD | BPCS | train | test | no | 4 | pHash yakın, aday |
| gray_9878.png | validation\PVD\gray_9878.png | test\BPCS\gray_9878.png | PVD | BPCS | validation | test | no | 2 | pHash yakın, aday |
| gray_9879.png | train\PVD\gray_9879.png | train\BPCS\gray_9879.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9880.png | train\PVD\gray_9880.png | train\BPCS\gray_9880.png | PVD | BPCS | train | train | no | 8 | pHash uzak / belirsiz |
| gray_9881.png | train\PVD\gray_9881.png | train\BPCS\gray_9881.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9882.png | train\PVD\gray_9882.png | test\BPCS\gray_9882.png | PVD | BPCS | train | test | no | 0 | pHash yakın, aday |
| gray_9883.png | train\PVD\gray_9883.png | validation\BPCS\gray_9883.png | PVD | BPCS | train | validation | no | 2 | pHash yakın, aday |
| gray_9884.png | train\PVD\gray_9884.png | validation\BPCS\gray_9884.png | PVD | BPCS | train | validation | no | 4 | pHash yakın, aday |
| gray_9885.png | train\BPCS\gray_9885.png | validation\PVD\gray_9885.png | BPCS | PVD | train | validation | no | 4 | pHash yakın, aday |
| gray_9886.png | train\PVD\gray_9886.png | train\BPCS\gray_9886.png | PVD | BPCS | train | train | no | 8 | pHash uzak / belirsiz |
| gray_9887.png | train\PVD\gray_9887.png | train\BPCS\gray_9887.png | PVD | BPCS | train | train | no | 10 | pHash uzak / belirsiz |
| gray_9888.png | train\PVD\gray_9888.png | train\BPCS\gray_9888.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9889.png | train\PVD\gray_9889.png | train\BPCS\gray_9889.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9890.png | train\PVD\gray_9890.png | test\BPCS\gray_9890.png | PVD | BPCS | train | test | no | 0 | pHash yakın, aday |
| gray_9891.png | train\PVD\gray_9891.png | train\BPCS\gray_9891.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9892.png | train\BPCS\gray_9892.png | test\PVD\gray_9892.png | BPCS | PVD | train | test | no | 0 | pHash yakın, aday |
| gray_9893.png | validation\PVD\gray_9893.png | test\BPCS\gray_9893.png | PVD | BPCS | validation | test | no | 2 | pHash yakın, aday |
| gray_9894.png | train\BPCS\gray_9894.png | test\PVD\gray_9894.png | BPCS | PVD | train | test | no | 2 | pHash yakın, aday |
| gray_9895.png | train\BPCS\gray_9895.png | test\PVD\gray_9895.png | BPCS | PVD | train | test | no | 0 | pHash yakın, aday |
| gray_9896.png | train\PVD\gray_9896.png | validation\BPCS\gray_9896.png | PVD | BPCS | train | validation | no | 0 | pHash yakın, aday |
| gray_9897.png | train\BPCS\gray_9897.png | validation\PVD\gray_9897.png | BPCS | PVD | train | validation | no | 4 | pHash yakın, aday |
| gray_9898.png | train\PVD\gray_9898.png | validation\BPCS\gray_9898.png | PVD | BPCS | train | validation | no | 4 | pHash yakın, aday |
| gray_9899.png | train\PVD\gray_9899.png | train\BPCS\gray_9899.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9900.png | train\PVD\gray_9900.png | train\BPCS\gray_9900.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9901.png | validation\PVD\gray_9901.png | test\BPCS\gray_9901.png | PVD | BPCS | validation | test | no | 2 | pHash yakın, aday |
| gray_9902.png | train\PVD\gray_9902.png | train\BPCS\gray_9902.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9903.png | train\PVD\gray_9903.png | validation\BPCS\gray_9903.png | PVD | BPCS | train | validation | no | 4 | pHash yakın, aday |
| gray_9904.png | train\PVD\gray_9904.png | train\BPCS\gray_9904.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9905.png | train\PVD\gray_9905.png | train\BPCS\gray_9905.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9906.png | train\PVD\gray_9906.png | train\BPCS\gray_9906.png | PVD | BPCS | train | train | no | 6 | pHash yakın, aday |
| gray_9907.png | train\PVD\gray_9907.png | train\BPCS\gray_9907.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9908.png | train\PVD\gray_9908.png | train\BPCS\gray_9908.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9909.png | train\BPCS\gray_9909.png | test\PVD\gray_9909.png | BPCS | PVD | train | test | no | 6 | pHash yakın, aday |
| gray_9910.png | train\PVD\gray_9910.png | train\BPCS\gray_9910.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9911.png | train\PVD\gray_9911.png | train\BPCS\gray_9911.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9912.png | train\PVD\gray_9912.png | train\BPCS\gray_9912.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9913.png | validation\BPCS\gray_9913.png | test\PVD\gray_9913.png | BPCS | PVD | validation | test | no | 0 | pHash yakın, aday |
| gray_9914.png | train\PVD\gray_9914.png | train\BPCS\gray_9914.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9915.png | train\PVD\gray_9915.png | train\BPCS\gray_9915.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9916.png | train\PVD\gray_9916.png | train\BPCS\gray_9916.png | PVD | BPCS | train | train | no | 0 | pHash yakın, aday |
| gray_9917.png | train\BPCS\gray_9917.png | validation\PVD\gray_9917.png | BPCS | PVD | train | validation | no | 4 | pHash yakın, aday |
| gray_9918.png | train\PVD\gray_9918.png | train\BPCS\gray_9918.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9919.png | train\PVD\gray_9919.png | train\BPCS\gray_9919.png | PVD | BPCS | train | train | no | 0 | pHash yakın, aday |
| gray_9920.png | validation\PVD\gray_9920.png | test\BPCS\gray_9920.png | PVD | BPCS | validation | test | no | 2 | pHash yakın, aday |
| gray_9921.png | train\PVD\gray_9921.png | train\BPCS\gray_9921.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9922.png | train\PVD\gray_9922.png | test\BPCS\gray_9922.png | PVD | BPCS | train | test | no | 4 | pHash yakın, aday |
| gray_9923.png | train\PVD\gray_9923.png | validation\BPCS\gray_9923.png | PVD | BPCS | train | validation | no | 2 | pHash yakın, aday |
| gray_9924.png | train\PVD\gray_9924.png | train\BPCS\gray_9924.png | PVD | BPCS | train | train | no | 6 | pHash yakın, aday |
| gray_9925.png | train\PVD\gray_9925.png | train\BPCS\gray_9925.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9926.png | train\PVD\gray_9926.png | test\BPCS\gray_9926.png | PVD | BPCS | train | test | no | 6 | pHash yakın, aday |
| gray_9927.png | train\BPCS\gray_9927.png | validation\PVD\gray_9927.png | BPCS | PVD | train | validation | no | 4 | pHash yakın, aday |
| gray_9928.png | train\PVD\gray_9928.png | train\BPCS\gray_9928.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9929.png | train\PVD\gray_9929.png | train\BPCS\gray_9929.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9930.png | train\PVD\gray_9930.png | validation\BPCS\gray_9930.png | PVD | BPCS | train | validation | no | 2 | pHash yakın, aday |
| gray_9931.png | train\PVD\gray_9931.png | train\BPCS\gray_9931.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9932.png | train\PVD\gray_9932.png | train\BPCS\gray_9932.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9933.png | train\PVD\gray_9933.png | train\BPCS\gray_9933.png | PVD | BPCS | train | train | no | 6 | pHash yakın, aday |
| gray_9934.png | train\PVD\gray_9934.png | validation\BPCS\gray_9934.png | PVD | BPCS | train | validation | no | 8 | pHash uzak / belirsiz |
| gray_9935.png | train\PVD\gray_9935.png | validation\BPCS\gray_9935.png | PVD | BPCS | train | validation | no | 2 | pHash yakın, aday |
| gray_9936.png | train\PVD\gray_9936.png | test\BPCS\gray_9936.png | PVD | BPCS | train | test | no | 0 | pHash yakın, aday |
| gray_9937.png | train\PVD\gray_9937.png | train\BPCS\gray_9937.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9938.png | train\PVD\gray_9938.png | validation\BPCS\gray_9938.png | PVD | BPCS | train | validation | no | 4 | pHash yakın, aday |
| gray_9939.png | train\PVD\gray_9939.png | train\BPCS\gray_9939.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9940.png | train\PVD\gray_9940.png | train\BPCS\gray_9940.png | PVD | BPCS | train | train | no | 0 | pHash yakın, aday |
| gray_9941.png | train\BPCS\gray_9941.png | validation\PVD\gray_9941.png | BPCS | PVD | train | validation | no | 0 | pHash yakın, aday |
| gray_9942.png | train\PVD\gray_9942.png | train\BPCS\gray_9942.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9943.png | train\PVD\gray_9943.png | validation\BPCS\gray_9943.png | PVD | BPCS | train | validation | no | 4 | pHash yakın, aday |
| gray_9944.png | train\PVD\gray_9944.png | train\BPCS\gray_9944.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9945.png | train\PVD\gray_9945.png | validation\BPCS\gray_9945.png | PVD | BPCS | train | validation | no | 6 | pHash yakın, aday |
| gray_9946.png | train\BPCS\gray_9946.png | test\PVD\gray_9946.png | BPCS | PVD | train | test | no | 6 | pHash yakın, aday |
| gray_9947.png | train\BPCS\gray_9947.png | test\PVD\gray_9947.png | BPCS | PVD | train | test | no | 6 | pHash yakın, aday |
| gray_9948.png | train\PVD\gray_9948.png | train\BPCS\gray_9948.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9949.png | train\BPCS\gray_9949.png | test\PVD\gray_9949.png | BPCS | PVD | train | test | no | 4 | pHash yakın, aday |
| gray_9950.png | train\PVD\gray_9950.png | train\BPCS\gray_9950.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9951.png | validation\BPCS\gray_9951.png | test\PVD\gray_9951.png | BPCS | PVD | validation | test | no | 4 | pHash yakın, aday |
| gray_9952.png | train\BPCS\gray_9952.png | validation\PVD\gray_9952.png | BPCS | PVD | train | validation | no | 2 | pHash yakın, aday |
| gray_9953.png | train\PVD\gray_9953.png | train\BPCS\gray_9953.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9954.png | train\PVD\gray_9954.png | test\BPCS\gray_9954.png | PVD | BPCS | train | test | no | 0 | pHash yakın, aday |
| gray_9955.png | test\PVD\gray_9955.png | test\BPCS\gray_9955.png | PVD | BPCS | test | test | no | 4 | pHash yakın, aday |
| gray_9956.png | train\PVD\gray_9956.png | train\BPCS\gray_9956.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9957.png | train\PVD\gray_9957.png | validation\BPCS\gray_9957.png | PVD | BPCS | train | validation | no | 2 | pHash yakın, aday |
| gray_9958.png | train\BPCS\gray_9958.png | validation\PVD\gray_9958.png | BPCS | PVD | train | validation | no | 0 | pHash yakın, aday |
| gray_9959.png | train\BPCS\gray_9959.png | validation\PVD\gray_9959.png | BPCS | PVD | train | validation | no | 0 | pHash yakın, aday |
| gray_9960.png | train\PVD\gray_9960.png | train\BPCS\gray_9960.png | PVD | BPCS | train | train | no | 0 | pHash yakın, aday |
| gray_9961.png | train\PVD\gray_9961.png | test\BPCS\gray_9961.png | PVD | BPCS | train | test | no | 6 | pHash yakın, aday |
| gray_9962.png | train\PVD\gray_9962.png | train\BPCS\gray_9962.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9963.png | train\PVD\gray_9963.png | train\BPCS\gray_9963.png | PVD | BPCS | train | train | no | 8 | pHash uzak / belirsiz |
| gray_9964.png | train\PVD\gray_9964.png | train\BPCS\gray_9964.png | PVD | BPCS | train | train | no | 6 | pHash yakın, aday |
| gray_9965.png | validation\PVD\gray_9965.png | test\BPCS\gray_9965.png | PVD | BPCS | validation | test | no | 4 | pHash yakın, aday |
| gray_9966.png | train\PVD\gray_9966.png | validation\BPCS\gray_9966.png | PVD | BPCS | train | validation | no | 10 | pHash uzak / belirsiz |
| gray_9967.png | train\PVD\gray_9967.png | test\BPCS\gray_9967.png | PVD | BPCS | train | test | no | 4 | pHash yakın, aday |
| gray_9968.png | train\PVD\gray_9968.png | train\BPCS\gray_9968.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9969.png | train\PVD\gray_9969.png | train\BPCS\gray_9969.png | PVD | BPCS | train | train | no | 6 | pHash yakın, aday |
| gray_9970.png | train\BPCS\gray_9970.png | validation\PVD\gray_9970.png | BPCS | PVD | train | validation | no | 4 | pHash yakın, aday |
| gray_9971.png | train\PVD\gray_9971.png | train\BPCS\gray_9971.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9972.png | train\PVD\gray_9972.png | validation\BPCS\gray_9972.png | PVD | BPCS | train | validation | no | 2 | pHash yakın, aday |
| gray_9973.png | train\BPCS\gray_9973.png | test\PVD\gray_9973.png | BPCS | PVD | train | test | no | 0 | pHash yakın, aday |
| gray_9974.png | train\BPCS\gray_9974.png | validation\PVD\gray_9974.png | BPCS | PVD | train | validation | no | 2 | pHash yakın, aday |
| gray_9975.png | train\PVD\gray_9975.png | train\BPCS\gray_9975.png | PVD | BPCS | train | train | no | 0 | pHash yakın, aday |
| gray_9976.png | train\PVD\gray_9976.png | test\BPCS\gray_9976.png | PVD | BPCS | train | test | no | 6 | pHash yakın, aday |
| gray_9977.png | train\BPCS\gray_9977.png | validation\PVD\gray_9977.png | BPCS | PVD | train | validation | no | 4 | pHash yakın, aday |
| gray_9978.png | train\PVD\gray_9978.png | test\BPCS\gray_9978.png | PVD | BPCS | train | test | no | 4 | pHash yakın, aday |
| gray_9979.png | validation\BPCS\gray_9979.png | test\PVD\gray_9979.png | BPCS | PVD | validation | test | no | 6 | pHash yakın, aday |
| gray_9980.png | train\BPCS\gray_9980.png | validation\PVD\gray_9980.png | BPCS | PVD | train | validation | no | 4 | pHash yakın, aday |
| gray_9981.png | train\PVD\gray_9981.png | validation\BPCS\gray_9981.png | PVD | BPCS | train | validation | no | 2 | pHash yakın, aday |
| gray_9982.png | train\BPCS\gray_9982.png | validation\PVD\gray_9982.png | BPCS | PVD | train | validation | no | 4 | pHash yakın, aday |
| gray_9983.png | train\PVD\gray_9983.png | train\BPCS\gray_9983.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9984.png | validation\BPCS\gray_9984.png | test\PVD\gray_9984.png | BPCS | PVD | validation | test | no | 0 | pHash yakın, aday |
| gray_9985.png | train\PVD\gray_9985.png | test\BPCS\gray_9985.png | PVD | BPCS | train | test | no | 4 | pHash yakın, aday |
| gray_9986.png | test\PVD\gray_9986.png | test\BPCS\gray_9986.png | PVD | BPCS | test | test | no | 4 | pHash yakın, aday |
| gray_9987.png | train\PVD\gray_9987.png | train\BPCS\gray_9987.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| gray_9988.png | train\BPCS\gray_9988.png | test\PVD\gray_9988.png | BPCS | PVD | train | test | no | 2 | pHash yakın, aday |
| gray_9989.png | train\PVD\gray_9989.png | train\BPCS\gray_9989.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9990.png | train\BPCS\gray_9990.png | validation\PVD\gray_9990.png | BPCS | PVD | train | validation | no | 0 | pHash yakın, aday |
| gray_9991.png | train\PVD\gray_9991.png | train\BPCS\gray_9991.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9992.png | train\PVD\gray_9992.png | train\BPCS\gray_9992.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9993.png | train\PVD\gray_9993.png | train\BPCS\gray_9993.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9994.png | train\PVD\gray_9994.png | validation\BPCS\gray_9994.png | PVD | BPCS | train | validation | no | 4 | pHash yakın, aday |
| gray_9995.png | train\PVD\gray_9995.png | train\BPCS\gray_9995.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| gray_9996.png | train\BPCS\gray_9996.png | test\PVD\gray_9996.png | BPCS | PVD | train | test | no | 2 | pHash yakın, aday |
| gray_9997.png | train\BPCS\gray_9997.png | validation\PVD\gray_9997.png | BPCS | PVD | train | validation | no | 2 | pHash yakın, aday |
| gray_9998.png | train\PVD\gray_9998.png | validation\BPCS\gray_9998.png | PVD | BPCS | train | validation | no | 0 | pHash yakın, aday |
| gray_9999.png | train\PVD\gray_9999.png | train\BPCS\gray_9999.png | PVD | BPCS | train | train | no | 6 | pHash yakın, aday |
| pokemon_55.png | train\PVD\pokemon_55.png | train\BPCS\pokemon_55.png | PVD | BPCS | train | train | no | 8 | pHash uzak / belirsiz |
| pokemon_56.png | test\PVD\pokemon_56.png | test\BPCS\pokemon_56.png | PVD | BPCS | test | test | no | 2 | pHash yakın, aday |
| pokemon_57.png | train\PVD\pokemon_57.png | validation\BPCS\pokemon_57.png | PVD | BPCS | train | validation | no | 2 | pHash yakın, aday |
| pokemon_58.png | train\BPCS\pokemon_58.png | test\PVD\pokemon_58.png | BPCS | PVD | train | test | no | 6 | pHash yakın, aday |
| pokemon_59.png | train\PVD\pokemon_59.png | train\BPCS\pokemon_59.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| pokemon_6-mega-x.png | train\PVD\pokemon_6-mega-x.png | train\BPCS\pokemon_6-mega-x.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| pokemon_6-mega-y.png | train\PVD\pokemon_6-mega-y.png | train\BPCS\pokemon_6-mega-y.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| pokemon_6.png | train\BPCS\pokemon_6.png | validation\PVD\pokemon_6.png | BPCS | PVD | train | validation | no | 4 | pHash yakın, aday |
| pokemon_60.png | train\PVD\pokemon_60.png | validation\BPCS\pokemon_60.png | PVD | BPCS | train | validation | no | 2 | pHash yakın, aday |
| pokemon_61.png | train\PVD\pokemon_61.png | validation\BPCS\pokemon_61.png | PVD | BPCS | train | validation | no | 2 | pHash yakın, aday |
| pokemon_62.png | test\PVD\pokemon_62.png | test\BPCS\pokemon_62.png | PVD | BPCS | test | test | no | 4 | pHash yakın, aday |
| pokemon_63.png | train\PVD\pokemon_63.png | test\BPCS\pokemon_63.png | PVD | BPCS | train | test | no | 2 | pHash yakın, aday |
| pokemon_64.png | train\PVD\pokemon_64.png | train\BPCS\pokemon_64.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| pokemon_65-mega.png | train\PVD\pokemon_65-mega.png | test\BPCS\pokemon_65-mega.png | PVD | BPCS | train | test | no | 4 | pHash yakın, aday |
| pokemon_65.png | train\BPCS\pokemon_65.png | test\PVD\pokemon_65.png | BPCS | PVD | train | test | no | 4 | pHash yakın, aday |
| pokemon_66.png | train\PVD\pokemon_66.png | train\BPCS\pokemon_66.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| pokemon_67.png | train\BPCS\pokemon_67.png | test\PVD\pokemon_67.png | BPCS | PVD | train | test | no | 6 | pHash yakın, aday |
| pokemon_68.png | train\BPCS\pokemon_68.png | test\PVD\pokemon_68.png | BPCS | PVD | train | test | no | 2 | pHash yakın, aday |
| pokemon_69.png | train\BPCS\pokemon_69.png | validation\PVD\pokemon_69.png | BPCS | PVD | train | validation | no | 4 | pHash yakın, aday |
| pokemon_7.png | train\PVD\pokemon_7.png | validation\BPCS\pokemon_7.png | PVD | BPCS | train | validation | no | 4 | pHash yakın, aday |
| pokemon_70.png | train\PVD\pokemon_70.png | train\BPCS\pokemon_70.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| pokemon_71.png | train\PVD\pokemon_71.png | train\BPCS\pokemon_71.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| pokemon_72.png | train\PVD\pokemon_72.png | test\BPCS\pokemon_72.png | PVD | BPCS | train | test | no | 4 | pHash yakın, aday |
| pokemon_73.png | train\BPCS\pokemon_73.png | validation\PVD\pokemon_73.png | BPCS | PVD | train | validation | no | 2 | pHash yakın, aday |
| pokemon_74.png | train\PVD\pokemon_74.png | train\BPCS\pokemon_74.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| pokemon_75.png | train\PVD\pokemon_75.png | validation\BPCS\pokemon_75.png | PVD | BPCS | train | validation | no | 8 | pHash uzak / belirsiz |
| pokemon_76.png | train\PVD\pokemon_76.png | test\BPCS\pokemon_76.png | PVD | BPCS | train | test | no | 6 | pHash yakın, aday |
| pokemon_77.png | train\PVD\pokemon_77.png | train\BPCS\pokemon_77.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| pokemon_78.png | train\PVD\pokemon_78.png | test\BPCS\pokemon_78.png | PVD | BPCS | train | test | no | 2 | pHash yakın, aday |
| pokemon_79.png | train\PVD\pokemon_79.png | test\BPCS\pokemon_79.png | PVD | BPCS | train | test | no | 8 | pHash uzak / belirsiz |
| pokemon_8.png | train\PVD\pokemon_8.png | train\BPCS\pokemon_8.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| pokemon_80-mega.png | train\PVD\pokemon_80-mega.png | train\BPCS\pokemon_80-mega.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| pokemon_80.png | train\PVD\pokemon_80.png | train\BPCS\pokemon_80.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| pokemon_81.png | train\PVD\pokemon_81.png | validation\BPCS\pokemon_81.png | PVD | BPCS | train | validation | no | 8 | pHash uzak / belirsiz |
| pokemon_82.png | train\BPCS\pokemon_82.png | test\PVD\pokemon_82.png | BPCS | PVD | train | test | no | 4 | pHash yakın, aday |
| pokemon_83.png | train\BPCS\pokemon_83.png | validation\PVD\pokemon_83.png | BPCS | PVD | train | validation | no | 6 | pHash yakın, aday |
| pokemon_84.png | train\PVD\pokemon_84.png | train\BPCS\pokemon_84.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| pokemon_85.png | validation\BPCS\pokemon_85.png | test\PVD\pokemon_85.png | BPCS | PVD | validation | test | no | 2 | pHash yakın, aday |
| pokemon_86.png | validation\BPCS\pokemon_86.png | test\PVD\pokemon_86.png | BPCS | PVD | validation | test | no | 4 | pHash yakın, aday |
| pokemon_87.png | train\BPCS\pokemon_87.png | test\PVD\pokemon_87.png | BPCS | PVD | train | test | no | 2 | pHash yakın, aday |
| pokemon_88.png | train\PVD\pokemon_88.png | train\BPCS\pokemon_88.png | PVD | BPCS | train | train | no | 6 | pHash yakın, aday |
| pokemon_89.png | train\PVD\pokemon_89.png | validation\BPCS\pokemon_89.png | PVD | BPCS | train | validation | no | 0 | pHash yakın, aday |
| pokemon_9-mega.png | train\PVD\pokemon_9-mega.png | train\BPCS\pokemon_9-mega.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| pokemon_9.png | train\PVD\pokemon_9.png | train\BPCS\pokemon_9.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| pokemon_90.png | train\BPCS\pokemon_90.png | test\PVD\pokemon_90.png | BPCS | PVD | train | test | no | 4 | pHash yakın, aday |
| pokemon_91.png | train\PVD\pokemon_91.png | validation\BPCS\pokemon_91.png | PVD | BPCS | train | validation | no | 2 | pHash yakın, aday |
| pokemon_92.png | train\PVD\pokemon_92.png | test\BPCS\pokemon_92.png | PVD | BPCS | train | test | no | 4 | pHash yakın, aday |
| pokemon_93.png | train\PVD\pokemon_93.png | validation\BPCS\pokemon_93.png | PVD | BPCS | train | validation | no | 4 | pHash yakın, aday |
| pokemon_94-mega.png | train\PVD\pokemon_94-mega.png | train\BPCS\pokemon_94-mega.png | PVD | BPCS | train | train | no | 2 | pHash yakın, aday |
| pokemon_94.png | validation\BPCS\pokemon_94.png | test\PVD\pokemon_94.png | BPCS | PVD | validation | test | no | 4 | pHash yakın, aday |
| pokemon_95.png | train\BPCS\pokemon_95.png | validation\PVD\pokemon_95.png | BPCS | PVD | train | validation | no | 6 | pHash yakın, aday |
| pokemon_96.png | train\BPCS\pokemon_96.png | test\PVD\pokemon_96.png | BPCS | PVD | train | test | no | 6 | pHash yakın, aday |
| pokemon_97.png | train\PVD\pokemon_97.png | train\BPCS\pokemon_97.png | PVD | BPCS | train | train | no | 4 | pHash yakın, aday |
| pokemon_98.png | train\PVD\pokemon_98.png | test\BPCS\pokemon_98.png | PVD | BPCS | train | test | no | 2 | pHash yakın, aday |
| pokemon_99.png | train\PVD\pokemon_99.png | test\BPCS\pokemon_99.png | PVD | BPCS | train | test | no | 4 | pHash yakın, aday |

## 3. Kaynak görsel grupları

Aynı filename ailesinde pHash ile olası eşleşen aday grup sayısı: **370**. Bunlardan birden fazla splitte bulunan: **200**. Güvenilir biçimde eşleştirilemeyen çapraz-sınıf filename ailesi: **6**. pHash benzerliği kaynak kimliğini kesin kanıtlamadığından bu gruplar kesin kaynak grubu olarak değil aday olarak raporlanmıştır.

| Grup | Filename | Sınıflar | Splitler | Dosya sayısı | Dosyalar | Kanıt düzeyi |
| --- | --- | --- | --- | --- | --- | --- |
| F001 | clean_00003.png | CLEAN | test, train, validation | 3 | train\CLEAN\CLEAN_00003.png<br>validation\CLEAN\CLEAN_00003.png<br>test\CLEAN\CLEAN_00003.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F002 | clean_00005.png | CLEAN | train, validation | 2 | train\CLEAN\CLEAN_00005.png<br>validation\CLEAN\CLEAN_00005.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F003 | clean_00009.png | CLEAN | test, train | 2 | train\CLEAN\CLEAN_00009.png<br>test\CLEAN\CLEAN_00009.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F004 | clean_00015.png | CLEAN | test, train, validation | 3 | train\CLEAN\CLEAN_00015.png<br>validation\CLEAN\CLEAN_00015.png<br>test\CLEAN\CLEAN_00015.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F005 | clean_00034.png | CLEAN | test, validation | 2 | validation\CLEAN\CLEAN_00034.png<br>test\CLEAN\CLEAN_00034.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F006 | clean_00035.png | CLEAN | test, train | 2 | train\CLEAN\CLEAN_00035.png<br>test\CLEAN\CLEAN_00035.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F007 | clean_00039.png | CLEAN | train, validation | 2 | train\CLEAN\CLEAN_00039.png<br>validation\CLEAN\CLEAN_00039.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F008 | clean_00061.png | CLEAN | test, train | 2 | train\CLEAN\CLEAN_00061.png<br>test\CLEAN\CLEAN_00061.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F009 | clean_00069.png | CLEAN | test, validation | 2 | validation\CLEAN\CLEAN_00069.png<br>test\CLEAN\CLEAN_00069.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F010 | clean_00085.png | CLEAN | test, train, validation | 3 | train\CLEAN\CLEAN_00085.png<br>validation\CLEAN\CLEAN_00085.png<br>test\CLEAN\CLEAN_00085.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F011 | clean_00089.png | CLEAN | test, train | 2 | train\CLEAN\CLEAN_00089.png<br>test\CLEAN\CLEAN_00089.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F012 | clean_00097.png | CLEAN | test, train | 2 | train\CLEAN\CLEAN_00097.png<br>test\CLEAN\CLEAN_00097.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F013 | clean_00100.png | CLEAN | test, train | 2 | train\CLEAN\CLEAN_00100.png<br>test\CLEAN\CLEAN_00100.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F014 | clean_00104.png | CLEAN | train, validation | 2 | train\CLEAN\CLEAN_00104.png<br>validation\CLEAN\CLEAN_00104.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F015 | clean_00120.png | CLEAN | test, validation | 2 | validation\CLEAN\CLEAN_00120.png<br>test\CLEAN\CLEAN_00120.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F016 | clean_00122.png | CLEAN | test, validation | 2 | validation\CLEAN\CLEAN_00122.png<br>test\CLEAN\CLEAN_00122.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F017 | clean_00125.png | CLEAN | test, validation | 2 | validation\CLEAN\CLEAN_00125.png<br>test\CLEAN\CLEAN_00125.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F018 | clean_00128.png | CLEAN | test, validation | 2 | validation\CLEAN\CLEAN_00128.png<br>test\CLEAN\CLEAN_00128.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F019 | clean_00129.png | CLEAN | test, train | 2 | train\CLEAN\CLEAN_00129.png<br>test\CLEAN\CLEAN_00129.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F020 | clean_00130.png | CLEAN | train, validation | 2 | train\CLEAN\CLEAN_00130.png<br>validation\CLEAN\CLEAN_00130.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F021 | clean_00144.png | CLEAN | test, validation | 2 | validation\CLEAN\CLEAN_00144.png<br>test\CLEAN\CLEAN_00144.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F022 | full-color_0001.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0001.png<br>test\LSB\full-color_0001.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F023 | full-color_0006.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0006.png<br>test\BPCS\full-color_0006.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F024 | full-color_0007.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0007.png<br>test\BPCS\full-color_0007.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F025 | full-color_0008.png | BPCS, LSB | train | 2 | train\LSB\full-color_0008.png<br>train\BPCS\full-color_0008.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F026 | full-color_0009.png | BPCS, LSB | test | 2 | test\LSB\full-color_0009.png<br>test\BPCS\full-color_0009.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F027 | full-color_0010.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0010.png<br>validation\LSB\full-color_0010.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F028 | full-color_0011.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0011.png<br>validation\BPCS\full-color_0011.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F029 | full-color_0012.png | BPCS, LSB | train | 2 | train\LSB\full-color_0012.png<br>train\BPCS\full-color_0012.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F030 | full-color_0013.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0013.png<br>validation\BPCS\full-color_0013.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F031 | full-color_0014.png | BPCS, LSB | test | 2 | test\LSB\full-color_0014.png<br>test\BPCS\full-color_0014.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F032 | full-color_0015.png | BPCS, LSB | train | 2 | train\LSB\full-color_0015.png<br>train\BPCS\full-color_0015.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F033 | full-color_0016.png | BPCS, LSB | train | 2 | train\LSB\full-color_0016.png<br>train\BPCS\full-color_0016.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F034 | full-color_0017.png | BPCS, LSB | train | 2 | train\LSB\full-color_0017.png<br>train\BPCS\full-color_0017.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F035 | full-color_0018.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0018.png<br>test\BPCS\full-color_0018.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F036 | full-color_0019.png | BPCS, LSB | train | 2 | train\LSB\full-color_0019.png<br>train\BPCS\full-color_0019.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F037 | full-color_0020.png | BPCS, LSB | train | 2 | train\LSB\full-color_0020.png<br>train\BPCS\full-color_0020.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F038 | full-color_0021.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0021.png<br>validation\LSB\full-color_0021.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F039 | full-color_0022.png | BPCS, LSB | train | 2 | train\LSB\full-color_0022.png<br>train\BPCS\full-color_0022.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F040 | full-color_0023.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0023.png<br>validation\LSB\full-color_0023.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F041 | full-color_0024.png | BPCS, LSB | train | 2 | train\LSB\full-color_0024.png<br>train\BPCS\full-color_0024.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F042 | full-color_0025.png | BPCS, LSB | train | 2 | train\LSB\full-color_0025.png<br>train\BPCS\full-color_0025.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F043 | full-color_0026.png | BPCS, LSB | train | 2 | train\LSB\full-color_0026.png<br>train\BPCS\full-color_0026.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F044 | full-color_0027.png | BPCS, LSB | train | 2 | train\LSB\full-color_0027.png<br>train\BPCS\full-color_0027.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F045 | full-color_0028.png | BPCS, LSB | train | 2 | train\LSB\full-color_0028.png<br>train\BPCS\full-color_0028.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F046 | full-color_0029.png | BPCS, LSB | train | 2 | train\LSB\full-color_0029.png<br>train\BPCS\full-color_0029.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F047 | full-color_0030.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0030.png<br>test\BPCS\full-color_0030.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F048 | full-color_0031.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0031.png<br>validation\BPCS\full-color_0031.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F049 | full-color_0032.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0032.png<br>validation\BPCS\full-color_0032.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F050 | full-color_0033.png | BPCS, LSB | train | 2 | train\LSB\full-color_0033.png<br>train\BPCS\full-color_0033.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F051 | full-color_0034.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0034.png<br>validation\BPCS\full-color_0034.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F052 | full-color_0035.png | BPCS, LSB | validation | 2 | validation\LSB\full-color_0035.png<br>validation\BPCS\full-color_0035.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F053 | full-color_0036.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0036.png<br>test\LSB\full-color_0036.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F054 | full-color_0037.png | BPCS, LSB | validation | 2 | validation\LSB\full-color_0037.png<br>validation\BPCS\full-color_0037.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F055 | full-color_0038.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0038.png<br>test\LSB\full-color_0038.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F056 | full-color_0039.png | BPCS, LSB | train | 2 | train\LSB\full-color_0039.png<br>train\BPCS\full-color_0039.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F057 | full-color_0040.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0040.png<br>validation\LSB\full-color_0040.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F058 | full-color_0041.png | BPCS, LSB | train | 2 | train\LSB\full-color_0041.png<br>train\BPCS\full-color_0041.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F059 | full-color_0042.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0042.png<br>validation\BPCS\full-color_0042.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F060 | full-color_0043.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0043.png<br>validation\LSB\full-color_0043.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F061 | full-color_0044.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0044.png<br>test\LSB\full-color_0044.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F062 | full-color_0096.png | BPCS, LSB | train | 2 | train\LSB\full-color_0096.png<br>train\BPCS\full-color_0096.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F063 | full-color_0097.png | BPCS, LSB | train | 2 | train\LSB\full-color_0097.png<br>train\BPCS\full-color_0097.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F064 | full-color_0098.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0098.png<br>test\LSB\full-color_0098.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F065 | full-color_0099.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0099.png<br>test\BPCS\full-color_0099.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F066 | full-color_0100.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0100.png<br>validation\LSB\full-color_0100.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F067 | full-color_0101.png | BPCS, LSB | train | 2 | train\LSB\full-color_0101.png<br>train\BPCS\full-color_0101.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F068 | full-color_0102.png | BPCS, LSB | train | 2 | train\LSB\full-color_0102.png<br>train\BPCS\full-color_0102.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F069 | full-color_0103.png | BPCS, LSB | train | 2 | train\LSB\full-color_0103.png<br>train\BPCS\full-color_0103.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F070 | full-color_0104.png | BPCS, LSB | train | 2 | train\LSB\full-color_0104.png<br>train\BPCS\full-color_0104.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F071 | full-color_0105.png | BPCS, LSB | validation | 2 | validation\LSB\full-color_0105.png<br>validation\BPCS\full-color_0105.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F072 | full-color_0106.png | BPCS, LSB | train | 2 | train\LSB\full-color_0106.png<br>train\BPCS\full-color_0106.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F073 | full-color_0107.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0107.png<br>test\BPCS\full-color_0107.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F074 | full-color_0108.png | BPCS, LSB | train | 2 | train\LSB\full-color_0108.png<br>train\BPCS\full-color_0108.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F075 | full-color_0109.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0109.png<br>validation\BPCS\full-color_0109.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F076 | full-color_0110.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0110.png<br>test\LSB\full-color_0110.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F077 | full-color_0111.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0111.png<br>validation\LSB\full-color_0111.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F078 | full-color_0112.png | BPCS, LSB | train | 2 | train\LSB\full-color_0112.png<br>train\BPCS\full-color_0112.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F079 | full-color_0113.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0113.png<br>validation\BPCS\full-color_0113.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F080 | full-color_0114.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0114.png<br>validation\LSB\full-color_0114.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F081 | full-color_0115.png | BPCS, LSB | train | 2 | train\LSB\full-color_0115.png<br>train\BPCS\full-color_0115.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F082 | full-color_0116.png | BPCS, LSB | train | 2 | train\LSB\full-color_0116.png<br>train\BPCS\full-color_0116.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F083 | full-color_0117.png | BPCS, LSB | train | 2 | train\LSB\full-color_0117.png<br>train\BPCS\full-color_0117.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F084 | full-color_0118.png | BPCS, LSB | train | 2 | train\LSB\full-color_0118.png<br>train\BPCS\full-color_0118.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F085 | full-color_0119.png | BPCS, LSB | train | 2 | train\LSB\full-color_0119.png<br>train\BPCS\full-color_0119.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F086 | full-color_0120.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0120.png<br>validation\LSB\full-color_0120.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F087 | full-color_0121.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0121.png<br>test\LSB\full-color_0121.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F088 | full-color_0122.png | BPCS, LSB | train | 2 | train\LSB\full-color_0122.png<br>train\BPCS\full-color_0122.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F089 | full-color_0123.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0123.png<br>test\BPCS\full-color_0123.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F090 | full-color_0124.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0124.png<br>validation\BPCS\full-color_0124.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F091 | full-color_0125.png | BPCS, LSB | train | 2 | train\LSB\full-color_0125.png<br>train\BPCS\full-color_0125.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F092 | full-color_0126.png | BPCS, LSB | train | 2 | train\LSB\full-color_0126.png<br>train\BPCS\full-color_0126.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F093 | full-color_0127.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0127.png<br>validation\LSB\full-color_0127.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F094 | full-color_0128.png | BPCS, LSB | validation | 2 | validation\LSB\full-color_0128.png<br>validation\BPCS\full-color_0128.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F095 | full-color_0129.png | BPCS, LSB | train | 2 | train\LSB\full-color_0129.png<br>train\BPCS\full-color_0129.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F096 | full-color_0130.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0130.png<br>validation\LSB\full-color_0130.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F097 | full-color_0131.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0131.png<br>validation\BPCS\full-color_0131.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F098 | full-color_0132.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0132.png<br>test\BPCS\full-color_0132.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F099 | full-color_0133.png | BPCS, LSB | train | 2 | train\LSB\full-color_0133.png<br>train\BPCS\full-color_0133.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F100 | full-color_0134.png | BPCS, LSB | test, validation | 2 | validation\BPCS\full-color_0134.png<br>test\LSB\full-color_0134.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F101 | full-color_0135.png | BPCS, LSB | train | 2 | train\LSB\full-color_0135.png<br>train\BPCS\full-color_0135.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F102 | full-color_0136.png | BPCS, LSB | train | 2 | train\LSB\full-color_0136.png<br>train\BPCS\full-color_0136.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F103 | full-color_0137.png | BPCS, LSB | train | 2 | train\LSB\full-color_0137.png<br>train\BPCS\full-color_0137.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F104 | full-color_0138.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0138.png<br>validation\LSB\full-color_0138.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F105 | full-color_0139.png | BPCS, LSB | train | 2 | train\LSB\full-color_0139.png<br>train\BPCS\full-color_0139.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F106 | full-color_0140.png | BPCS, LSB | test, validation | 2 | validation\BPCS\full-color_0140.png<br>test\LSB\full-color_0140.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F107 | full-color_0141.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0141.png<br>test\LSB\full-color_0141.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F108 | full-color_0142.png | BPCS, LSB | train | 2 | train\LSB\full-color_0142.png<br>train\BPCS\full-color_0142.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F109 | full-color_0143.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0143.png<br>test\BPCS\full-color_0143.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F110 | full-color_0144.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0144.png<br>validation\LSB\full-color_0144.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F111 | full-color_0145.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0145.png<br>test\LSB\full-color_0145.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F112 | gray_9778.png | BPCS, PVD | train | 2 | train\PVD\gray_9778.png<br>train\BPCS\gray_9778.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F113 | gray_9779.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9779.png<br>test\PVD\gray_9779.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F114 | gray_9780.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9780.png<br>test\BPCS\gray_9780.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F115 | gray_9781.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9781.png<br>validation\PVD\gray_9781.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F116 | gray_9782.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9782.png<br>test\PVD\gray_9782.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F117 | gray_9783.png | BPCS, PVD | train | 2 | train\PVD\gray_9783.png<br>train\BPCS\gray_9783.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F118 | gray_9784.png | BPCS, PVD | train | 2 | train\PVD\gray_9784.png<br>train\BPCS\gray_9784.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F119 | gray_9785.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9785.png<br>test\BPCS\gray_9785.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F120 | gray_9787.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9787.png<br>test\PVD\gray_9787.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F121 | gray_9788.png | BPCS, PVD | train | 2 | train\PVD\gray_9788.png<br>train\BPCS\gray_9788.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F122 | gray_9789.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9789.png<br>validation\PVD\gray_9789.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F123 | gray_9790.png | BPCS, PVD | train | 2 | train\PVD\gray_9790.png<br>train\BPCS\gray_9790.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F124 | gray_9791.png | BPCS, PVD | test, validation | 2 | validation\BPCS\gray_9791.png<br>test\PVD\gray_9791.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F125 | gray_9792.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9792.png<br>test\BPCS\gray_9792.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F126 | gray_9793.png | BPCS, PVD | train | 2 | train\PVD\gray_9793.png<br>train\BPCS\gray_9793.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F127 | gray_9794.png | BPCS, PVD | train | 2 | train\PVD\gray_9794.png<br>train\BPCS\gray_9794.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F128 | gray_9795.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9795.png<br>test\PVD\gray_9795.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F129 | gray_9796.png | BPCS, PVD | train | 2 | train\PVD\gray_9796.png<br>train\BPCS\gray_9796.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F130 | gray_9797.png | BPCS, PVD | test, validation | 2 | validation\BPCS\gray_9797.png<br>test\PVD\gray_9797.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F131 | gray_9798.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9798.png<br>test\PVD\gray_9798.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F132 | gray_9799.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9799.png<br>test\BPCS\gray_9799.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F133 | gray_9800.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9800.png<br>validation\PVD\gray_9800.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F134 | gray_9801.png | BPCS, PVD | test | 2 | test\PVD\gray_9801.png<br>test\BPCS\gray_9801.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F135 | gray_9802.png | BPCS, PVD | train | 2 | train\PVD\gray_9802.png<br>train\BPCS\gray_9802.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F136 | gray_9803.png | BPCS, PVD | train | 2 | train\PVD\gray_9803.png<br>train\BPCS\gray_9803.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F137 | gray_9804.png | BPCS, PVD | train | 2 | train\PVD\gray_9804.png<br>train\BPCS\gray_9804.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F138 | gray_9805.png | BPCS, PVD | train | 2 | train\PVD\gray_9805.png<br>train\BPCS\gray_9805.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F139 | gray_9806.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9806.png<br>test\BPCS\gray_9806.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F140 | gray_9807.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9807.png<br>validation\PVD\gray_9807.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F141 | gray_9808.png | BPCS, PVD | train | 2 | train\PVD\gray_9808.png<br>train\BPCS\gray_9808.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F142 | gray_9809.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9809.png<br>test\BPCS\gray_9809.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F143 | gray_9810.png | BPCS, PVD | train | 2 | train\PVD\gray_9810.png<br>train\BPCS\gray_9810.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F144 | gray_9811.png | BPCS, PVD | train | 2 | train\PVD\gray_9811.png<br>train\BPCS\gray_9811.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F145 | gray_9812.png | BPCS, PVD | train | 2 | train\PVD\gray_9812.png<br>train\BPCS\gray_9812.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F146 | gray_9813.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9813.png<br>test\PVD\gray_9813.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F147 | gray_9814.png | BPCS, PVD | train | 2 | train\PVD\gray_9814.png<br>train\BPCS\gray_9814.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F148 | gray_9815.png | BPCS, PVD | train | 2 | train\PVD\gray_9815.png<br>train\BPCS\gray_9815.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F149 | gray_9816.png | BPCS, PVD | train | 2 | train\PVD\gray_9816.png<br>train\BPCS\gray_9816.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F150 | gray_9817.png | BPCS, PVD | train | 2 | train\PVD\gray_9817.png<br>train\BPCS\gray_9817.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F151 | gray_9818.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9818.png<br>validation\PVD\gray_9818.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F152 | gray_9819.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9819.png<br>validation\PVD\gray_9819.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F153 | gray_9820.png | BPCS, PVD | test, validation | 2 | validation\PVD\gray_9820.png<br>test\BPCS\gray_9820.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F154 | gray_9821.png | BPCS, PVD | test | 2 | test\PVD\gray_9821.png<br>test\BPCS\gray_9821.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F155 | gray_9822.png | BPCS, PVD | train | 2 | train\PVD\gray_9822.png<br>train\BPCS\gray_9822.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F156 | gray_9823.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9823.png<br>test\BPCS\gray_9823.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F157 | gray_9824.png | BPCS, PVD | train | 2 | train\PVD\gray_9824.png<br>train\BPCS\gray_9824.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F158 | gray_9825.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9825.png<br>test\BPCS\gray_9825.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F159 | gray_9826.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9826.png<br>validation\BPCS\gray_9826.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F160 | gray_9827.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9827.png<br>test\PVD\gray_9827.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F161 | gray_9828.png | BPCS, PVD | train | 2 | train\PVD\gray_9828.png<br>train\BPCS\gray_9828.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F162 | gray_9829.png | BPCS, PVD | validation | 2 | validation\PVD\gray_9829.png<br>validation\BPCS\gray_9829.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F163 | gray_9830.png | BPCS, PVD | train | 2 | train\PVD\gray_9830.png<br>train\BPCS\gray_9830.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F164 | gray_9831.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9831.png<br>test\BPCS\gray_9831.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F165 | gray_9832.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9832.png<br>test\BPCS\gray_9832.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F166 | gray_9833.png | BPCS, PVD | train | 2 | train\PVD\gray_9833.png<br>train\BPCS\gray_9833.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F167 | gray_9834.png | BPCS, PVD | train | 2 | train\PVD\gray_9834.png<br>train\BPCS\gray_9834.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F168 | gray_9835.png | BPCS, PVD | train | 2 | train\PVD\gray_9835.png<br>train\BPCS\gray_9835.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F169 | gray_9836.png | BPCS, PVD | train | 2 | train\PVD\gray_9836.png<br>train\BPCS\gray_9836.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F170 | gray_9843.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9843.png<br>test\PVD\gray_9843.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F171 | gray_9844.png | BPCS, PVD | train | 2 | train\PVD\gray_9844.png<br>train\BPCS\gray_9844.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F172 | gray_9845.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9845.png<br>validation\BPCS\gray_9845.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F173 | gray_9846.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9846.png<br>test\BPCS\gray_9846.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F174 | gray_9847.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9847.png<br>test\BPCS\gray_9847.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F175 | gray_9848.png | BPCS, PVD | train | 2 | train\PVD\gray_9848.png<br>train\BPCS\gray_9848.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F176 | gray_9849.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9849.png<br>test\PVD\gray_9849.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F177 | gray_9850.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9850.png<br>validation\BPCS\gray_9850.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F178 | gray_9851.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9851.png<br>validation\PVD\gray_9851.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F179 | gray_9852.png | BPCS, PVD | train | 2 | train\PVD\gray_9852.png<br>train\BPCS\gray_9852.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F180 | gray_9853.png | BPCS, PVD | train | 2 | train\PVD\gray_9853.png<br>train\BPCS\gray_9853.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F181 | gray_9854.png | BPCS, PVD | validation | 2 | validation\PVD\gray_9854.png<br>validation\BPCS\gray_9854.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F182 | gray_9855.png | BPCS, PVD | train | 2 | train\PVD\gray_9855.png<br>train\BPCS\gray_9855.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F183 | gray_9856.png | BPCS, PVD | train | 2 | train\PVD\gray_9856.png<br>train\BPCS\gray_9856.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F184 | gray_9857.png | BPCS, PVD | train | 2 | train\PVD\gray_9857.png<br>train\BPCS\gray_9857.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F185 | gray_9858.png | BPCS, PVD | train | 2 | train\PVD\gray_9858.png<br>train\BPCS\gray_9858.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F186 | gray_9859.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9859.png<br>validation\PVD\gray_9859.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F187 | gray_9860.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9860.png<br>validation\BPCS\gray_9860.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F188 | gray_9861.png | BPCS, PVD | train | 2 | train\PVD\gray_9861.png<br>train\BPCS\gray_9861.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F189 | gray_9862.png | BPCS, PVD | train | 2 | train\PVD\gray_9862.png<br>train\BPCS\gray_9862.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F190 | gray_9863.png | BPCS, PVD | train | 2 | train\PVD\gray_9863.png<br>train\BPCS\gray_9863.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F191 | gray_9864.png | BPCS, PVD | test, validation | 2 | validation\PVD\gray_9864.png<br>test\BPCS\gray_9864.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F192 | gray_9865.png | BPCS, PVD | train | 2 | train\PVD\gray_9865.png<br>train\BPCS\gray_9865.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F193 | gray_9866.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9866.png<br>validation\PVD\gray_9866.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F194 | gray_9867.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9867.png<br>validation\PVD\gray_9867.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F195 | gray_9868.png | BPCS, PVD | train | 2 | train\PVD\gray_9868.png<br>train\BPCS\gray_9868.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F196 | gray_9869.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9869.png<br>test\PVD\gray_9869.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F197 | gray_9870.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9870.png<br>test\BPCS\gray_9870.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F198 | gray_9871.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9871.png<br>validation\BPCS\gray_9871.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F199 | gray_9872.png | BPCS, PVD | train | 2 | train\PVD\gray_9872.png<br>train\BPCS\gray_9872.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F200 | gray_9873.png | BPCS, PVD | train | 2 | train\PVD\gray_9873.png<br>train\BPCS\gray_9873.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F201 | gray_9874.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9874.png<br>validation\PVD\gray_9874.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F202 | gray_9875.png | BPCS, PVD | train | 2 | train\PVD\gray_9875.png<br>train\BPCS\gray_9875.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F203 | gray_9877.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9877.png<br>test\BPCS\gray_9877.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F204 | gray_9878.png | BPCS, PVD | test, validation | 2 | validation\PVD\gray_9878.png<br>test\BPCS\gray_9878.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F205 | gray_9879.png | BPCS, PVD | train | 2 | train\PVD\gray_9879.png<br>train\BPCS\gray_9879.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F206 | gray_9881.png | BPCS, PVD | train | 2 | train\PVD\gray_9881.png<br>train\BPCS\gray_9881.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F207 | gray_9882.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9882.png<br>test\BPCS\gray_9882.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F208 | gray_9883.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9883.png<br>validation\BPCS\gray_9883.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F209 | gray_9884.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9884.png<br>validation\BPCS\gray_9884.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F210 | gray_9885.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9885.png<br>validation\PVD\gray_9885.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F211 | gray_9888.png | BPCS, PVD | train | 2 | train\PVD\gray_9888.png<br>train\BPCS\gray_9888.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F212 | gray_9889.png | BPCS, PVD | train | 2 | train\PVD\gray_9889.png<br>train\BPCS\gray_9889.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F213 | gray_9890.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9890.png<br>test\BPCS\gray_9890.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F214 | gray_9891.png | BPCS, PVD | train | 2 | train\PVD\gray_9891.png<br>train\BPCS\gray_9891.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F215 | gray_9892.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9892.png<br>test\PVD\gray_9892.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F216 | gray_9893.png | BPCS, PVD | test, validation | 2 | validation\PVD\gray_9893.png<br>test\BPCS\gray_9893.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F217 | gray_9894.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9894.png<br>test\PVD\gray_9894.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F218 | gray_9895.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9895.png<br>test\PVD\gray_9895.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F219 | gray_9896.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9896.png<br>validation\BPCS\gray_9896.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F220 | gray_9897.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9897.png<br>validation\PVD\gray_9897.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F221 | gray_9898.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9898.png<br>validation\BPCS\gray_9898.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F222 | gray_9899.png | BPCS, PVD | train | 2 | train\PVD\gray_9899.png<br>train\BPCS\gray_9899.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F223 | gray_9900.png | BPCS, PVD | train | 2 | train\PVD\gray_9900.png<br>train\BPCS\gray_9900.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F224 | gray_9901.png | BPCS, PVD | test, validation | 2 | validation\PVD\gray_9901.png<br>test\BPCS\gray_9901.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F225 | gray_9902.png | BPCS, PVD | train | 2 | train\PVD\gray_9902.png<br>train\BPCS\gray_9902.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F226 | gray_9903.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9903.png<br>validation\BPCS\gray_9903.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F227 | gray_9904.png | BPCS, PVD | train | 2 | train\PVD\gray_9904.png<br>train\BPCS\gray_9904.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F228 | gray_9905.png | BPCS, PVD | train | 2 | train\PVD\gray_9905.png<br>train\BPCS\gray_9905.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F229 | gray_9906.png | BPCS, PVD | train | 2 | train\PVD\gray_9906.png<br>train\BPCS\gray_9906.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F230 | gray_9907.png | BPCS, PVD | train | 2 | train\PVD\gray_9907.png<br>train\BPCS\gray_9907.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F231 | gray_9908.png | BPCS, PVD | train | 2 | train\PVD\gray_9908.png<br>train\BPCS\gray_9908.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F232 | gray_9909.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9909.png<br>test\PVD\gray_9909.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F233 | gray_9910.png | BPCS, PVD | train | 2 | train\PVD\gray_9910.png<br>train\BPCS\gray_9910.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F234 | gray_9911.png | BPCS, PVD | train | 2 | train\PVD\gray_9911.png<br>train\BPCS\gray_9911.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F235 | gray_9912.png | BPCS, PVD | train | 2 | train\PVD\gray_9912.png<br>train\BPCS\gray_9912.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F236 | gray_9913.png | BPCS, PVD | test, validation | 2 | validation\BPCS\gray_9913.png<br>test\PVD\gray_9913.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F237 | gray_9914.png | BPCS, PVD | train | 2 | train\PVD\gray_9914.png<br>train\BPCS\gray_9914.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F238 | gray_9915.png | BPCS, PVD | train | 2 | train\PVD\gray_9915.png<br>train\BPCS\gray_9915.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F239 | gray_9916.png | BPCS, PVD | train | 2 | train\PVD\gray_9916.png<br>train\BPCS\gray_9916.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F240 | gray_9917.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9917.png<br>validation\PVD\gray_9917.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F241 | gray_9918.png | BPCS, PVD | train | 2 | train\PVD\gray_9918.png<br>train\BPCS\gray_9918.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F242 | gray_9919.png | BPCS, PVD | train | 2 | train\PVD\gray_9919.png<br>train\BPCS\gray_9919.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F243 | gray_9920.png | BPCS, PVD | test, validation | 2 | validation\PVD\gray_9920.png<br>test\BPCS\gray_9920.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F244 | gray_9921.png | BPCS, PVD | train | 2 | train\PVD\gray_9921.png<br>train\BPCS\gray_9921.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F245 | gray_9922.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9922.png<br>test\BPCS\gray_9922.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F246 | gray_9923.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9923.png<br>validation\BPCS\gray_9923.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F247 | gray_9924.png | BPCS, PVD | train | 2 | train\PVD\gray_9924.png<br>train\BPCS\gray_9924.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F248 | gray_9925.png | BPCS, PVD | train | 2 | train\PVD\gray_9925.png<br>train\BPCS\gray_9925.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F249 | gray_9926.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9926.png<br>test\BPCS\gray_9926.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F250 | gray_9927.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9927.png<br>validation\PVD\gray_9927.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F251 | gray_9928.png | BPCS, PVD | train | 2 | train\PVD\gray_9928.png<br>train\BPCS\gray_9928.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F252 | gray_9929.png | BPCS, PVD | train | 2 | train\PVD\gray_9929.png<br>train\BPCS\gray_9929.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F253 | gray_9930.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9930.png<br>validation\BPCS\gray_9930.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F254 | gray_9931.png | BPCS, PVD | train | 2 | train\PVD\gray_9931.png<br>train\BPCS\gray_9931.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F255 | gray_9932.png | BPCS, PVD | train | 2 | train\PVD\gray_9932.png<br>train\BPCS\gray_9932.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F256 | gray_9933.png | BPCS, PVD | train | 2 | train\PVD\gray_9933.png<br>train\BPCS\gray_9933.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F257 | gray_9935.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9935.png<br>validation\BPCS\gray_9935.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F258 | gray_9936.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9936.png<br>test\BPCS\gray_9936.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F259 | gray_9937.png | BPCS, PVD | train | 2 | train\PVD\gray_9937.png<br>train\BPCS\gray_9937.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F260 | gray_9938.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9938.png<br>validation\BPCS\gray_9938.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F261 | gray_9939.png | BPCS, PVD | train | 2 | train\PVD\gray_9939.png<br>train\BPCS\gray_9939.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F262 | gray_9940.png | BPCS, PVD | train | 2 | train\PVD\gray_9940.png<br>train\BPCS\gray_9940.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F263 | gray_9941.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9941.png<br>validation\PVD\gray_9941.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F264 | gray_9942.png | BPCS, PVD | train | 2 | train\PVD\gray_9942.png<br>train\BPCS\gray_9942.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F265 | gray_9943.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9943.png<br>validation\BPCS\gray_9943.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F266 | gray_9944.png | BPCS, PVD | train | 2 | train\PVD\gray_9944.png<br>train\BPCS\gray_9944.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F267 | gray_9945.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9945.png<br>validation\BPCS\gray_9945.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F268 | gray_9946.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9946.png<br>test\PVD\gray_9946.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F269 | gray_9947.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9947.png<br>test\PVD\gray_9947.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F270 | gray_9948.png | BPCS, PVD | train | 2 | train\PVD\gray_9948.png<br>train\BPCS\gray_9948.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F271 | gray_9949.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9949.png<br>test\PVD\gray_9949.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F272 | gray_9950.png | BPCS, PVD | train | 2 | train\PVD\gray_9950.png<br>train\BPCS\gray_9950.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F273 | gray_9951.png | BPCS, PVD | test, validation | 2 | validation\BPCS\gray_9951.png<br>test\PVD\gray_9951.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F274 | gray_9952.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9952.png<br>validation\PVD\gray_9952.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F275 | gray_9953.png | BPCS, PVD | train | 2 | train\PVD\gray_9953.png<br>train\BPCS\gray_9953.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F276 | gray_9954.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9954.png<br>test\BPCS\gray_9954.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F277 | gray_9955.png | BPCS, PVD | test | 2 | test\PVD\gray_9955.png<br>test\BPCS\gray_9955.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F278 | gray_9956.png | BPCS, PVD | train | 2 | train\PVD\gray_9956.png<br>train\BPCS\gray_9956.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F279 | gray_9957.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9957.png<br>validation\BPCS\gray_9957.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F280 | gray_9958.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9958.png<br>validation\PVD\gray_9958.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F281 | gray_9959.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9959.png<br>validation\PVD\gray_9959.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F282 | gray_9960.png | BPCS, PVD | train | 2 | train\PVD\gray_9960.png<br>train\BPCS\gray_9960.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F283 | gray_9961.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9961.png<br>test\BPCS\gray_9961.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F284 | gray_9962.png | BPCS, PVD | train | 2 | train\PVD\gray_9962.png<br>train\BPCS\gray_9962.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F285 | gray_9964.png | BPCS, PVD | train | 2 | train\PVD\gray_9964.png<br>train\BPCS\gray_9964.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F286 | gray_9965.png | BPCS, PVD | test, validation | 2 | validation\PVD\gray_9965.png<br>test\BPCS\gray_9965.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F287 | gray_9967.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9967.png<br>test\BPCS\gray_9967.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F288 | gray_9968.png | BPCS, PVD | train | 2 | train\PVD\gray_9968.png<br>train\BPCS\gray_9968.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F289 | gray_9969.png | BPCS, PVD | train | 2 | train\PVD\gray_9969.png<br>train\BPCS\gray_9969.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F290 | gray_9970.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9970.png<br>validation\PVD\gray_9970.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F291 | gray_9971.png | BPCS, PVD | train | 2 | train\PVD\gray_9971.png<br>train\BPCS\gray_9971.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F292 | gray_9972.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9972.png<br>validation\BPCS\gray_9972.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F293 | gray_9973.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9973.png<br>test\PVD\gray_9973.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F294 | gray_9974.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9974.png<br>validation\PVD\gray_9974.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F295 | gray_9975.png | BPCS, PVD | train | 2 | train\PVD\gray_9975.png<br>train\BPCS\gray_9975.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F296 | gray_9976.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9976.png<br>test\BPCS\gray_9976.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F297 | gray_9977.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9977.png<br>validation\PVD\gray_9977.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F298 | gray_9978.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9978.png<br>test\BPCS\gray_9978.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F299 | gray_9979.png | BPCS, PVD | test, validation | 2 | validation\BPCS\gray_9979.png<br>test\PVD\gray_9979.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F300 | gray_9980.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9980.png<br>validation\PVD\gray_9980.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F301 | gray_9981.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9981.png<br>validation\BPCS\gray_9981.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F302 | gray_9982.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9982.png<br>validation\PVD\gray_9982.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F303 | gray_9983.png | BPCS, PVD | train | 2 | train\PVD\gray_9983.png<br>train\BPCS\gray_9983.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F304 | gray_9984.png | BPCS, PVD | test, validation | 2 | validation\BPCS\gray_9984.png<br>test\PVD\gray_9984.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F305 | gray_9985.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9985.png<br>test\BPCS\gray_9985.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F306 | gray_9986.png | BPCS, PVD | test | 2 | test\PVD\gray_9986.png<br>test\BPCS\gray_9986.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F307 | gray_9987.png | BPCS, PVD | train | 2 | train\PVD\gray_9987.png<br>train\BPCS\gray_9987.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F308 | gray_9988.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9988.png<br>test\PVD\gray_9988.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F309 | gray_9989.png | BPCS, PVD | train | 2 | train\PVD\gray_9989.png<br>train\BPCS\gray_9989.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F310 | gray_9990.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9990.png<br>validation\PVD\gray_9990.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F311 | gray_9991.png | BPCS, PVD | train | 2 | train\PVD\gray_9991.png<br>train\BPCS\gray_9991.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F312 | gray_9992.png | BPCS, PVD | train | 2 | train\PVD\gray_9992.png<br>train\BPCS\gray_9992.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F313 | gray_9993.png | BPCS, PVD | train | 2 | train\PVD\gray_9993.png<br>train\BPCS\gray_9993.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F314 | gray_9994.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9994.png<br>validation\BPCS\gray_9994.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F315 | gray_9995.png | BPCS, PVD | train | 2 | train\PVD\gray_9995.png<br>train\BPCS\gray_9995.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F316 | gray_9996.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9996.png<br>test\PVD\gray_9996.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F317 | gray_9997.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9997.png<br>validation\PVD\gray_9997.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F318 | gray_9998.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9998.png<br>validation\BPCS\gray_9998.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F319 | gray_9999.png | BPCS, PVD | train | 2 | train\PVD\gray_9999.png<br>train\BPCS\gray_9999.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F320 | pokemon_56.png | BPCS, PVD | test | 2 | test\PVD\pokemon_56.png<br>test\BPCS\pokemon_56.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F321 | pokemon_57.png | BPCS, PVD | train, validation | 2 | train\PVD\pokemon_57.png<br>validation\BPCS\pokemon_57.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F322 | pokemon_58.png | BPCS, PVD | test, train | 2 | train\BPCS\pokemon_58.png<br>test\PVD\pokemon_58.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F323 | pokemon_59.png | BPCS, PVD | train | 2 | train\PVD\pokemon_59.png<br>train\BPCS\pokemon_59.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F324 | pokemon_6-mega-x.png | BPCS, PVD | train | 2 | train\PVD\pokemon_6-mega-x.png<br>train\BPCS\pokemon_6-mega-x.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F325 | pokemon_6-mega-y.png | BPCS, PVD | train | 2 | train\PVD\pokemon_6-mega-y.png<br>train\BPCS\pokemon_6-mega-y.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F326 | pokemon_6.png | BPCS, PVD | train, validation | 2 | train\BPCS\pokemon_6.png<br>validation\PVD\pokemon_6.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F327 | pokemon_60.png | BPCS, PVD | train, validation | 2 | train\PVD\pokemon_60.png<br>validation\BPCS\pokemon_60.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F328 | pokemon_61.png | BPCS, PVD | train, validation | 2 | train\PVD\pokemon_61.png<br>validation\BPCS\pokemon_61.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F329 | pokemon_62.png | BPCS, PVD | test | 2 | test\PVD\pokemon_62.png<br>test\BPCS\pokemon_62.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F330 | pokemon_63.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_63.png<br>test\BPCS\pokemon_63.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F331 | pokemon_64.png | BPCS, PVD | train | 2 | train\PVD\pokemon_64.png<br>train\BPCS\pokemon_64.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F332 | pokemon_65-mega.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_65-mega.png<br>test\BPCS\pokemon_65-mega.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F333 | pokemon_65.png | BPCS, PVD | test, train | 2 | train\BPCS\pokemon_65.png<br>test\PVD\pokemon_65.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F334 | pokemon_66.png | BPCS, PVD | train | 2 | train\PVD\pokemon_66.png<br>train\BPCS\pokemon_66.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F335 | pokemon_67.png | BPCS, PVD | test, train | 2 | train\BPCS\pokemon_67.png<br>test\PVD\pokemon_67.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F336 | pokemon_68.png | BPCS, PVD | test, train | 2 | train\BPCS\pokemon_68.png<br>test\PVD\pokemon_68.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F337 | pokemon_69.png | BPCS, PVD | train, validation | 2 | train\BPCS\pokemon_69.png<br>validation\PVD\pokemon_69.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F338 | pokemon_7.png | BPCS, PVD | train, validation | 2 | train\PVD\pokemon_7.png<br>validation\BPCS\pokemon_7.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F339 | pokemon_70.png | BPCS, PVD | train | 2 | train\PVD\pokemon_70.png<br>train\BPCS\pokemon_70.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F340 | pokemon_71.png | BPCS, PVD | train | 2 | train\PVD\pokemon_71.png<br>train\BPCS\pokemon_71.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F341 | pokemon_72.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_72.png<br>test\BPCS\pokemon_72.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F342 | pokemon_73.png | BPCS, PVD | train, validation | 2 | train\BPCS\pokemon_73.png<br>validation\PVD\pokemon_73.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F343 | pokemon_74.png | BPCS, PVD | train | 2 | train\PVD\pokemon_74.png<br>train\BPCS\pokemon_74.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F344 | pokemon_76.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_76.png<br>test\BPCS\pokemon_76.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F345 | pokemon_77.png | BPCS, PVD | train | 2 | train\PVD\pokemon_77.png<br>train\BPCS\pokemon_77.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F346 | pokemon_78.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_78.png<br>test\BPCS\pokemon_78.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F347 | pokemon_8.png | BPCS, PVD | train | 2 | train\PVD\pokemon_8.png<br>train\BPCS\pokemon_8.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F348 | pokemon_80-mega.png | BPCS, PVD | train | 2 | train\PVD\pokemon_80-mega.png<br>train\BPCS\pokemon_80-mega.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F349 | pokemon_80.png | BPCS, PVD | train | 2 | train\PVD\pokemon_80.png<br>train\BPCS\pokemon_80.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F350 | pokemon_82.png | BPCS, PVD | test, train | 2 | train\BPCS\pokemon_82.png<br>test\PVD\pokemon_82.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F351 | pokemon_83.png | BPCS, PVD | train, validation | 2 | train\BPCS\pokemon_83.png<br>validation\PVD\pokemon_83.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F352 | pokemon_84.png | BPCS, PVD | train | 2 | train\PVD\pokemon_84.png<br>train\BPCS\pokemon_84.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F353 | pokemon_85.png | BPCS, PVD | test, validation | 2 | validation\BPCS\pokemon_85.png<br>test\PVD\pokemon_85.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F354 | pokemon_86.png | BPCS, PVD | test, validation | 2 | validation\BPCS\pokemon_86.png<br>test\PVD\pokemon_86.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F355 | pokemon_87.png | BPCS, PVD | test, train | 2 | train\BPCS\pokemon_87.png<br>test\PVD\pokemon_87.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F356 | pokemon_88.png | BPCS, PVD | train | 2 | train\PVD\pokemon_88.png<br>train\BPCS\pokemon_88.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F357 | pokemon_89.png | BPCS, PVD | train, validation | 2 | train\PVD\pokemon_89.png<br>validation\BPCS\pokemon_89.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F358 | pokemon_9-mega.png | BPCS, PVD | train | 2 | train\PVD\pokemon_9-mega.png<br>train\BPCS\pokemon_9-mega.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F359 | pokemon_9.png | BPCS, PVD | train | 2 | train\PVD\pokemon_9.png<br>train\BPCS\pokemon_9.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F360 | pokemon_90.png | BPCS, PVD | test, train | 2 | train\BPCS\pokemon_90.png<br>test\PVD\pokemon_90.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F361 | pokemon_91.png | BPCS, PVD | train, validation | 2 | train\PVD\pokemon_91.png<br>validation\BPCS\pokemon_91.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F362 | pokemon_92.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_92.png<br>test\BPCS\pokemon_92.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F363 | pokemon_93.png | BPCS, PVD | train, validation | 2 | train\PVD\pokemon_93.png<br>validation\BPCS\pokemon_93.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F364 | pokemon_94-mega.png | BPCS, PVD | train | 2 | train\PVD\pokemon_94-mega.png<br>train\BPCS\pokemon_94-mega.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F365 | pokemon_94.png | BPCS, PVD | test, validation | 2 | validation\BPCS\pokemon_94.png<br>test\PVD\pokemon_94.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F366 | pokemon_95.png | BPCS, PVD | train, validation | 2 | train\BPCS\pokemon_95.png<br>validation\PVD\pokemon_95.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F367 | pokemon_96.png | BPCS, PVD | test, train | 2 | train\BPCS\pokemon_96.png<br>test\PVD\pokemon_96.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F368 | pokemon_97.png | BPCS, PVD | train | 2 | train\PVD\pokemon_97.png<br>train\BPCS\pokemon_97.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F369 | pokemon_98.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_98.png<br>test\BPCS\pokemon_98.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |
| F370 | pokemon_99.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_99.png<br>test\BPCS\pokemon_99.png | Aday eşleşme: aynı dosya adı + pHash uzaklığı ≤ 6 bit; tek başına kesin kaynak kanıtı değildir |

### Eşleştirilemeyen/kuşkulu filename aileleri

| Filename anahtarı | Sınıflar | Splitler | Dosya sayısı | Dosyalar | Durum |
| --- | --- | --- | --- | --- | --- |
| 1 | full-color_0001.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0001.png<br>test\LSB\full-color_0001.png | Likely |
| 2 | full-color_0006.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0006.png<br>test\BPCS\full-color_0006.png | Likely |
| 3 | full-color_0007.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0007.png<br>test\BPCS\full-color_0007.png | Likely |
| 4 | full-color_0010.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0010.png<br>validation\LSB\full-color_0010.png | Likely |
| 5 | full-color_0011.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0011.png<br>validation\BPCS\full-color_0011.png | Likely |
| 6 | full-color_0013.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0013.png<br>validation\BPCS\full-color_0013.png | Likely |
| 7 | full-color_0018.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0018.png<br>test\BPCS\full-color_0018.png | Likely |
| 8 | full-color_0021.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0021.png<br>validation\LSB\full-color_0021.png | Likely |
| 9 | full-color_0023.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0023.png<br>validation\LSB\full-color_0023.png | Likely |
| 10 | full-color_0030.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0030.png<br>test\BPCS\full-color_0030.png | Likely |
| 11 | full-color_0031.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0031.png<br>validation\BPCS\full-color_0031.png | Likely |
| 12 | full-color_0032.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0032.png<br>validation\BPCS\full-color_0032.png | Likely |
| 13 | full-color_0034.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0034.png<br>validation\BPCS\full-color_0034.png | Likely |
| 14 | full-color_0036.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0036.png<br>test\LSB\full-color_0036.png | Likely |
| 15 | full-color_0038.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0038.png<br>test\LSB\full-color_0038.png | Likely |
| 16 | full-color_0040.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0040.png<br>validation\LSB\full-color_0040.png | Likely |
| 17 | full-color_0042.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0042.png<br>validation\BPCS\full-color_0042.png | Likely |
| 18 | full-color_0043.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0043.png<br>validation\LSB\full-color_0043.png | Likely |
| 19 | full-color_0044.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0044.png<br>test\LSB\full-color_0044.png | Likely |
| 20 | full-color_0098.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0098.png<br>test\LSB\full-color_0098.png | Likely |
| 21 | full-color_0099.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0099.png<br>test\BPCS\full-color_0099.png | Likely |
| 22 | full-color_0100.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0100.png<br>validation\LSB\full-color_0100.png | Likely |
| 23 | full-color_0107.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0107.png<br>test\BPCS\full-color_0107.png | Likely |
| 24 | full-color_0109.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0109.png<br>validation\BPCS\full-color_0109.png | Likely |
| 25 | full-color_0110.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0110.png<br>test\LSB\full-color_0110.png | Likely |
| 26 | full-color_0111.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0111.png<br>validation\LSB\full-color_0111.png | Likely |
| 27 | full-color_0113.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0113.png<br>validation\BPCS\full-color_0113.png | Likely |
| 28 | full-color_0114.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0114.png<br>validation\LSB\full-color_0114.png | Likely |
| 29 | full-color_0120.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0120.png<br>validation\LSB\full-color_0120.png | Likely |
| 30 | full-color_0121.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0121.png<br>test\LSB\full-color_0121.png | Likely |
| 31 | full-color_0123.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0123.png<br>test\BPCS\full-color_0123.png | Likely |
| 32 | full-color_0124.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0124.png<br>validation\BPCS\full-color_0124.png | Likely |
| 33 | full-color_0127.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0127.png<br>validation\LSB\full-color_0127.png | Likely |
| 34 | full-color_0130.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0130.png<br>validation\LSB\full-color_0130.png | Likely |
| 35 | full-color_0131.png | BPCS, LSB | train, validation | 2 | train\LSB\full-color_0131.png<br>validation\BPCS\full-color_0131.png | Likely |
| 36 | full-color_0132.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0132.png<br>test\BPCS\full-color_0132.png | Likely |
| 37 | full-color_0134.png | BPCS, LSB | test, validation | 2 | validation\BPCS\full-color_0134.png<br>test\LSB\full-color_0134.png | Likely |
| 38 | full-color_0138.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0138.png<br>validation\LSB\full-color_0138.png | Likely |
| 39 | full-color_0140.png | BPCS, LSB | test, validation | 2 | validation\BPCS\full-color_0140.png<br>test\LSB\full-color_0140.png | Likely |
| 40 | full-color_0141.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0141.png<br>test\LSB\full-color_0141.png | Likely |
| 41 | full-color_0143.png | BPCS, LSB | test, train | 2 | train\LSB\full-color_0143.png<br>test\BPCS\full-color_0143.png | Likely |
| 42 | full-color_0144.png | BPCS, LSB | train, validation | 2 | train\BPCS\full-color_0144.png<br>validation\LSB\full-color_0144.png | Likely |
| 43 | full-color_0145.png | BPCS, LSB | test, train | 2 | train\BPCS\full-color_0145.png<br>test\LSB\full-color_0145.png | Likely |
| 44 | gray_9779.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9779.png<br>test\PVD\gray_9779.png | Likely |
| 45 | gray_9780.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9780.png<br>test\BPCS\gray_9780.png | Likely |
| 46 | gray_9781.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9781.png<br>validation\PVD\gray_9781.png | Likely |
| 47 | gray_9782.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9782.png<br>test\PVD\gray_9782.png | Likely |
| 48 | gray_9785.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9785.png<br>test\BPCS\gray_9785.png | Likely |
| 49 | gray_9787.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9787.png<br>test\PVD\gray_9787.png | Likely |
| 50 | gray_9789.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9789.png<br>validation\PVD\gray_9789.png | Likely |
| 51 | gray_9791.png | BPCS, PVD | test, validation | 2 | validation\BPCS\gray_9791.png<br>test\PVD\gray_9791.png | Likely |
| 52 | gray_9792.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9792.png<br>test\BPCS\gray_9792.png | Likely |
| 53 | gray_9795.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9795.png<br>test\PVD\gray_9795.png | Likely |
| 54 | gray_9797.png | BPCS, PVD | test, validation | 2 | validation\BPCS\gray_9797.png<br>test\PVD\gray_9797.png | Likely |
| 55 | gray_9798.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9798.png<br>test\PVD\gray_9798.png | Likely |
| 56 | gray_9799.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9799.png<br>test\BPCS\gray_9799.png | Likely |
| 57 | gray_9800.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9800.png<br>validation\PVD\gray_9800.png | Likely |
| 58 | gray_9806.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9806.png<br>test\BPCS\gray_9806.png | Likely |
| 59 | gray_9807.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9807.png<br>validation\PVD\gray_9807.png | Likely |
| 60 | gray_9809.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9809.png<br>test\BPCS\gray_9809.png | Likely |
| 61 | gray_9813.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9813.png<br>test\PVD\gray_9813.png | Likely |
| 62 | gray_9818.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9818.png<br>validation\PVD\gray_9818.png | Likely |
| 63 | gray_9819.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9819.png<br>validation\PVD\gray_9819.png | Likely |
| 64 | gray_9820.png | BPCS, PVD | test, validation | 2 | validation\PVD\gray_9820.png<br>test\BPCS\gray_9820.png | Likely |
| 65 | gray_9823.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9823.png<br>test\BPCS\gray_9823.png | Likely |
| 66 | gray_9825.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9825.png<br>test\BPCS\gray_9825.png | Likely |
| 67 | gray_9826.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9826.png<br>validation\BPCS\gray_9826.png | Likely |
| 68 | gray_9827.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9827.png<br>test\PVD\gray_9827.png | Likely |
| 69 | gray_9831.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9831.png<br>test\BPCS\gray_9831.png | Likely |
| 70 | gray_9832.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9832.png<br>test\BPCS\gray_9832.png | Likely |
| 71 | gray_9843.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9843.png<br>test\PVD\gray_9843.png | Likely |
| 72 | gray_9845.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9845.png<br>validation\BPCS\gray_9845.png | Likely |
| 73 | gray_9846.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9846.png<br>test\BPCS\gray_9846.png | Likely |
| 74 | gray_9847.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9847.png<br>test\BPCS\gray_9847.png | Likely |
| 75 | gray_9849.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9849.png<br>test\PVD\gray_9849.png | Likely |
| 76 | gray_9850.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9850.png<br>validation\BPCS\gray_9850.png | Likely |
| 77 | gray_9851.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9851.png<br>validation\PVD\gray_9851.png | Likely |
| 78 | gray_9859.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9859.png<br>validation\PVD\gray_9859.png | Likely |
| 79 | gray_9860.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9860.png<br>validation\BPCS\gray_9860.png | Likely |
| 80 | gray_9864.png | BPCS, PVD | test, validation | 2 | validation\PVD\gray_9864.png<br>test\BPCS\gray_9864.png | Likely |
| 81 | gray_9866.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9866.png<br>validation\PVD\gray_9866.png | Likely |
| 82 | gray_9867.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9867.png<br>validation\PVD\gray_9867.png | Likely |
| 83 | gray_9869.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9869.png<br>test\PVD\gray_9869.png | Likely |
| 84 | gray_9870.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9870.png<br>test\BPCS\gray_9870.png | Likely |
| 85 | gray_9871.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9871.png<br>validation\BPCS\gray_9871.png | Likely |
| 86 | gray_9874.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9874.png<br>validation\PVD\gray_9874.png | Likely |
| 87 | gray_9876.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9876.png<br>validation\PVD\gray_9876.png | Belirsiz: filename çakışması / pHash uzak |
| 88 | gray_9877.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9877.png<br>test\BPCS\gray_9877.png | Likely |
| 89 | gray_9878.png | BPCS, PVD | test, validation | 2 | validation\PVD\gray_9878.png<br>test\BPCS\gray_9878.png | Likely |
| 90 | gray_9882.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9882.png<br>test\BPCS\gray_9882.png | Likely |
| 91 | gray_9883.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9883.png<br>validation\BPCS\gray_9883.png | Likely |
| 92 | gray_9884.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9884.png<br>validation\BPCS\gray_9884.png | Likely |
| 93 | gray_9885.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9885.png<br>validation\PVD\gray_9885.png | Likely |
| 94 | gray_9890.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9890.png<br>test\BPCS\gray_9890.png | Likely |
| 95 | gray_9892.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9892.png<br>test\PVD\gray_9892.png | Likely |
| 96 | gray_9893.png | BPCS, PVD | test, validation | 2 | validation\PVD\gray_9893.png<br>test\BPCS\gray_9893.png | Likely |
| 97 | gray_9894.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9894.png<br>test\PVD\gray_9894.png | Likely |
| 98 | gray_9895.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9895.png<br>test\PVD\gray_9895.png | Likely |
| 99 | gray_9896.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9896.png<br>validation\BPCS\gray_9896.png | Likely |
| 100 | gray_9897.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9897.png<br>validation\PVD\gray_9897.png | Likely |
| 101 | gray_9898.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9898.png<br>validation\BPCS\gray_9898.png | Likely |
| 102 | gray_9901.png | BPCS, PVD | test, validation | 2 | validation\PVD\gray_9901.png<br>test\BPCS\gray_9901.png | Likely |
| 103 | gray_9903.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9903.png<br>validation\BPCS\gray_9903.png | Likely |
| 104 | gray_9909.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9909.png<br>test\PVD\gray_9909.png | Likely |
| 105 | gray_9913.png | BPCS, PVD | test, validation | 2 | validation\BPCS\gray_9913.png<br>test\PVD\gray_9913.png | Likely |
| 106 | gray_9917.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9917.png<br>validation\PVD\gray_9917.png | Likely |
| 107 | gray_9920.png | BPCS, PVD | test, validation | 2 | validation\PVD\gray_9920.png<br>test\BPCS\gray_9920.png | Likely |
| 108 | gray_9922.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9922.png<br>test\BPCS\gray_9922.png | Likely |
| 109 | gray_9923.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9923.png<br>validation\BPCS\gray_9923.png | Likely |
| 110 | gray_9926.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9926.png<br>test\BPCS\gray_9926.png | Likely |
| 111 | gray_9927.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9927.png<br>validation\PVD\gray_9927.png | Likely |
| 112 | gray_9930.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9930.png<br>validation\BPCS\gray_9930.png | Likely |
| 113 | gray_9934.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9934.png<br>validation\BPCS\gray_9934.png | Belirsiz: filename çakışması / pHash uzak |
| 114 | gray_9935.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9935.png<br>validation\BPCS\gray_9935.png | Likely |
| 115 | gray_9936.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9936.png<br>test\BPCS\gray_9936.png | Likely |
| 116 | gray_9938.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9938.png<br>validation\BPCS\gray_9938.png | Likely |
| 117 | gray_9941.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9941.png<br>validation\PVD\gray_9941.png | Likely |
| 118 | gray_9943.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9943.png<br>validation\BPCS\gray_9943.png | Likely |
| 119 | gray_9945.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9945.png<br>validation\BPCS\gray_9945.png | Likely |
| 120 | gray_9946.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9946.png<br>test\PVD\gray_9946.png | Likely |
| 121 | gray_9947.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9947.png<br>test\PVD\gray_9947.png | Likely |
| 122 | gray_9949.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9949.png<br>test\PVD\gray_9949.png | Likely |
| 123 | gray_9951.png | BPCS, PVD | test, validation | 2 | validation\BPCS\gray_9951.png<br>test\PVD\gray_9951.png | Likely |
| 124 | gray_9952.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9952.png<br>validation\PVD\gray_9952.png | Likely |
| 125 | gray_9954.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9954.png<br>test\BPCS\gray_9954.png | Likely |
| 126 | gray_9957.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9957.png<br>validation\BPCS\gray_9957.png | Likely |
| 127 | gray_9958.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9958.png<br>validation\PVD\gray_9958.png | Likely |
| 128 | gray_9959.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9959.png<br>validation\PVD\gray_9959.png | Likely |
| 129 | gray_9961.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9961.png<br>test\BPCS\gray_9961.png | Likely |
| 130 | gray_9965.png | BPCS, PVD | test, validation | 2 | validation\PVD\gray_9965.png<br>test\BPCS\gray_9965.png | Likely |
| 131 | gray_9966.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9966.png<br>validation\BPCS\gray_9966.png | Belirsiz: filename çakışması / pHash uzak |
| 132 | gray_9967.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9967.png<br>test\BPCS\gray_9967.png | Likely |
| 133 | gray_9970.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9970.png<br>validation\PVD\gray_9970.png | Likely |
| 134 | gray_9972.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9972.png<br>validation\BPCS\gray_9972.png | Likely |
| 135 | gray_9973.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9973.png<br>test\PVD\gray_9973.png | Likely |
| 136 | gray_9974.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9974.png<br>validation\PVD\gray_9974.png | Likely |
| 137 | gray_9976.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9976.png<br>test\BPCS\gray_9976.png | Likely |
| 138 | gray_9977.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9977.png<br>validation\PVD\gray_9977.png | Likely |
| 139 | gray_9978.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9978.png<br>test\BPCS\gray_9978.png | Likely |
| 140 | gray_9979.png | BPCS, PVD | test, validation | 2 | validation\BPCS\gray_9979.png<br>test\PVD\gray_9979.png | Likely |
| 141 | gray_9980.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9980.png<br>validation\PVD\gray_9980.png | Likely |
| 142 | gray_9981.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9981.png<br>validation\BPCS\gray_9981.png | Likely |
| 143 | gray_9982.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9982.png<br>validation\PVD\gray_9982.png | Likely |
| 144 | gray_9984.png | BPCS, PVD | test, validation | 2 | validation\BPCS\gray_9984.png<br>test\PVD\gray_9984.png | Likely |
| 145 | gray_9985.png | BPCS, PVD | test, train | 2 | train\PVD\gray_9985.png<br>test\BPCS\gray_9985.png | Likely |
| 146 | gray_9988.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9988.png<br>test\PVD\gray_9988.png | Likely |
| 147 | gray_9990.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9990.png<br>validation\PVD\gray_9990.png | Likely |
| 148 | gray_9994.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9994.png<br>validation\BPCS\gray_9994.png | Likely |
| 149 | gray_9996.png | BPCS, PVD | test, train | 2 | train\BPCS\gray_9996.png<br>test\PVD\gray_9996.png | Likely |
| 150 | gray_9997.png | BPCS, PVD | train, validation | 2 | train\BPCS\gray_9997.png<br>validation\PVD\gray_9997.png | Likely |
| 151 | gray_9998.png | BPCS, PVD | train, validation | 2 | train\PVD\gray_9998.png<br>validation\BPCS\gray_9998.png | Likely |
| 152 | pokemon_57.png | BPCS, PVD | train, validation | 2 | train\PVD\pokemon_57.png<br>validation\BPCS\pokemon_57.png | Likely |
| 153 | pokemon_58.png | BPCS, PVD | test, train | 2 | train\BPCS\pokemon_58.png<br>test\PVD\pokemon_58.png | Likely |
| 154 | pokemon_6.png | BPCS, PVD | train, validation | 2 | train\BPCS\pokemon_6.png<br>validation\PVD\pokemon_6.png | Likely |
| 155 | pokemon_60.png | BPCS, PVD | train, validation | 2 | train\PVD\pokemon_60.png<br>validation\BPCS\pokemon_60.png | Likely |
| 156 | pokemon_61.png | BPCS, PVD | train, validation | 2 | train\PVD\pokemon_61.png<br>validation\BPCS\pokemon_61.png | Likely |
| 157 | pokemon_63.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_63.png<br>test\BPCS\pokemon_63.png | Likely |
| 158 | pokemon_65-mega.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_65-mega.png<br>test\BPCS\pokemon_65-mega.png | Likely |
| 159 | pokemon_65.png | BPCS, PVD | test, train | 2 | train\BPCS\pokemon_65.png<br>test\PVD\pokemon_65.png | Likely |
| 160 | pokemon_67.png | BPCS, PVD | test, train | 2 | train\BPCS\pokemon_67.png<br>test\PVD\pokemon_67.png | Likely |
| 161 | pokemon_68.png | BPCS, PVD | test, train | 2 | train\BPCS\pokemon_68.png<br>test\PVD\pokemon_68.png | Likely |
| 162 | pokemon_69.png | BPCS, PVD | train, validation | 2 | train\BPCS\pokemon_69.png<br>validation\PVD\pokemon_69.png | Likely |
| 163 | pokemon_7.png | BPCS, PVD | train, validation | 2 | train\PVD\pokemon_7.png<br>validation\BPCS\pokemon_7.png | Likely |
| 164 | pokemon_72.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_72.png<br>test\BPCS\pokemon_72.png | Likely |
| 165 | pokemon_73.png | BPCS, PVD | train, validation | 2 | train\BPCS\pokemon_73.png<br>validation\PVD\pokemon_73.png | Likely |
| 166 | pokemon_75.png | BPCS, PVD | train, validation | 2 | train\PVD\pokemon_75.png<br>validation\BPCS\pokemon_75.png | Belirsiz: filename çakışması / pHash uzak |
| 167 | pokemon_76.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_76.png<br>test\BPCS\pokemon_76.png | Likely |
| 168 | pokemon_78.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_78.png<br>test\BPCS\pokemon_78.png | Likely |
| 169 | pokemon_79.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_79.png<br>test\BPCS\pokemon_79.png | Belirsiz: filename çakışması / pHash uzak |
| 170 | pokemon_81.png | BPCS, PVD | train, validation | 2 | train\PVD\pokemon_81.png<br>validation\BPCS\pokemon_81.png | Belirsiz: filename çakışması / pHash uzak |
| 171 | pokemon_82.png | BPCS, PVD | test, train | 2 | train\BPCS\pokemon_82.png<br>test\PVD\pokemon_82.png | Likely |
| 172 | pokemon_83.png | BPCS, PVD | train, validation | 2 | train\BPCS\pokemon_83.png<br>validation\PVD\pokemon_83.png | Likely |
| 173 | pokemon_85.png | BPCS, PVD | test, validation | 2 | validation\BPCS\pokemon_85.png<br>test\PVD\pokemon_85.png | Likely |
| 174 | pokemon_86.png | BPCS, PVD | test, validation | 2 | validation\BPCS\pokemon_86.png<br>test\PVD\pokemon_86.png | Likely |
| 175 | pokemon_87.png | BPCS, PVD | test, train | 2 | train\BPCS\pokemon_87.png<br>test\PVD\pokemon_87.png | Likely |
| 176 | pokemon_89.png | BPCS, PVD | train, validation | 2 | train\PVD\pokemon_89.png<br>validation\BPCS\pokemon_89.png | Likely |
| 177 | pokemon_90.png | BPCS, PVD | test, train | 2 | train\BPCS\pokemon_90.png<br>test\PVD\pokemon_90.png | Likely |
| 178 | pokemon_91.png | BPCS, PVD | train, validation | 2 | train\PVD\pokemon_91.png<br>validation\BPCS\pokemon_91.png | Likely |
| 179 | pokemon_92.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_92.png<br>test\BPCS\pokemon_92.png | Likely |
| 180 | pokemon_93.png | BPCS, PVD | train, validation | 2 | train\PVD\pokemon_93.png<br>validation\BPCS\pokemon_93.png | Likely |
| 181 | pokemon_94.png | BPCS, PVD | test, validation | 2 | validation\BPCS\pokemon_94.png<br>test\PVD\pokemon_94.png | Likely |
| 182 | pokemon_95.png | BPCS, PVD | train, validation | 2 | train\BPCS\pokemon_95.png<br>validation\PVD\pokemon_95.png | Likely |
| 183 | pokemon_96.png | BPCS, PVD | test, train | 2 | train\BPCS\pokemon_96.png<br>test\PVD\pokemon_96.png | Likely |
| 184 | pokemon_98.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_98.png<br>test\BPCS\pokemon_98.png | Likely |
| 185 | pokemon_99.png | BPCS, PVD | test, train | 2 | train\PVD\pokemon_99.png<br>test\BPCS\pokemon_99.png | Likely |

## 4. Boyut önyargısı baseline değerlendirmesi

Train’de Random Forest (400 ağaç; class_weight=balanced) eğitildi, testte CLEAN (0) ve stego (1) ayrımı yapıldı. Özellikler yalnızca dosya boyutu (KB), genişlik ve yüksekliktir. Sınıf dengesine karşı Accuracy yanında macro F1 ve stego F1 raporlanmıştır.

| Metrik | Değer |
| --- | --- |
| Accuracy | 0.7364 |
| Macro F1 | 0.6497 |
| Stego F1 | 0.8239 |

Confusion matrix (satır gerçek, sütun tahmin; sıra CLEAN, stego):

| Gerçek \ Tahmin | CLEAN | stego |
| --- | --- | --- |
| CLEAN | 68 | 76 |
| stego | 74 | 351 |

Ağırlıklandırma model eğitiminde uygulanmıştır; macro F1 sınıfları eşit ağırlıklandırarak dengesiz test desteğinin etkisini azaltır. Boyut-only skorları sınıflar arasında sistematik dosya boyutu/çözünürlük farkı bulunduğunu gösterebilir, fakat piksel tabanlı steganaliz başarısı değildir.

## 5. Yorum ve öneriler

- MD5 ile aynı byte içeriği farklı splitlerde bulunan dosyalar kesin içerik sızıntısıdır; bunları sonraki yeniden bölümlendirmede aynı splitte tutun.
- Filename ve pHash bulguları kaynak adayıdır; pHash eşik yakınlığı aynı kaynak dosyanın türevi olduğunu kanıtlamaz. Orijinal üretim manifesti varsa onunla doğrulayın.
- CLEAN/stego sınıf çiftleri için kaynak ailesi bazlı grup bölmesi uygulayın; splitler arası kaynak örtüşmesini pHash ve MD5 ile yeniden doğrulayın.
- Bu çalışma veri setini yeniden bölmez, dosya taşımaz ve değiştirmez.
