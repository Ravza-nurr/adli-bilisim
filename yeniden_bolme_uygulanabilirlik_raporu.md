# Yeniden Bölme Uygulanabilirlik Analizi

Kök klasör: `C:\Users\ravza\Downloads\DATASET_SPLIT-20260302T083826Z-1-001\DATASET_SPLIT`

İncelenen okunabilir görsel: **3795**. Bağlantı eşikleri: aynı MD5 = kesin byte eşitliği; aynı case-insensitive dosya adı ve pHash Hamming uzaklığı ≤6/64 = olası görsel kaynak ilişkisi. pHash bağlantıları kaynak kimliğini kanıtlamaz; plan bunları ihtiyatlı biçimde aynı grupta tutar.

## Gruplama yöntemi ve kanıt düzeyleri

MD5 ile kurulan kesin kenar sayısı: **33** (farklı splitlerde MD5 yinelenen gruplar ayrıca ilk raporda 17 olarak doğrulanmıştı). Aynı dosya adı+pHash eşiği ile kurulan aday kenar: **374**; aynı ada sahip çiftlerde hesaplanan pHash karşılaştırması: **793**.
Dosyalar bağlantılı bileşenler halinde gruplandı. Bir bileşen içindeki her dosya tek splitte kalacak şekilde planlandı. Tek başına aynı dosya adı eşitliği gruplamaya yeterli sayılmadı; pHash eşiğini karşılamayan ad çakışmaları ayrı kaldı.

### Mevcut split dağılımı
| Split | Toplam | CLEAN | LSB | PVD | BPCS |
| --- | --- | --- | --- | --- | --- |
| train | 2656 | 672 | 672 | 640 | 672 |
| validation | 570 | 144 | 144 | 138 | 144 |
| test | 569 | 144 | 144 | 137 | 144 |

