# Test bütçesi kısıtlıyken hangi fonksiyonlar incelenmeli?

Bu çalışma, Python Kod Kalitesi Analiz Aracı’nın ürettiği yapısal ölçümleri test önceliği kararı üzerinden değerlendirir. Bir fonksiyonda bilerek tek bir karşılaştırma operatörünü değiştirip mevcut testleri tekrar çalıştırdık. Değişiklik boyunca geçen testler o iki sürümün davranışını kullandıkları girdilerle ayırt edemedi. Tüm deneyler Git’ten çıkarılan yerel kopyalarda yürütüldü. [Önceden belirlenen protokol](protocol.md) · [Açılır sonuç tabloları ve fonksiyon listeleri](../evidence/study/arastirma.html)

## Ana sonuçlar

| Vaka | Ölçülen fonksiyon | Operatör örneği bulunan ve değerlendirilen fonksiyon | Denenen değişiklik | Testlerin yakaladığı | Sağ kalan | Geçersiz / zaman aşımı |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SunTech hesaplama modülleri | 30 | 24 | 53 | 8 | 45 | 0 / 0 |
| Dijital Asistan cümle ayırıcı | 11 | 3 | 9 | 8 | 1 | 0 / 0 |

**Ana bütçe.** SunTech’te 24 uygun fonksiyonun ilk beşinde, uzunluğa göre sıralama 45 sağ kalan değişikliğin 13’üne (%28,9), dallanma ve çalıştırılmamış dal sayısına göre sıralamalar 15’er tanesine (%33,3) ulaştı. Rastgele beş fonksiyonun beklenen getirisi 9,375. Bu seçimlerde denenmiş değişiklik sayıları sırasıyla 13, 15 ve 15 olduğundan üç listenin seçtiği değişikliklerin tamamı sağ kaldı. İki değişikliklik farkı yorumlarken listelerin farklı sayıda deneme içerdiği hesaba katılmalı.

**Sıralama kararlılığı.** Sınırdaki eşit puanlar alfabetik sıra yerine rastgele çözülürse SunTech’te üç yöntemin beklenen getirisi 13, 14 ve 13,4 olur. Bütçe %30’a çıkarıldığında sekiz fonksiyon seçilir ve uzunluk sıralaması 21, dallanma 18, çalıştırılmamış dal sayısı 19 sağ kalana ulaşır. Yöntem sırası bütçeye duyarlıdır. [SunTech ham sonuçları](../evidence/study/suntech-cati-radari/study.json)

**İkinci vaka.** Dijital Asistan’da operatör koşulunu sağlayan yalnızca üç fonksiyon var. %20 bütçe bir fonksiyon eder. Üç yöntemin alfabetik eşitlik kuralıyla seçtiği ilk fonksiyon tek sağ kalan değişikliği içermedi. Sağ kalan değişiklik, testleri ölçülen 12 dalın tamamını çalıştıran `SentenceSplitter._ends_a_sentence` içindeydi. Tek örneğin davranışsal eşdeğerliği ayrıca doğrulanmadı. [Dijital Asistan ham sonuçları](../evidence/study/dijitalAsistan/study.json)

## Bir bulgunun davranış testiyle doğrulanması

SunTech’te `pil_simule_et` dallanma puanı 21 olan 147 satırlık bir fonksiyondu. Ölçülen 14 dalın üçü başlangıç testlerinde çalıştırılmadı. Denenen üç operatör değişikliğini de mevcut 21 test kaçırdı. Ana deneyden sonra iki senaryo tasarladık.

| Girdi | Beklenen davranış | Sonuç |
| --- | --- | --- |
| Üretim sıfır ve talep 1 kWh. Pil kapasitesi ayrı koşumlarda 0 ve 2 kWh. | Öz tüketim oranı ve enerji akışları sıfır kalır. | İki ayrı sıfıra bölme değişikliğini yakaladı. |
| İlk saatte 2 kWh üretim, ikinci saatte 2 kWh talep, gidiş-dönüş verimi %81. | Pil ilk saatte 2 kWh alır ve ikinci saatte 1,62 kWh verir. | Deşarjın atlanmasına yol açan koşul değişikliğini yakaladı. |

