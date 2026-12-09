# Python Kod Kalitesi Analiz Aracı

**YZM 4313 Profesyonel Yazılım Mühendisliği Uygulamaları**  
**Proje konusu** · Yazılım kalitesi ve ölçüm araçları

## Özet

Bu çalışmada Python fonksiyonlarının dallanma yapısını ve fiziksel satır aralığını ölçen bir statik analiz aracı geliştirildi. Araştırma, mevcut testlerle gözlenen davranış korunurken sadeleştirmenin bu iki metriği nasıl etkilediğini inceler. Araç, kaynak dosyaları Python’un soyut sözdizimi ağacına dönüştürür. Karar noktalarını belgelenmiş bir sayım kuralıyla puanlar ve iki sürümdeki fonksiyonları göreli dosya yolu ile nitelikli ada göre eşleştirir. Sonuçları JSON ve tarayıcıda açılan HTML olarak üretir.

Yöntem iki yerel kod tabanında uygulandı. Her vaka için sabit bir Git sürümünden alınan iki kopyanın biri başlangıç olarak kullanıldı. İkinci kopyada seçilen fonksiyon sadeleştirildi. Aynı kapsamda tarama yapıldı ve aynı testler her iki kopyada çalıştırıldı. SunTech Çatı Radarı’nın çatı uygunluk skoru fonksiyonunda dallanma puanı **6’dan 5’e**, fiziksel aralık **47’den 44 satıra** düştü. Alan katmanındaki **21 test** iki sürümde de geçti. Dijital Asistan’ın Türkçe cümle ayırıcısında seçilen fonksiyonun puanı **13’ten 7’ye**, fiziksel aralığı **34’ten 28 satıra** düştü. Cümle ayırıcının **119 testi** iki sürümde de geçti. Bu vakada üç döngünün ortak yardımcıya taşınmasından sonra modülün en yüksek fonksiyon puanı 13’ten 11’e, fonksiyon puanlarının toplamı 50’den 47’ye düştü.

Sonuçlar, aracın seçilen fonksiyonlardaki yapısal değişimi ölçebildiğini ve test kanıtıyla birlikte raporlayabildiğini gösterir. Dallanma puanı aracın sayım kuralına, fiziksel satır aralığı ise yorum ve boş satır kullanımına bağlıdır. Bulgular iki vaka ve test edilen girdilerle sınırlıdır.

**Anahtar kelimeler** · Statik analiz, yazılım kalitesi, dallanma puanı, Python, refaktör

**Kaynaklar** · [Python AST dokümantasyonu](https://docs.python.org/3.12/library/ast.html) · [NIST SP 500-235](https://www.nist.gov/publications/structured-testing-testing-methodology-using-cyclomatic-complexity-metric) · [Deney kayıtları](../experiments/results.md)