### Çok dosyalı kaynak grupları ve önerilen split
| Grup | Görsel | Sınıf adetleri | Mevcut split(ler) | Planlanan split | Kanıt seviyesi | Dosyalar |
| --- | --- | --- | --- | --- | --- | --- |
| G0004 | 2 | CLEAN:2 | train, validation | test | filename+pHash olası | train\CLEAN\CLEAN_00005.png<br>validation\CLEAN\CLEAN_00005.png |
| G0008 | 2 | CLEAN:2 | test, train | test | filename+pHash olası | train\CLEAN\CLEAN_00009.png<br>test\CLEAN\CLEAN_00009.png |
| G0014 | 3 | CLEAN:3 | test, train, validation | validation | filename+pHash olası | train\CLEAN\CLEAN_00015.png<br>validation\CLEAN\CLEAN_00015.png<br>test\CLEAN\CLEAN_00015.png |
| G0034 | 2 | CLEAN:2 | test, train | validation | filename+pHash olası | train\CLEAN\CLEAN_00035.png<br>test\CLEAN\CLEAN_00035.png |
| G0038 | 2 | CLEAN:2 | train, validation | test | filename+pHash olası | train\CLEAN\CLEAN_00039.png<br>validation\CLEAN\CLEAN_00039.png |
| G0060 | 2 | CLEAN:2 | test, train | test | filename+pHash olası | train\CLEAN\CLEAN_00061.png<br>test\CLEAN\CLEAN_00061.png |
| G0084 | 3 | CLEAN:3 | test, train, validation | test | filename+pHash olası | train\CLEAN\CLEAN_00085.png<br>validation\CLEAN\CLEAN_00085.png<br>test\CLEAN\CLEAN_00085.png |
| G0088 | 2 | CLEAN:2 | test, train | validation | filename+pHash olası | train\CLEAN\CLEAN_00089.png<br>test\CLEAN\CLEAN_00089.png |
| G0096 | 2 | CLEAN:2 | test, train | test | filename+pHash olası | train\CLEAN\CLEAN_00097.png<br>test\CLEAN\CLEAN_00097.png |
| G0099 | 2 | CLEAN:2 | test, train | validation | filename+pHash olası | train\CLEAN\CLEAN_00100.png<br>test\CLEAN\CLEAN_00100.png |
| G0103 | 2 | CLEAN:2 | train, validation | validation | filename+pHash olası | train\CLEAN\CLEAN_00104.png<br>validation\CLEAN\CLEAN_00104.png |
| G0128 | 2 | CLEAN:2 | test, train | test | filename+pHash olası | train\CLEAN\CLEAN_00129.png<br>test\CLEAN\CLEAN_00129.png |
| G0129 | 2 | CLEAN:2 | train, validation | validation | filename+pHash olası | train\CLEAN\CLEAN_00130.png<br>validation\CLEAN\CLEAN_00130.png |
| G0847 | 2 | LSB:1, BPCS:1 | test, train | validation | filename+pHash olası | train\LSB\full-color_0006.png<br>test\BPCS\full-color_0006.png |
| G0848 | 2 | LSB:1, BPCS:1 | test, train | test | filename+pHash olası | train\LSB\full-color_0007.png<br>test\BPCS\full-color_0007.png |
| G0849 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0008.png<br>train\BPCS\full-color_0008.png |
| G0850 | 2 | LSB:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\LSB\full-color_0011.png<br>validation\BPCS\full-color_0011.png |
| G0851 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0012.png<br>train\BPCS\full-color_0012.png |
| G0852 | 2 | LSB:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\LSB\full-color_0013.png<br>validation\BPCS\full-color_0013.png |
| G0853 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0015.png<br>train\BPCS\full-color_0015.png |
| G0854 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0016.png<br>train\BPCS\full-color_0016.png |
| G0855 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0017.png<br>train\BPCS\full-color_0017.png |
| G0856 | 2 | LSB:1, BPCS:1 | test, train | test | filename+pHash olası | train\LSB\full-color_0018.png<br>test\BPCS\full-color_0018.png |
| G0857 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0019.png<br>train\BPCS\full-color_0019.png |
| G0858 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0020.png<br>train\BPCS\full-color_0020.png |
| G0859 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0022.png<br>train\BPCS\full-color_0022.png |
| G0860 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0024.png<br>train\BPCS\full-color_0024.png |
| G0861 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0025.png<br>train\BPCS\full-color_0025.png |
| G0862 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0026.png<br>train\BPCS\full-color_0026.png |
| G0863 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0027.png<br>train\BPCS\full-color_0027.png |
| G0864 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0028.png<br>train\BPCS\full-color_0028.png |
| G0865 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0029.png<br>train\BPCS\full-color_0029.png |
| G0866 | 2 | LSB:1, BPCS:1 | test, train | test | filename+pHash olası | train\LSB\full-color_0030.png<br>test\BPCS\full-color_0030.png |
| G0867 | 2 | LSB:1, BPCS:1 | train, validation | test | filename+pHash olası | train\LSB\full-color_0031.png<br>validation\BPCS\full-color_0031.png |
| G0868 | 2 | LSB:1, BPCS:1 | train, validation | test | filename+pHash olası | train\LSB\full-color_0032.png<br>validation\BPCS\full-color_0032.png |
| G0869 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0033.png<br>train\BPCS\full-color_0033.png |
| G0870 | 2 | LSB:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\LSB\full-color_0034.png<br>validation\BPCS\full-color_0034.png |
| G0871 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0039.png<br>train\BPCS\full-color_0039.png |
| G0872 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0041.png<br>train\BPCS\full-color_0041.png |
| G0873 | 2 | LSB:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\LSB\full-color_0042.png<br>validation\BPCS\full-color_0042.png |
| G0874 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0096.png<br>train\BPCS\full-color_0096.png |
| G0875 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0097.png<br>train\BPCS\full-color_0097.png |
| G0876 | 2 | LSB:1, BPCS:1 | test, train | validation | filename+pHash olası | train\LSB\full-color_0099.png<br>test\BPCS\full-color_0099.png |
| G0877 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0101.png<br>train\BPCS\full-color_0101.png |
| G0878 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0102.png<br>train\BPCS\full-color_0102.png |
| G0879 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0103.png<br>train\BPCS\full-color_0103.png |
| G0880 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0104.png<br>train\BPCS\full-color_0104.png |
| G0881 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0106.png<br>train\BPCS\full-color_0106.png |
| G0882 | 2 | LSB:1, BPCS:1 | test, train | validation | filename+pHash olası | train\LSB\full-color_0107.png<br>test\BPCS\full-color_0107.png |
| G0883 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0108.png<br>train\BPCS\full-color_0108.png |
| G0884 | 2 | LSB:1, BPCS:1 | train, validation | test | filename+pHash olası | train\LSB\full-color_0109.png<br>validation\BPCS\full-color_0109.png |
| G0885 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0112.png<br>train\BPCS\full-color_0112.png |
| G0886 | 2 | LSB:1, BPCS:1 | train, validation | test | filename+pHash olası | train\LSB\full-color_0113.png<br>validation\BPCS\full-color_0113.png |
| G0887 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0115.png<br>train\BPCS\full-color_0115.png |
| G0888 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0116.png<br>train\BPCS\full-color_0116.png |
| G0889 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0117.png<br>train\BPCS\full-color_0117.png |
| G0890 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0118.png<br>train\BPCS\full-color_0118.png |
| G0891 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0119.png<br>train\BPCS\full-color_0119.png |
| G0892 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0122.png<br>train\BPCS\full-color_0122.png |
| G0893 | 2 | LSB:1, BPCS:1 | test, train | test | filename+pHash olası | train\LSB\full-color_0123.png<br>test\BPCS\full-color_0123.png |
| G0894 | 2 | LSB:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\LSB\full-color_0124.png<br>validation\BPCS\full-color_0124.png |
| G0895 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0125.png<br>train\BPCS\full-color_0125.png |
| G0896 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0126.png<br>train\BPCS\full-color_0126.png |
| G0897 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0129.png<br>train\BPCS\full-color_0129.png |
| G0898 | 2 | LSB:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\LSB\full-color_0131.png<br>validation\BPCS\full-color_0131.png |
| G0899 | 2 | LSB:1, BPCS:1 | test, train | test | filename+pHash olası | train\LSB\full-color_0132.png<br>test\BPCS\full-color_0132.png |
| G0900 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0133.png<br>train\BPCS\full-color_0133.png |
| G0901 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0135.png<br>train\BPCS\full-color_0135.png |
| G0902 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0136.png<br>train\BPCS\full-color_0136.png |
| G0903 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0137.png<br>train\BPCS\full-color_0137.png |
| G0904 | 2 | LSB:1, BPCS:1 | train | test | filename+pHash olası | train\LSB\full-color_0139.png<br>train\BPCS\full-color_0139.png |
| G0905 | 2 | LSB:1, BPCS:1 | train | validation | filename+pHash olası | train\LSB\full-color_0142.png<br>train\BPCS\full-color_0142.png |
| G0906 | 2 | LSB:1, BPCS:1 | test, train | validation | filename+pHash olası | train\LSB\full-color_0143.png<br>test\BPCS\full-color_0143.png |
| G1406 | 2 | PVD:2 | train | test | MD5 kesin | train\PVD\android-icon_3513.png<br>train\PVD\android-icon_3580.png |
| G1481 | 2 | PVD:2 | train, validation | validation | MD5 kesin | train\PVD\android-icon_7469.png<br>validation\PVD\android-icon_7496.png |
| G1485 | 2 | PVD:2 | train | test | MD5 kesin | train\PVD\android-icon_7474.png<br>train\PVD\android-icon_7505.png |
| G1488 | 2 | PVD:2 | train | test | MD5 kesin | train\PVD\android-icon_7478.png<br>train\PVD\android-icon_7502.png |
| G1490 | 2 | PVD:2 | train | validation | MD5 kesin | train\PVD\android-icon_7480.png<br>train\PVD\android-icon_7493.png |
| G1493 | 2 | PVD:2 | test, train | validation | MD5 kesin | train\PVD\android-icon_7483.png<br>test\PVD\android-icon_7475.png |
| G1499 | 2 | PVD:2 | test, train | train | MD5 kesin | train\PVD\android-icon_7491.png<br>test\PVD\android-icon_7473.png |
| G1522 | 2 | PVD:2 | train | test | MD5 kesin | train\PVD\full-color_00951.png<br>train\PVD\full-color_2-00951.png |
| G1523 | 2 | PVD:2 | train | validation | MD5 kesin | train\PVD\full-color_00952.png<br>train\PVD\full-color_2-00952.png |
| G1524 | 2 | PVD:2 | test, train | validation | MD5 kesin | train\PVD\full-color_00953.png<br>test\PVD\full-color_2-00953.png |
| G1525 | 2 | PVD:2 | train | validation | MD5 kesin | train\PVD\full-color_00955.png<br>train\PVD\full-color_2-00955.png |
| G1526 | 2 | PVD:2 | train | train | MD5 kesin | train\PVD\full-color_00956.png<br>train\PVD\full-color_2-00956.png |
| G1527 | 2 | PVD:2 | train | test | MD5 kesin | train\PVD\full-color_00958.png<br>train\PVD\full-color_2-00958.png |
| G1528 | 2 | PVD:2 | test, train | test | MD5 kesin | train\PVD\full-color_00959.png<br>test\PVD\full-color_2-00959.png |
| G1563 | 2 | PVD:2 | test, train | validation | MD5 kesin | train\PVD\full-color_2-00950.png<br>test\PVD\full-color_00950.png |
| G1564 | 2 | PVD:2 | train, validation | test | MD5 kesin | train\PVD\full-color_2-00954.png<br>validation\PVD\full-color_00954.png |
| G1601 | 2 | PVD:2 | train | validation | MD5 kesin | train\PVD\full-color_3-00981.png<br>train\PVD\full-color_4-00981.png |
| G1609 | 2 | PVD:2 | train | train | MD5 kesin | train\PVD\full-color_4-00969.png<br>train\PVD\full-color_5-00969.png |
| G1610 | 2 | PVD:2 | train | train | MD5 kesin | train\PVD\full-color_4-00971.png<br>train\PVD\full-color_5-00971.png |
| G1611 | 2 | PVD:2 | train | train | MD5 kesin | train\PVD\full-color_4-00972.png<br>train\PVD\full-color_5-00972.png |
| G1612 | 2 | PVD:2 | test, train | train | MD5 kesin | train\PVD\full-color_4-00975.png<br>test\PVD\full-color_3-00975.png |
| G1613 | 2 | PVD:2 | test, train | test | MD5 kesin | train\PVD\full-color_4-00976.png<br>test\PVD\full-color_3-00976.png |
| G1614 | 2 | PVD:2 | train | train | MD5 kesin | train\PVD\full-color_4-00978.png<br>train\PVD\full-color_5-00978.png |
| G1615 | 2 | PVD:2 | test, train | validation | MD5 kesin | train\PVD\full-color_4-00979.png<br>test\PVD\full-color_3-00979.png |
| G1616 | 2 | PVD:2 | train, validation | test | MD5 kesin | train\PVD\full-color_4-00980.png<br>validation\PVD\full-color_3-00980.png |
| G1618 | 2 | PVD:2 | train | validation | MD5 kesin | train\PVD\full-color_5-00967.png<br>train\PVD\full-color_6-00967.png |
| G1619 | 2 | PVD:2 | train, validation | train | MD5 kesin | train\PVD\full-color_5-00973.png<br>validation\PVD\full-color_4-00973.png |
| G1620 | 2 | PVD:2 | train, validation | test | MD5 kesin | train\PVD\full-color_5-00974.png<br>validation\PVD\full-color_4-00974.png |
| G1622 | 2 | PVD:2 | train, validation | validation | MD5 kesin | train\PVD\full-color_5-00977.png<br>validation\PVD\full-color_4-00977.png |
| G1626 | 2 | PVD:2 | train, validation | validation | MD5 kesin | train\PVD\full-color_6-00966.png<br>validation\PVD\full-color_5-00966.png |
| G1627 | 2 | PVD:2 | test, train | test | MD5 kesin | train\PVD\full-color_6-00968.png<br>test\PVD\full-color_5-00968.png |
| G1634 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9778.png<br>train\BPCS\gray_9778.png |
| G1636 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\PVD\gray_9780.png<br>test\BPCS\gray_9780.png |
| G1637 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9783.png<br>train\BPCS\gray_9783.png |
| G1638 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9784.png<br>train\BPCS\gray_9784.png |
| G1639 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\gray_9785.png<br>test\BPCS\gray_9785.png |
| G1641 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9788.png<br>train\BPCS\gray_9788.png |
| G1642 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9790.png<br>train\BPCS\gray_9790.png |
| G1643 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\gray_9792.png<br>test\BPCS\gray_9792.png |
| G1644 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9793.png<br>train\BPCS\gray_9793.png |
| G1645 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9794.png<br>train\BPCS\gray_9794.png |
| G1646 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9796.png<br>train\BPCS\gray_9796.png |
| G1647 | 2 | PVD:1, BPCS:1 | test, train | train | filename+pHash olası | train\PVD\gray_9799.png<br>test\BPCS\gray_9799.png |
| G1648 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9802.png<br>train\BPCS\gray_9802.png |
| G1649 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9803.png<br>train\BPCS\gray_9803.png |
| G1650 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9804.png<br>train\BPCS\gray_9804.png |
| G1651 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9805.png<br>train\BPCS\gray_9805.png |
| G1652 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\gray_9806.png<br>test\BPCS\gray_9806.png |
| G1653 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9808.png<br>train\BPCS\gray_9808.png |
| G1654 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\gray_9809.png<br>test\BPCS\gray_9809.png |
| G1656 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9810.png<br>train\BPCS\gray_9810.png |
| G1657 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9811.png<br>train\BPCS\gray_9811.png |
| G1658 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9812.png<br>train\BPCS\gray_9812.png |
| G1659 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9814.png<br>train\BPCS\gray_9814.png |
| G1660 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9815.png<br>train\BPCS\gray_9815.png |
| G1661 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9816.png<br>train\BPCS\gray_9816.png |
| G1662 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9817.png<br>train\BPCS\gray_9817.png |
| G1664 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9822.png<br>train\BPCS\gray_9822.png |
| G1665 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\gray_9823.png<br>test\BPCS\gray_9823.png |
| G1666 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9824.png<br>train\BPCS\gray_9824.png |
| G1667 | 2 | PVD:1, BPCS:1 | test, train | train | filename+pHash olası | train\PVD\gray_9825.png<br>test\BPCS\gray_9825.png |
| G1668 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\PVD\gray_9826.png<br>validation\BPCS\gray_9826.png |
| G1669 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9828.png<br>train\BPCS\gray_9828.png |
| G1671 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9830.png<br>train\BPCS\gray_9830.png |
| G1672 | 2 | PVD:1, BPCS:1 | test, train | train | filename+pHash olası | train\PVD\gray_9831.png<br>test\BPCS\gray_9831.png |
| G1673 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\PVD\gray_9832.png<br>test\BPCS\gray_9832.png |
| G1674 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9833.png<br>train\BPCS\gray_9833.png |
| G1675 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9834.png<br>train\BPCS\gray_9834.png |
| G1676 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9835.png<br>train\BPCS\gray_9835.png |
| G1677 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9836.png<br>train\BPCS\gray_9836.png |
| G1679 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9844.png<br>train\BPCS\gray_9844.png |
| G1680 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\PVD\gray_9845.png<br>validation\BPCS\gray_9845.png |
| G1681 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\gray_9846.png<br>test\BPCS\gray_9846.png |
| G1682 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\gray_9847.png<br>test\BPCS\gray_9847.png |
| G1683 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9848.png<br>train\BPCS\gray_9848.png |
| G1684 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\PVD\gray_9850.png<br>validation\BPCS\gray_9850.png |
| G1685 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9852.png<br>train\BPCS\gray_9852.png |
| G1686 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9853.png<br>train\BPCS\gray_9853.png |
| G1687 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9855.png<br>train\BPCS\gray_9855.png |
| G1688 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9856.png<br>train\BPCS\gray_9856.png |
| G1689 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9857.png<br>train\BPCS\gray_9857.png |
| G1690 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9858.png<br>train\BPCS\gray_9858.png |
| G1692 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\PVD\gray_9860.png<br>validation\BPCS\gray_9860.png |
| G1693 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9861.png<br>train\BPCS\gray_9861.png |
| G1694 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9862.png<br>train\BPCS\gray_9862.png |
| G1695 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9863.png<br>train\BPCS\gray_9863.png |
| G1696 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9865.png<br>train\BPCS\gray_9865.png |
| G1697 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9868.png<br>train\BPCS\gray_9868.png |
| G1698 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\PVD\gray_9870.png<br>test\BPCS\gray_9870.png |
| G1699 | 2 | PVD:1, BPCS:1 | train, validation | train | filename+pHash olası | train\PVD\gray_9871.png<br>validation\BPCS\gray_9871.png |
| G1700 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9872.png<br>train\BPCS\gray_9872.png |
| G1701 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9873.png<br>train\BPCS\gray_9873.png |
| G1702 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9875.png<br>train\BPCS\gray_9875.png |
| G1703 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\gray_9877.png<br>test\BPCS\gray_9877.png |
| G1704 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9879.png<br>train\BPCS\gray_9879.png |
| G1706 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9881.png<br>train\BPCS\gray_9881.png |
| G1707 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\PVD\gray_9882.png<br>test\BPCS\gray_9882.png |
| G1708 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\PVD\gray_9883.png<br>validation\BPCS\gray_9883.png |
| G1709 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\PVD\gray_9884.png<br>validation\BPCS\gray_9884.png |
| G1712 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9888.png<br>train\BPCS\gray_9888.png |
| G1713 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9889.png<br>train\BPCS\gray_9889.png |
| G1715 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\gray_9890.png<br>test\BPCS\gray_9890.png |
| G1716 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9891.png<br>train\BPCS\gray_9891.png |
| G1717 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\PVD\gray_9896.png<br>validation\BPCS\gray_9896.png |
| G1718 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\PVD\gray_9898.png<br>validation\BPCS\gray_9898.png |
| G1719 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9899.png<br>train\BPCS\gray_9899.png |
| G1722 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9900.png<br>train\BPCS\gray_9900.png |
| G1723 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9902.png<br>train\BPCS\gray_9902.png |
| G1724 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\PVD\gray_9903.png<br>validation\BPCS\gray_9903.png |
| G1725 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9904.png<br>train\BPCS\gray_9904.png |
| G1726 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9905.png<br>train\BPCS\gray_9905.png |
| G1727 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9906.png<br>train\BPCS\gray_9906.png |
| G1728 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9907.png<br>train\BPCS\gray_9907.png |
| G1729 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9908.png<br>train\BPCS\gray_9908.png |
| G1731 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9910.png<br>train\BPCS\gray_9910.png |
| G1732 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9911.png<br>train\BPCS\gray_9911.png |
| G1733 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9912.png<br>train\BPCS\gray_9912.png |
| G1734 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9914.png<br>train\BPCS\gray_9914.png |
| G1735 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9915.png<br>train\BPCS\gray_9915.png |
| G1736 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9916.png<br>train\BPCS\gray_9916.png |
| G1737 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9918.png<br>train\BPCS\gray_9918.png |
| G1738 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9919.png<br>train\BPCS\gray_9919.png |
| G1739 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9921.png<br>train\BPCS\gray_9921.png |
| G1740 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\gray_9922.png<br>test\BPCS\gray_9922.png |
| G1741 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\PVD\gray_9923.png<br>validation\BPCS\gray_9923.png |
| G1742 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9924.png<br>train\BPCS\gray_9924.png |
| G1743 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9925.png<br>train\BPCS\gray_9925.png |
| G1744 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\gray_9926.png<br>test\BPCS\gray_9926.png |
| G1745 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9928.png<br>train\BPCS\gray_9928.png |
| G1746 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9929.png<br>train\BPCS\gray_9929.png |
| G1748 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\PVD\gray_9930.png<br>validation\BPCS\gray_9930.png |
| G1749 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9931.png<br>train\BPCS\gray_9931.png |
| G1750 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9932.png<br>train\BPCS\gray_9932.png |
| G1751 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9933.png<br>train\BPCS\gray_9933.png |
| G1753 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\PVD\gray_9935.png<br>validation\BPCS\gray_9935.png |
| G1754 | 2 | PVD:1, BPCS:1 | test, train | train | filename+pHash olası | train\PVD\gray_9936.png<br>test\BPCS\gray_9936.png |
| G1755 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9937.png<br>train\BPCS\gray_9937.png |
| G1756 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\PVD\gray_9938.png<br>validation\BPCS\gray_9938.png |
| G1757 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9939.png<br>train\BPCS\gray_9939.png |
| G1759 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9940.png<br>train\BPCS\gray_9940.png |
| G1760 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9942.png<br>train\BPCS\gray_9942.png |
| G1761 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\PVD\gray_9943.png<br>validation\BPCS\gray_9943.png |
| G1762 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9944.png<br>train\BPCS\gray_9944.png |
| G1763 | 2 | PVD:1, BPCS:1 | train, validation | train | filename+pHash olası | train\PVD\gray_9945.png<br>validation\BPCS\gray_9945.png |
| G1764 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9948.png<br>train\BPCS\gray_9948.png |
| G1766 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9950.png<br>train\BPCS\gray_9950.png |
| G1767 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9953.png<br>train\BPCS\gray_9953.png |
| G1768 | 2 | PVD:1, BPCS:1 | test, train | train | filename+pHash olası | train\PVD\gray_9954.png<br>test\BPCS\gray_9954.png |
| G1769 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9956.png<br>train\BPCS\gray_9956.png |
| G1770 | 2 | PVD:1, BPCS:1 | train, validation | train | filename+pHash olası | train\PVD\gray_9957.png<br>validation\BPCS\gray_9957.png |
| G1772 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9960.png<br>train\BPCS\gray_9960.png |
| G1773 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\gray_9961.png<br>test\BPCS\gray_9961.png |
| G1774 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9962.png<br>train\BPCS\gray_9962.png |
| G1776 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9964.png<br>train\BPCS\gray_9964.png |
| G1778 | 2 | PVD:1, BPCS:1 | test, train | train | filename+pHash olası | train\PVD\gray_9967.png<br>test\BPCS\gray_9967.png |
| G1779 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9968.png<br>train\BPCS\gray_9968.png |
| G1780 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9969.png<br>train\BPCS\gray_9969.png |
| G1782 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9971.png<br>train\BPCS\gray_9971.png |
| G1783 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\PVD\gray_9972.png<br>validation\BPCS\gray_9972.png |
| G1784 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9975.png<br>train\BPCS\gray_9975.png |
| G1785 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\gray_9976.png<br>test\BPCS\gray_9976.png |
| G1786 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\PVD\gray_9978.png<br>test\BPCS\gray_9978.png |
| G1788 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\PVD\gray_9981.png<br>validation\BPCS\gray_9981.png |
| G1789 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9983.png<br>train\BPCS\gray_9983.png |
| G1790 | 2 | PVD:1, BPCS:1 | test, train | train | filename+pHash olası | train\PVD\gray_9985.png<br>test\BPCS\gray_9985.png |
| G1791 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9987.png<br>train\BPCS\gray_9987.png |
| G1792 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9989.png<br>train\BPCS\gray_9989.png |
| G1794 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\gray_9991.png<br>train\BPCS\gray_9991.png |
| G1795 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9992.png<br>train\BPCS\gray_9992.png |
| G1796 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9993.png<br>train\BPCS\gray_9993.png |
| G1797 | 2 | PVD:1, BPCS:1 | train, validation | train | filename+pHash olası | train\PVD\gray_9994.png<br>validation\BPCS\gray_9994.png |
| G1798 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\gray_9995.png<br>train\BPCS\gray_9995.png |
| G1799 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\PVD\gray_9998.png<br>validation\BPCS\gray_9998.png |
| G1800 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\gray_9999.png<br>train\BPCS\gray_9999.png |
| G1819 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\PVD\pokemon_57.png<br>validation\BPCS\pokemon_57.png |
| G1840 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\pokemon_59.png<br>train\BPCS\pokemon_59.png |
| G1841 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\pokemon_6-mega-x.png<br>train\BPCS\pokemon_6-mega-x.png |
| G1842 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\pokemon_6-mega-y.png<br>train\BPCS\pokemon_6-mega-y.png |
| G1843 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\PVD\pokemon_60.png<br>validation\BPCS\pokemon_60.png |
| G1850 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\PVD\pokemon_61.png<br>validation\BPCS\pokemon_61.png |
| G1865 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\pokemon_63.png<br>test\BPCS\pokemon_63.png |
| G1874 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\pokemon_64.png<br>train\BPCS\pokemon_64.png |
| G1888 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\pokemon_65-mega.png<br>test\BPCS\pokemon_65-mega.png |
| G1896 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\pokemon_66.png<br>train\BPCS\pokemon_66.png |
| G1926 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\PVD\pokemon_7.png<br>validation\BPCS\pokemon_7.png |
| G1927 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\pokemon_70.png<br>train\BPCS\pokemon_70.png |
| G1935 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\pokemon_71.png<br>train\BPCS\pokemon_71.png |
| G1945 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\pokemon_72.png<br>test\BPCS\pokemon_72.png |
| G1947 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\pokemon_74.png<br>train\BPCS\pokemon_74.png |
| G1949 | 2 | PVD:1, BPCS:1 | test, train | train | filename+pHash olası | train\PVD\pokemon_76.png<br>test\BPCS\pokemon_76.png |
| G1950 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\pokemon_77.png<br>train\BPCS\pokemon_77.png |
| G1951 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\PVD\pokemon_78.png<br>test\BPCS\pokemon_78.png |
| G1953 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\pokemon_8.png<br>train\BPCS\pokemon_8.png |
| G1954 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\pokemon_80-mega.png<br>train\BPCS\pokemon_80-mega.png |
| G1955 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\pokemon_80.png<br>train\BPCS\pokemon_80.png |
| G1957 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\pokemon_84.png<br>train\BPCS\pokemon_84.png |
| G1958 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\pokemon_88.png<br>train\BPCS\pokemon_88.png |
| G1959 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\PVD\pokemon_89.png<br>validation\BPCS\pokemon_89.png |
| G1960 | 2 | PVD:1, BPCS:1 | train | test | filename+pHash olası | train\PVD\pokemon_9-mega.png<br>train\BPCS\pokemon_9-mega.png |
| G1961 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\pokemon_9.png<br>train\BPCS\pokemon_9.png |
| G1962 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\PVD\pokemon_91.png<br>validation\BPCS\pokemon_91.png |
| G1963 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\pokemon_92.png<br>test\BPCS\pokemon_92.png |
| G1964 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\PVD\pokemon_93.png<br>validation\BPCS\pokemon_93.png |
| G1965 | 2 | PVD:1, BPCS:1 | train | validation | filename+pHash olası | train\PVD\pokemon_94-mega.png<br>train\BPCS\pokemon_94-mega.png |
| G1966 | 2 | PVD:1, BPCS:1 | train | train | filename+pHash olası | train\PVD\pokemon_97.png<br>train\BPCS\pokemon_97.png |
| G1967 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\PVD\pokemon_98.png<br>test\BPCS\pokemon_98.png |
| G1968 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\PVD\pokemon_99.png<br>test\BPCS\pokemon_99.png |
| G2134 | 2 | LSB:1, BPCS:1 | test, train | validation | filename+pHash olası | train\BPCS\full-color_0001.png<br>test\LSB\full-color_0001.png |
| G2138 | 2 | LSB:1, BPCS:1 | train, validation | test | filename+pHash olası | train\BPCS\full-color_0010.png<br>validation\LSB\full-color_0010.png |
| G2139 | 2 | LSB:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\full-color_0021.png<br>validation\LSB\full-color_0021.png |
| G2140 | 2 | LSB:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\full-color_0023.png<br>validation\LSB\full-color_0023.png |
| G2141 | 2 | LSB:1, BPCS:1 | test, train | test | filename+pHash olası | train\BPCS\full-color_0036.png<br>test\LSB\full-color_0036.png |
| G2142 | 2 | LSB:1, BPCS:1 | test, train | validation | filename+pHash olası | train\BPCS\full-color_0038.png<br>test\LSB\full-color_0038.png |
| G2143 | 2 | LSB:1, BPCS:1 | train, validation | test | filename+pHash olası | train\BPCS\full-color_0040.png<br>validation\LSB\full-color_0040.png |
| G2144 | 2 | LSB:1, BPCS:1 | train, validation | test | filename+pHash olası | train\BPCS\full-color_0043.png<br>validation\LSB\full-color_0043.png |
| G2145 | 2 | LSB:1, BPCS:1 | test, train | validation | filename+pHash olası | train\BPCS\full-color_0044.png<br>test\LSB\full-color_0044.png |
| G2186 | 2 | LSB:1, BPCS:1 | test, train | test | filename+pHash olası | train\BPCS\full-color_0098.png<br>test\LSB\full-color_0098.png |
| G2187 | 2 | LSB:1, BPCS:1 | train, validation | test | filename+pHash olası | train\BPCS\full-color_0100.png<br>validation\LSB\full-color_0100.png |
| G2188 | 2 | LSB:1, BPCS:1 | test, train | test | filename+pHash olası | train\BPCS\full-color_0110.png<br>test\LSB\full-color_0110.png |
| G2189 | 2 | LSB:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\full-color_0111.png<br>validation\LSB\full-color_0111.png |
| G2190 | 2 | LSB:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\full-color_0114.png<br>validation\LSB\full-color_0114.png |
| G2191 | 2 | LSB:1, BPCS:1 | train, validation | test | filename+pHash olası | train\BPCS\full-color_0120.png<br>validation\LSB\full-color_0120.png |
| G2192 | 2 | LSB:1, BPCS:1 | test, train | validation | filename+pHash olası | train\BPCS\full-color_0121.png<br>test\LSB\full-color_0121.png |
| G2193 | 2 | LSB:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\full-color_0127.png<br>validation\LSB\full-color_0127.png |
| G2194 | 2 | LSB:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\full-color_0130.png<br>validation\LSB\full-color_0130.png |
| G2195 | 2 | LSB:1, BPCS:1 | train, validation | test | filename+pHash olası | train\BPCS\full-color_0138.png<br>validation\LSB\full-color_0138.png |
| G2196 | 2 | LSB:1, BPCS:1 | test, train | validation | filename+pHash olası | train\BPCS\full-color_0141.png<br>test\LSB\full-color_0141.png |
| G2197 | 2 | LSB:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\full-color_0144.png<br>validation\LSB\full-color_0144.png |
| G2198 | 2 | LSB:1, BPCS:1 | test, train | validation | filename+pHash olası | train\BPCS\full-color_0145.png<br>test\LSB\full-color_0145.png |
| G2286 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\BPCS\gray_9779.png<br>test\PVD\gray_9779.png |
| G2287 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\BPCS\gray_9781.png<br>validation\PVD\gray_9781.png |
| G2288 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\BPCS\gray_9782.png<br>test\PVD\gray_9782.png |
| G2290 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\BPCS\gray_9787.png<br>test\PVD\gray_9787.png |
| G2291 | 2 | PVD:1, BPCS:1 | train, validation | train | filename+pHash olası | train\BPCS\gray_9789.png<br>validation\PVD\gray_9789.png |
| G2292 | 2 | PVD:1, BPCS:1 | test, train | train | filename+pHash olası | train\BPCS\gray_9795.png<br>test\PVD\gray_9795.png |
| G2293 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\BPCS\gray_9798.png<br>test\PVD\gray_9798.png |
| G2294 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\BPCS\gray_9800.png<br>validation\PVD\gray_9800.png |
| G2295 | 2 | PVD:1, BPCS:1 | train, validation | train | filename+pHash olası | train\BPCS\gray_9807.png<br>validation\PVD\gray_9807.png |
| G2296 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\BPCS\gray_9813.png<br>test\PVD\gray_9813.png |
| G2297 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\gray_9818.png<br>validation\PVD\gray_9818.png |
| G2298 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\gray_9819.png<br>validation\PVD\gray_9819.png |
| G2299 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\BPCS\gray_9827.png<br>test\PVD\gray_9827.png |
| G2304 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\BPCS\gray_9843.png<br>test\PVD\gray_9843.png |
| G2305 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\BPCS\gray_9849.png<br>test\PVD\gray_9849.png |
| G2306 | 2 | PVD:1, BPCS:1 | train, validation | train | filename+pHash olası | train\BPCS\gray_9851.png<br>validation\PVD\gray_9851.png |
| G2307 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\BPCS\gray_9859.png<br>validation\PVD\gray_9859.png |
| G2308 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\BPCS\gray_9866.png<br>validation\PVD\gray_9866.png |
| G2309 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\gray_9867.png<br>validation\PVD\gray_9867.png |
| G2310 | 2 | PVD:1, BPCS:1 | test, train | train | filename+pHash olası | train\BPCS\gray_9869.png<br>test\PVD\gray_9869.png |
| G2311 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\BPCS\gray_9874.png<br>validation\PVD\gray_9874.png |
| G2314 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\gray_9885.png<br>validation\PVD\gray_9885.png |
| G2317 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\BPCS\gray_9892.png<br>test\PVD\gray_9892.png |
| G2318 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\BPCS\gray_9894.png<br>test\PVD\gray_9894.png |
| G2319 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\BPCS\gray_9895.png<br>test\PVD\gray_9895.png |
| G2320 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\gray_9897.png<br>validation\PVD\gray_9897.png |
| G2321 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\BPCS\gray_9909.png<br>test\PVD\gray_9909.png |
| G2322 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\gray_9917.png<br>validation\PVD\gray_9917.png |
| G2323 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\gray_9927.png<br>validation\PVD\gray_9927.png |
| G2324 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\gray_9941.png<br>validation\PVD\gray_9941.png |
| G2325 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\BPCS\gray_9946.png<br>test\PVD\gray_9946.png |
| G2326 | 2 | PVD:1, BPCS:1 | test, train | train | filename+pHash olası | train\BPCS\gray_9947.png<br>test\PVD\gray_9947.png |
| G2327 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\BPCS\gray_9949.png<br>test\PVD\gray_9949.png |
| G2328 | 2 | PVD:1, BPCS:1 | train, validation | train | filename+pHash olası | train\BPCS\gray_9952.png<br>validation\PVD\gray_9952.png |
| G2329 | 2 | PVD:1, BPCS:1 | train, validation | train | filename+pHash olası | train\BPCS\gray_9958.png<br>validation\PVD\gray_9958.png |
| G2330 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\gray_9959.png<br>validation\PVD\gray_9959.png |
| G2332 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\gray_9970.png<br>validation\PVD\gray_9970.png |
| G2333 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\BPCS\gray_9973.png<br>test\PVD\gray_9973.png |
| G2334 | 2 | PVD:1, BPCS:1 | train, validation | train | filename+pHash olası | train\BPCS\gray_9974.png<br>validation\PVD\gray_9974.png |
| G2335 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\BPCS\gray_9977.png<br>validation\PVD\gray_9977.png |
| G2336 | 2 | PVD:1, BPCS:1 | train, validation | train | filename+pHash olası | train\BPCS\gray_9980.png<br>validation\PVD\gray_9980.png |
| G2337 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\BPCS\gray_9982.png<br>validation\PVD\gray_9982.png |
| G2338 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\BPCS\gray_9988.png<br>test\PVD\gray_9988.png |
| G2339 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\gray_9990.png<br>validation\PVD\gray_9990.png |
| G2340 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\BPCS\gray_9996.png<br>test\PVD\gray_9996.png |
| G2341 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\gray_9997.png<br>validation\PVD\gray_9997.png |
| G2472 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\BPCS\pokemon_58.png<br>test\PVD\pokemon_58.png |
| G2473 | 2 | PVD:1, BPCS:1 | train, validation | train | filename+pHash olası | train\BPCS\pokemon_6.png<br>validation\PVD\pokemon_6.png |
| G2474 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\BPCS\pokemon_65.png<br>test\PVD\pokemon_65.png |
| G2475 | 2 | PVD:1, BPCS:1 | test, train | train | filename+pHash olası | train\BPCS\pokemon_67.png<br>test\PVD\pokemon_67.png |
| G2476 | 2 | PVD:1, BPCS:1 | test, train | test | filename+pHash olası | train\BPCS\pokemon_68.png<br>test\PVD\pokemon_68.png |
| G2477 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\BPCS\pokemon_69.png<br>validation\PVD\pokemon_69.png |
| G2478 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\BPCS\pokemon_73.png<br>validation\PVD\pokemon_73.png |
| G2479 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\BPCS\pokemon_82.png<br>test\PVD\pokemon_82.png |
| G2480 | 2 | PVD:1, BPCS:1 | train, validation | validation | filename+pHash olası | train\BPCS\pokemon_83.png<br>validation\PVD\pokemon_83.png |
| G2481 | 2 | PVD:1, BPCS:1 | test, train | train | filename+pHash olası | train\BPCS\pokemon_87.png<br>test\PVD\pokemon_87.png |
| G2482 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\BPCS\pokemon_90.png<br>test\PVD\pokemon_90.png |
| G2483 | 2 | PVD:1, BPCS:1 | train, validation | test | filename+pHash olası | train\BPCS\pokemon_95.png<br>validation\PVD\pokemon_95.png |
| G2484 | 2 | PVD:1, BPCS:1 | test, train | validation | filename+pHash olası | train\BPCS\pokemon_96.png<br>test\PVD\pokemon_96.png |
| G2487 | 3 | CLEAN:3 | test, train, validation | validation | filename+pHash olası | train\CLEAN\CLEAN_00003.png<br>validation\CLEAN\CLEAN_00003.png<br>test\CLEAN\CLEAN_00003.png |
| G2516 | 2 | CLEAN:2 | test, validation | test | filename+pHash olası | validation\CLEAN\CLEAN_00034.png<br>test\CLEAN\CLEAN_00034.png |
| G2550 | 2 | CLEAN:2 | test, validation | validation | filename+pHash olası | validation\CLEAN\CLEAN_00069.png<br>test\CLEAN\CLEAN_00069.png |
| G2599 | 2 | CLEAN:2 | test, validation | test | filename+pHash olası | validation\CLEAN\CLEAN_00120.png<br>test\CLEAN\CLEAN_00120.png |
| G2601 | 2 | CLEAN:2 | test, validation | validation | filename+pHash olası | validation\CLEAN\CLEAN_00122.png<br>test\CLEAN\CLEAN_00122.png |
| G2604 | 2 | CLEAN:2 | test, validation | validation | filename+pHash olası | validation\CLEAN\CLEAN_00125.png<br>test\CLEAN\CLEAN_00125.png |
| G2607 | 2 | CLEAN:2 | test, validation | test | filename+pHash olası | validation\CLEAN\CLEAN_00128.png<br>test\CLEAN\CLEAN_00128.png |
| G2622 | 2 | CLEAN:2 | test, validation | test | filename+pHash olası | validation\CLEAN\CLEAN_00144.png<br>test\CLEAN\CLEAN_00144.png |
| G2657 | 2 | LSB:1, BPCS:1 | validation | test | filename+pHash olası | validation\LSB\full-color_0035.png<br>validation\BPCS\full-color_0035.png |
| G2658 | 2 | LSB:1, BPCS:1 | validation | validation | filename+pHash olası | validation\LSB\full-color_0037.png<br>validation\BPCS\full-color_0037.png |
| G2659 | 2 | LSB:1, BPCS:1 | validation | test | filename+pHash olası | validation\LSB\full-color_0105.png<br>validation\BPCS\full-color_0105.png |
| G2660 | 2 | LSB:1, BPCS:1 | validation | test | filename+pHash olası | validation\LSB\full-color_0128.png<br>validation\BPCS\full-color_0128.png |
| G2794 | 2 | PVD:2 | test, validation | validation | MD5 kesin | validation\PVD\full-color_00957.png<br>test\PVD\full-color_2-00957.png |
| G2817 | 2 | PVD:1, BPCS:1 | test, validation | test | filename+pHash olası | validation\PVD\gray_9820.png<br>test\BPCS\gray_9820.png |
| G2818 | 2 | PVD:1, BPCS:1 | validation | train | filename+pHash olası | validation\PVD\gray_9829.png<br>validation\BPCS\gray_9829.png |
| G2819 | 2 | PVD:1, BPCS:1 | validation | test | filename+pHash olası | validation\PVD\gray_9854.png<br>validation\BPCS\gray_9854.png |
| G2820 | 2 | PVD:1, BPCS:1 | test, validation | train | filename+pHash olası | validation\PVD\gray_9864.png<br>test\BPCS\gray_9864.png |
| G2822 | 2 | PVD:1, BPCS:1 | test, validation | validation | filename+pHash olası | validation\PVD\gray_9878.png<br>test\BPCS\gray_9878.png |
| G2823 | 2 | PVD:1, BPCS:1 | test, validation | test | filename+pHash olası | validation\PVD\gray_9893.png<br>test\BPCS\gray_9893.png |
| G2824 | 2 | PVD:1, BPCS:1 | test, validation | test | filename+pHash olası | validation\PVD\gray_9901.png<br>test\BPCS\gray_9901.png |
| G2825 | 2 | PVD:1, BPCS:1 | test, validation | train | filename+pHash olası | validation\PVD\gray_9920.png<br>test\BPCS\gray_9920.png |
| G2826 | 2 | PVD:1, BPCS:1 | test, validation | test | filename+pHash olası | validation\PVD\gray_9965.png<br>test\BPCS\gray_9965.png |
| G2901 | 2 | LSB:1, BPCS:1 | test, validation | test | filename+pHash olası | validation\BPCS\full-color_0134.png<br>test\LSB\full-color_0134.png |
| G2902 | 2 | LSB:1, BPCS:1 | test, validation | test | filename+pHash olası | validation\BPCS\full-color_0140.png<br>test\LSB\full-color_0140.png |
| G2915 | 2 | PVD:1, BPCS:1 | test, validation | validation | filename+pHash olası | validation\BPCS\gray_9791.png<br>test\PVD\gray_9791.png |
| G2916 | 2 | PVD:1, BPCS:1 | test, validation | validation | filename+pHash olası | validation\BPCS\gray_9797.png<br>test\PVD\gray_9797.png |
| G2918 | 2 | PVD:1, BPCS:1 | test, validation | train | filename+pHash olası | validation\BPCS\gray_9913.png<br>test\PVD\gray_9913.png |
| G2920 | 2 | PVD:1, BPCS:1 | test, validation | train | filename+pHash olası | validation\BPCS\gray_9951.png<br>test\PVD\gray_9951.png |
| G2922 | 2 | PVD:1, BPCS:1 | test, validation | test | filename+pHash olası | validation\BPCS\gray_9979.png<br>test\PVD\gray_9979.png |
| G2923 | 2 | PVD:1, BPCS:1 | test, validation | validation | filename+pHash olası | validation\BPCS\gray_9984.png<br>test\PVD\gray_9984.png |
| G2951 | 2 | PVD:1, BPCS:1 | test, validation | validation | filename+pHash olası | validation\BPCS\pokemon_85.png<br>test\PVD\pokemon_85.png |
| G2952 | 2 | PVD:1, BPCS:1 | test, validation | test | filename+pHash olası | validation\BPCS\pokemon_86.png<br>test\PVD\pokemon_86.png |
| G2953 | 2 | PVD:1, BPCS:1 | test, validation | test | filename+pHash olası | validation\BPCS\pokemon_94.png<br>test\PVD\pokemon_94.png |
| G3112 | 2 | LSB:1, BPCS:1 | test | validation | filename+pHash olası | test\LSB\full-color_0009.png<br>test\BPCS\full-color_0009.png |
| G3113 | 2 | LSB:1, BPCS:1 | test | test | filename+pHash olası | test\LSB\full-color_0014.png<br>test\BPCS\full-color_0014.png |
| G3262 | 2 | PVD:2 | test | train | MD5 kesin | test\PVD\full-color_4-00970.png<br>test\PVD\full-color_5-00970.png |
| G3266 | 2 | PVD:1, BPCS:1 | test | validation | filename+pHash olası | test\PVD\gray_9801.png<br>test\BPCS\gray_9801.png |
| G3267 | 2 | PVD:1, BPCS:1 | test | validation | filename+pHash olası | test\PVD\gray_9821.png<br>test\BPCS\gray_9821.png |
| G3272 | 2 | PVD:1, BPCS:1 | test | train | filename+pHash olası | test\PVD\gray_9955.png<br>test\BPCS\gray_9955.png |
| G3273 | 2 | PVD:1, BPCS:1 | test | test | filename+pHash olası | test\PVD\gray_9986.png<br>test\BPCS\gray_9986.png |
| G3276 | 2 | PVD:1, BPCS:1 | test | train | filename+pHash olası | test\PVD\pokemon_56.png<br>test\BPCS\pokemon_56.png |
| G3282 | 2 | PVD:1, BPCS:1 | test | validation | filename+pHash olası | test\PVD\pokemon_62.png<br>test\BPCS\pokemon_62.png |

