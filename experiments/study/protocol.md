# İnceleme bütçesi ve testlerin ayırt etme gücü

## Araştırma sorusu

Bir ekip fonksiyonların yalnızca beşte birini inceleyebiliyorsa hangi sıralama, mevcut testlerin ayırt edemediği daha çok kontrollü değişikliğe ulaşır? Karşılaştırılacak üç tekil ölçüt fiziksel satır aralığı, AST dallanma puanı ve coverage.py tarafından bildirilen çalıştırılmamış dal sayısıdır. Her ölçütte büyük değerler önce gelir. Rastgele seçimin beklenen getirisi referanstır.

## Sonuçlar görülmeden seçilen kurallar

1. Önceki deneyin sabit commit’lerini kullan. SunTech için `backend/app/domain/hesap` ve 21 alan testi, Dijital Asistan için `segment.py` ve 119 cümle ayırıcı testi kapsamda. Böylece ikinci vakada paket genelindeki ilgisiz modüller değerlendirmeye girmez.
2. Her vaka için değişmemiş sürümü test et. Dal kapsamını bu koşumda ölç. Üç sıralama girdisini mutasyon sonuçlarından önce kaydet. Aynı adlı birden fazla tanım veya kapsam kaydı eksikse işaretle.
3. Tek satırlı, tek operatörlü ve operandlar arasında yalnızca boşluk ve operatör bulunan karşılaştırmalar adaydır. Her seferinde bir yerde `< ↔ <=`, `> ↔ >=` veya `== ↔ !=` değişimi yap. Bir fonksiyondan en çok üç aday al. Eşit ve tekrarlanabilir seçim için aday kimliklerini sabit ön ekli SHA-256 özetine göre sırala. Operatör içermeyen fonksiyonları say ve mutasyon karşılaştırmasının dışında tut.
4. Her aday aynı başlangıç dosyasından türetilir. Yeni Python sürecinde aynı test listesi çalışır. Test vakası başarısızlığı veya test sırasında istisna yakalanma, tüm testlerin geçmesi sağ kalma olarak sayılır. Toplama/altyapı hatası, atlama farkı veya 30 saniyelik zaman aşımı ayrı sonuçtur. Deney biriminin fonksiyon, gözlemin tek kod değişikliği olduğunu koru.
5. Ana bütçe uygun ve kapsamı eşleşmiş fonksiyonların %20’sidir. Yukarı yuvarla. %10 ve %30 ile duyarlılığı da göster. Eşit puanda yol ve nitelikli adı alfabetik kullan. Sınırdaki eşit puan grubu rastgele çözülse beklenen getiriyi ayrıca hesapla. Her vaka kendi içinde değerlendirilir.
6. Birincil çıktı ilk K fonksiyondaki sağ kalan değişiklik sayısıdır. Seçilen fonksiyonlarda kaç geçerli değişiklik denenmiş olduğunu ve toplam sağ kalanların yakalanan payını da ver. Rastgele K fonksiyon seçmenin beklenen getirisi `K × toplam sağ kalan / uygun fonksiyon sayısı`. Hiç sağ kalan yoksa yakalama payı tanımsızdır.
7. Sağ kalan değişiklikler eşdeğer davranış, eksik test girdisi veya yetersiz doğrulamadan kaynaklanabilir. Sonradan seçilen bir örnekte yeni bir davranış testi bu ayrımı somutlaştırabilir. Sonradan eklenen test ana karşılaştırmaya katılmaz.

## Yöntemin dayanağı

Dal kapsamı, çalıştırılan ve olası kontrol akışı geçişlerini karşılaştırır. [Coverage.py yöntem açıklaması](https://coverage.readthedocs.io/en/latest/branch.html)

Mutasyon testi literatüründe gerçek kusurlarla ilişki ayrıca sınanır. Bu çalışmadaki sonuç değişkeni mevcut testlerin seçili operatör değişikliklerini yakalamasıdır. [Just ve diğerleri, FSE 2014](https://homes.cs.washington.edu/~mernst/pubs/mutation-effectiveness-fse2014-abstract.html)