Özgün sürümde genişletilmiş **24 testin tamamı geçti**. Testleri aynı üç değişikliğe yeniden uyguladığımızda üçünü de yakaladı. Bu sonuç bu üç değişikliğin seçilen girdilerde gözlenebilir davranış farkı yarattığını gösterir. Ek testler doğrudan bu vakaya tasarlandığı için birincil sıralama deneyine dâhil edilmedi. [Testler](battery_cases.py) · [Koşum kayıtları](../evidence/study/battery-followup.json)

**Kod iyileştirmesi.** Pilsiz tasarruf hesabını ayrı bir yardımcıya aldık. Hedefin dallanma puanı **21’den 17’ye**, fiziksel satır aralığı **147’den 125’e** düştü. Yeni yardımcı 5 puan aldı. Modüldeki fonksiyon puanları toplamı **22’den 23’e çıktı**. Bu ayrım, yalnızca hedef fonksiyonun düşüşüne bakmanın yanıltabileceğini gösterir. Refaktörden sonra 24 test geçti. Beş üretim/tüketim profili, üç kapasite, iki verim, üç şebeke sınırı ve iki tasarruf parametresini çaprazladık. **180 girdide** tüm sonuç alanları ile saatlik şarj ve deşarj dizileri eşleşti. [Kod farkı](../evidence/study/battery-refactor.patch) · [Girdi matrisi](battery_probe.py)

## Geçerlilik sınırları

- Fonksiyon sayısı, inceleme maliyetinin yaklaşık ölçüsüdür. Geliştiricinin harcadığı süreyi ölçmedik.
- Sonuçlar seçilen alt sistemlere ve karşılaştırma operatörlerine aittir. Operatör içermeyen fonksiyonlar değerlendirme dışında kaldı. Bir fonksiyondan en fazla üç değişiklik almak katkısını sınırlar. Fonksiyonlar ve aynı fonksiyondaki değişiklikler birbirinden bağımsız gözlemler sayılamaz.
- Sağ kalan değişikliklerin bazıları davranışsal olarak eşdeğer olabilir. Pil vakasındaki üç değişiklik için davranış farklılığı gösterildi. Diğer sağ kalanlar için tek tek eşdeğerlik incelemesi yapılmadı.
- İki vaka arasındaki test yakalama oranları kapsam ve operatör dağılımından etkilenir. Bu iki sayıdan projelerin genel yazılım kalitesi sıralaması çıkarılamaz.

## Tekrarlama

Python 3.13.5, pytest 9.1.1 ve coverage.py 7.16.1 kullanıldı. Proje kökünde aşağıdaki komutlarla çalıştır. Kaynak depolar farklı konumdaysa ana deneyde `--suntech` ile `--dijital-asistan`, pil deneyinde `--suntech` verilebilir.

```powershell
python -m pip install -e '.[study]'
python -B -m experiments.study.run
python -B -m experiments.study.battery
python -B -m experiments.study.report
python -B -m pytest -q
```

Her vakanın `study.json` dosyasında commit, sürümler, test kimlikleri, aday fonksiyonlar, operatörün konumu, başarısız testler ve bütçelere göre seçilen fonksiyonlar bulunur. Aynı kaynak ve kurallarla üretilen seçim deterministiktir. Coverage JSON’undaki zaman damgası koşuma özgüdür.

İki ana deneyi ve pil doğrulamasını yeni kopyalarda ikinci kez çalıştırdık. Her iki vakanın sonuç JSON’ları ve pil doğrulama kaydı ilk koşumla alan alan eşleşti. Her değişikliği ayrı satırda içeren veri tablosu bağımsız hesaplama için kullanılabilir. [62 satırlık CSV](../evidence/study/mutasyonlar.csv)

## Ekip çalışması

Önerilen iş bölümü dört bağımsız inceleme çıktısı verir. Bir üye AST sayımını ve kapsam eşleştirmesini örnek fonksiyonlarda elle doğrulayabilir. İkinci üye operatör seçimini ve tek değişiklikli koşumları yeniden üretebilir. Üçüncü üye pil sınır testlerini ve enerji beklentilerini savunabilir. Dördüncü üye ham tablodan bütçe, eşitlik ve rastgele seçim hesaplarını bağımsız olarak kontrol edebilir. Beşinci üye varsa sağ kalan örnekler için ayırt edici girdiler arayarak eşdeğerlik incelemesini genişletebilir.