## 70/15/15 hedefli plan

Deterministik çoklu başlangıçlı greedy optimizasyon, hem toplam büyüklük hem de her sınıfın hedef oranını minimize edecek biçimde grupları atadı. Her kaynak grubu bölünmeden tutuldu. Bu bir öneri planıdır; dosya hareketi yapılmadı.

| Plan split | Toplam görsel | CLEAN | LSB | PVD | BPCS | Toplam pay |
| --- | --- | --- | --- | --- | --- | --- |
| train | 2657 | 672 | 672 | 641 | 672 | 70.0% |
| validation | 569 | 144 | 144 | 137 | 144 | 15.0% |
| test | 569 | 144 | 144 | 137 | 144 | 15.0% |

### Kullanılabilir sınıf toplamları
| Sınıf | Toplam kullanılabilir | Train | Validation | Test |
| --- | --- | --- | --- | --- |
| CLEAN | 960 | 672 | 144 | 144 |
| LSB | 960 | 672 | 144 | 144 |
| PVD | 915 | 641 | 137 | 137 |
| BPCS | 960 | 672 | 144 | 144 |

Bu gruplama ile kullanılabilir toplam görsel **3795**; dosyalar kaybedilmedi. Sınıf minimumu split başına **137** görseldir. Her sınıf tüm splitlerde yer alır: **True**.

