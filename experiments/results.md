# Deney sonuçları

Ölçümler Windows üzerinde Python 3.13.5 ile yapıldı. Her vakada iki sürüm karşılaştırıldı. Testler aynı vaka içindeki iki sürümde aynı dosyalarla çalıştırıldı.

| Vaka ve hedef | Dallanma puanı | Fiziksel satır aralığı | Modülün en yüksek puanı | Geçen test |
| --- | ---: | ---: | ---: | ---: |
| SunTech · `uygunluk_skoru_hesapla` | 6 → 5 (−1) | 47 → 44 (−3) | 6 → 5 | 21 → 21 |
| Dijital Asistan · `SentenceSplitter._boundaries` | 13 → 7 (−6) | 34 → 28 (−6) | 13 → 11 | 119 → 119 |

**SunTech Çatı Radarı.** Alan katmanında 13 dosya ve her iki sürümde 31 fonksiyon ölçüldü. Fonksiyon, mevcut güneş enerjisi sistemi olan çatılarda önceden de erken dönüyordu. Bu yüzden skorun devamındaki ikinci kontrolün yerine 10 puanlık katkı doğrudan yazılabildi. `skor.py` içindeki fonksiyon puanlarının toplamı 7’den 6’ya, en yüksek puan 6’dan 5’e düştü. [Karşılaştırma](evidence/suntech-cati-radari/fark/comparison.html) · [Kod farkı](evidence/suntech-cati-radari/refactor.patch)

**Dijital Asistan.** Paket kapsamında 8 dosya ölçüldü. Fonksiyon sayısı 62’den 63’e çıktı. Satır sonu, noktalama ve kapanış karakterleri için üç benzer döngü tek bir `_skip_run` yardımcısına taşındı. Yardımcının puanı 3. `segment.py` içindeki fonksiyon puanlarının toplamı 50’den 47’ye, en yüksek puan 13’ten 11’e düştü. En yüksek puan refaktörden sonra `_ends_a_sentence` fonksiyonuna aitti. [Karşılaştırma](evidence/dijitalAsistan/fark/comparison.html) · [Kod farkı](evidence/dijitalAsistan/refactor.patch)

Karşılaştırma tabloları fonksiyon düzeyindeki değişimi gösterir. Modül toplamı yardımcıya taşınan dalların da hesaba katılması için ek olarak raporlandı. Fiziksel satır aralığı yorum ve boş satır değişikliklerinden etkilenebilir. İki vaka ve mevcut testlerin kapsadığı girdiler gözlem alanını sınırlar. [Ölçüm verisi](evidence/results.json) · [Tekrarlama adımları](README.md)