## Sızıntı azaltma değerlendirmesi

Mevcut dağılımda birden fazla splitte bulunan bağlantılı kaynak grubu: **217**. Önerilen atamada bu grupların tüm üyeleri tek splitte tutulur; MD5 veya dosya adı+pHash kenarlarının kapsadığı sızıntı riski bu tanıma göre sıfırlanır. pHash eşiği dışında kalan yeniden adlandırılmış/işlenmiş türevler bulunabilir; bu nedenle gerçek sızıntı azalmasını mutlak olarak garanti etmek mümkün değildir.
Planlama açısından 3389 toplam bileşen/grup var; 2986 tekil görsel grubu, 403 çok dosyalı grup. Çoklu splitte dağılmış aday bağlantılı gruplar: 200.

## Karar

**Evet, bu veri seti kaynak gruplarına göre yeniden bölünerek güvenilir bir akademik proje veri seti hâline getirilebilir.** Bu değerlendirme, mevcut yaklaşık 3.8 bin görselin tamamının korunabildiğini ve 70/15/15’e yakın bölünmede dört sınıfın da her splitte örnek bulduğunu esas alır. Ancak “güvenilir” sonuç için aday pHash grupları örneklemle manuel/manifest üzerinden doğrulanmalı, pHash duyarlılığı (eşik) gözden geçirilmeli ve yeniden bölme sonrası splitler arası MD5/perceptual kontrol tekrarlanmalıdır. Bu çalışma yalnızca analiz ve plan üretir; orijinal dosyalara dokunmaz.
