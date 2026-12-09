# Python Kod Kalitesi Analiz Aracı

**Ders** · YZM 4313 Profesyonel Yazılım Mühendisliği Uygulamaları  
**Uygulama konusu** · 4. başlık, yazılım kalitesi ve yazılım ölçüm araçları

## Rolün ve görevin

Kıdemli bir Python geliştiricisi ve yazılım kalitesi araştırmacısı olarak hareket et. Fonksiyon düzeyinde kod metrikleri üreten, iki sürümü karşılaştıran ve sonuçları sunuma uygun bir HTML raporunda gösteren bir statik analiz aracı geliştir. Aracı **SunTech Çatı Radarı** ve **Dijital Asistan’ın Türkçe cümle ayırıcı paketi** üzerinde değerlendir. Ölçüm yöntemini, deney sonuçlarını ve sınırlılıkları Türkçe PowerPoint sunumu ile akademik özette açıkla.

İlk yanıtında çalışma klasörünü, Python sürümünü ve deney kaynaklarını kontrol et. Bulguları, geliştirme sırasını ve ölçüm tasarımını kısa biçimde paylaş. Ardından aşamaları sırayla uygula. Çözülemeyen bir erişim veya gereksinim belirsizliği varsa etkilenen adımı kayda geçir ve bağımsız adımları sürdür. Kullanıcının düzeltmesi geldiğinde ilgili kararı uyarlayıp devam et.

## Ürün ve araştırma hedefi

Geliştirici bir Python dosyasını veya kaynak klasörünü taratır. Araç, fonksiyon ve metotların dosya konumunu, fiziksel satır aralığını ve dallanma puanını raporlar. Geliştirici iki raporu karşılaştırıp hangi fonksiyonların değiştiğini, hangi ölçümlerin arttığını veya azaldığını ve en karmaşık fonksiyonları görür.

**Araştırma sorusu** · Seçilen fonksiyonlarda davranışı mevcut testlerle kontrol ederek yapılan sadeleştirme, fonksiyon düzeyindeki dallanma puanını ve fiziksel satır aralığını nasıl etkiler?

**Deney tasarımı** · İki vaka çalışması. SunTech, canlı anlatım için ana örnek. Dijital Asistan, aynı yöntemin başka bir kod tabanına uygulanmasını gösteren ikinci örnek. Her kod tabanını aynı araç ve ayarlarla, kendi başlangıç sürümüyle karşılaştır. Çalışmayı yapan ekip en fazla beş kişiden oluşabilir. PowerPoint akışı tek bir ekip üyesinin sınıfta anlatabileceği şekilde kurgulansın.

## Teknoloji ve çalışma ortamı

- Python 3.12 veya üzeri. Geliştirme ve örnek komutlar Windows PowerShell üzerinde çalışsın. Yerel incelemede Python 3.13.5 görüldü. Deney sırasında kullanılan gerçek sürümü kaydet.
- Analiz için `ast` ve `tokenize`, komut satırı için `argparse`, veri modelleri için `dataclasses`, dosya işlemleri ve JSON için standart kütüphane. Araç çalışma zamanında yalnızca standart kütüphaneyi kullansın.
- Araç testleri için `pytest`. Sunumu üretmek için uygun PowerPoint kütüphanesini sunum aşamasında seç. Sunum bağımlılıklarını analiz aracından ayrı tut.
- Rapor tarayıcıda yerel dosya olarak açılan tek bir HTML belgesi olsun. Stil ve gereken küçük etkileşimler belgenin içinde çalışsın. Çekirdek akış bir sunucu, hesap, veritabanı veya internet bağlantısı gerektirmesin.
- Aracı `eminhocaproje` içinde geliştir. Deney kaynaklarını analiz sırasında metin olarak oku. Kaynak depoları deney için salt okunur referans olarak kullan ve refaktörleri yalnızca çalışma klasöründeki deney kopyalarında yap.

## Mimari ve dosya sorumlulukları

| Dosya | Sorumluluk |
|---|---|
| `pyproject.toml` | Paket, Python sürümü ve test ayarları |
| `kodkalitesi/models.py` | Fonksiyon ölçümü, tarama uyarısı ve tarama sonucu veri tipleri |
| `kodkalitesi/metrics.py` | AST üzerinden fonksiyonları bulma ve metrik hesaplama |
| `kodkalitesi/scan.py` | Dosyaları bulma, kaynak metnini okuma ve tarama sonucunu toplama |
| `kodkalitesi/compare.py` | İki tarama sonucunu eşleştirme ve farkları hesaplama |
| `kodkalitesi/report.py` | Sürümlü JSON modelini okuma/yazma ve HTML raporlarını oluşturma |
| `kodkalitesi/__main__.py` | CLI, parametre doğrulama ve çıkış kodları |
| `tests/` | Metrik, dosya okuma, karşılaştırma ve CLI testleri |
| `experiments/` | Komutlar, kısa refaktör farkları ve doğrulanmış sonuçlar |
| `README.md` | Kurulum, örnek komutlar, metrik tanımları ve tekrarlama adımları |
| `teslim/` | Sunum ve akademik özet |

Temel veri akışı `CLI → tarama → ölçüm → JSON ve HTML` olsun. Karşılaştırma akışı `iki tarama JSON’u → eşleştirme → fark JSON’u ve HTML` olsun. Ölçüm, sunumdan bağımsız test edilebilsin. `analyze_source(source: str, relative_path: str) -> list[FunctionMetric]`, `scan_path(path: Path) -> ScanResult` ve `compare_scans(before: ScanResult, after: ScanResult) -> ComparisonResult` ana arayüzlerini kullan. Eşikleri ilk sürümde raporlama sırasında uygula. Tarama sonucunda ham ölçümler saklansın.

## Metriklerin tanımı

### Fiziksel satır aralığı

- `end_lineno - lineno + 1` biçiminde hesapla. Fonksiyon başlığı, gövde, docstring, aradaki yorumlar ve boş satırlar bu aralığa dâhil. Dekoratör satırları aralık dışında. Bu ölçümü raporda **Fiziksel satır aralığı** olarak adlandır.
- İç fonksiyon ayrıca ölçülür. Dış fonksiyonun fiziksel aralığı iç fonksiyonun bulunduğu satırları içerdiğinden proje toplamı için fonksiyon uzunluklarını toplama. Özet için medyan ve maksimum kullan.

### AST tabanlı dallanma puanı

Fonksiyon başına başlangıç puanı `1`. Gövde içinde aşağıdaki katkıları ekle.

| Yapı | Katkı |
|---|---|
| `if`, `elif`, koşullu ifade `a if cond else b` | Her karar için `+1` |
| `for`, `async for`, `while` | Her döngü için `+1` |
| `except`, `except*` | Her yakalayıcı için `+1` |
| `and`, `or` | Her `BoolOp` için operand sayısı eksi bir |
| Comprehension veya generator expression | Her `for` ve her `if` filtresi için `+1` |
| `match` | Her `case` için `+1`. Düz, koşulsuz `_` veya yalın isim yakalama varsayılan dalı için `+0`. Guard varsa ayrıca `+1` |

Tablodaki katkılar aynı yapı içinde birlikte sayılabilir. `else`, `finally`, `with`, `return` ve çağrı düğümü kendi başına puan eklemez. İç fonksiyon, sınıf ve lambda gövdelerindeki kararlar dış fonksiyonun puanına katılmaz. İç fonksiyonlar ve metotlar kendi kayıtları olarak ölçülür. Lambdalar ayrı kayıt üretmez. Dekoratör, imza, varsayılan argüman ve tip belirtimleri gövde puanının dışında kalır. Dıştaki fonksiyon bir yardımcıyı çağırdığında yardımcı gövdesi kendi kaydında ölçülür.

Bu puanı, McCabe yaklaşımından esinlenen **bu araca özgü AST sayım kuralı** olarak açıkla. Araçlar farklı Python yapılarını farklı sayabilir. Bu sözleşmeyi değiştirirsen şema sürümünü ve deney karşılaştırılabilirliğini değerlendir. Yüksek puan, geliştiricinin inceleyebileceği bir sinyaldir.

İlk raporlama eşikleri dallanma puanı için `>= 10`, fiziksel aralık için `>= 50` satır olsun. Eşikleri sunumda proje varsayımı olarak belirt. Metriklere göre sıralamada önce puanı, ardından fiziksel aralığı azalan sırada kullan. Eşitlikleri dosya yolu, nitelikli fonksiyon adı ve başlangıç satırıyla kararlı biçimde çöz.

## Tarama ve dosya sözleşmesi

- Tek `.py` dosyasını veya bir klasörün altındaki `.py` dosyalarını tara. Kaynak kökü klasörse yolları bu köke göre, tek dosyaysa dosya adına göre yaz. Raporlarda ayırıcı `/` olsun.
- `tokenize.open` ile Python kaynak kodu kodlamasına uy. Türkçe dosya isimleri, boşluk içeren yollar ve UTF-8 BOM için test yaz.
- `.git`, `.venv`, `venv`, `__pycache__`, `.pytest_cache`, `.mypy_cache`, `.ruff_cache`, `node_modules`, `build` ve `dist` klasörlerini varsayılan tarama dışında bırak. Dizin bağlantılarını ve Windows junction noktalarını takip etme. Kaynak dosyaları analiz sırasında import etme veya çalıştırma.
- Bir dosya sözdizimi, kodlama veya okuma hatası verirse dosya yolu, hata türü ve varsa satır numarasıyla kaydet. Geçerli diğer dosyaların sonuçlarını üret. Rapor özetinde başarılı, hatalı ve hariç tutulan dosya sayısını ayrı göster.
- Fonksiyon kaydında `path`, `qualified_name`, `kind`, `start_line`, `end_line`, `line_span` ve `branch_score` alanları bulunsun. Metot ve iç fonksiyonlarda sınıf ve fonksiyon adlarını nitelikli ada kat. Örneğin `SentenceSplitter._boundaries`.
- JSON başlığında `schema_version`, `report_type`, `python_version` ve `metric_rules_version` alanları bulunsun. Tarama sonucu `summary`, `functions` ve `issues` içersin. JSON ve HTML’i UTF-8 yaz. Raporda kaynak dosya içeriği, değişken değerleri ve mutlak kullanıcı yolları gösterme. Dinamik HTML metinlerini kaçış işlemiyle güvenli biçimde yaz.
- Girdi yolu geçersizse kullanıcıya anlaşılır hata ver. Geçerli klasörde fonksiyon bulunmazsa sayıları sıfır olan ve durumu açıklayan bir rapor üret. Sözdizimi hatasıyla üretilmiş kısmi taramayı raporda açıkça işaretle.

## Komut satırı ve karşılaştırma

```powershell
python -m kodkalitesi scan 'C:/ornek/Python Projem' --out artifacts/ornek
python -m kodkalitesi compare artifacts/once/scan.json artifacts/sonra/scan.json --out artifacts/karsilastirma
python -m pytest -q
```

- `scan` komutu `scan.json` ve `scan.html` üretir. `compare` komutu `comparison.json` ve `comparison.html` üretir. Her iki komut için `--out` zorunlu olsun. Hedef klasörü gerektiğinde oluştur.
- Çıkış kodu `0` başarılı işlem, `1` geçersiz argüman, geçersiz girdi veya sonuç yazma hatası, `2` kısmi tarama veya kısmi rapor. `argparse` hata işleyişini bu sözleşmeye uyarla. Kısmi karşılaştırma geçerli mevcut kayıtları gösterebilir. Hatalı taranan dosyaların kayıtlarını eklenmiş veya kaldırılmış sayma, o dosya için durumu **Ölçülemedi** göster.
- `path + qualified_name` ile iki sürümü eşleştir. Eşleştirme için satır numarasını kullanma. Her iki sürümde tekil eşleşme varsa önceki değer, sonraki değer ve `sonra - önce` farkını hesapla. Bir tarafta aynı kimlikle birden çok kayıt varsa **Belirsiz eşleşme** olarak göster. Eşleşmeyen kayıtlar **Eklendi** veya **Kaldırıldı** statüsü alır. Dosya taşıma ve fonksiyon yeniden adlandırma bu sürümde ekleme ve kaldırma olarak görünür.
- Hatalı JSON, eksik zorunlu alan veya uyumsuz rapor/metrik sürümünde anlaşılır hata döndür. Aynı girdi ve aynı Python sürümüyle yapılan tekrar taramasında JSON alanları ve sıralama aynı kalsın. Deney tarihi ve çalışma parametrelerini ayrı deney kaydına yaz.

## HTML raporu

Raporu sınıfta ekran görüntüsüyle anlatılabilecek şekilde tasarla. Açılışta taranan dosya, ölçülen fonksiyon ve eşik üstündeki fonksiyon sayısını göster. Altında en yüksek dallanma puanına sahip fonksiyonları tabloyla ver. Tablo dosya, fonksiyon, başlangıç satırı, fiziksel satır aralığı ve dallanma puanını içersin. Tablo üzerinde dosya ve fonksiyon adına göre tek bir arama alanı yeterli.

Karşılaştırma raporunda önce ve sonra değerlerini, imzalı farkı ve eşleşme durumunu yan yana göster. Eklendi, kaldırıldı, ölçülemedi ve belirsiz eşleşme durumları metin olarak okunabilsin. Özet bölümünde eşleşen fonksiyonların maksimum ve medyan puanını ve eşik üstü fonksiyon sayılarını göster. Deney slaydında kullanılmak üzere seçili vaka için karşılaştırma tablosu ve rapor ekran görüntüsü hazırla.

## Deney protokolü

### Vaka 1 · SunTech Çatı Radarı

- Beklenen depo konumu `../projeler/suntech-cati-radari`. Tarama kökü `backend/app/domain`. Test kökü `backend/tests/domain`.
- İlk anlatım adayı `backend/app/domain/hesap/skor.py` içindeki `uygunluk_skoru_hesapla`. Bu fonksiyonu mevcut güneş enerji sistemi, trafo mesafesinin bilinmemesi ve geçersiz girdi gibi sınıfta anlatılabilen durumlarla açıkla. Başlangıç ölçümünden sonra seçimin gerekçesini yaz. Gerekirse `hesap/finans.py` veya `hesap/simulasyon.py` içinden testleri olan bir aday seç ve değişikliğin nedenini deney notuna ekle.
- Sadeleştirme için mevcut çıktı sözleşmesine odaklan. Örneğin `uygunluk_skoru_hesapla` seçilirse, zaten erken dönüşle elenen bir durumun aşağıdaki hesapta yeniden kontrol edilip edilmediğini incele. Skor sınırları, ağırlıklar, yuvarlama ve eksik trafo mesafesi davranışı için mevcut testleri koru. Hedef fonksiyon için gereken ek sınır örneklerini her iki sürüme de aynı test koduyla uygula.
- Her deney kopyasında `backend` dizininden aşağıdaki komutu çalıştır. Hazırlık incelemesinde bu komut **21 test geçti** sonucu verdi. Bu sayı yalnızca başlangıç kontrolüne aittir. Proje tesliminde gerçekten çalıştırılan iki sürümün sonuçlarını kaydet.

```powershell
python -B -m pytest -p no:cacheprovider -o pythonpath=. tests/domain
```

### Vaka 2 · Dijital Asistan

- Beklenen depo konumu `../projeler/dijitalAsistan`. Paket kökü `packages/turkish_rag`. Tarama kökü paket içindeki `src/turkish_rag`.
- İlk anlatım adayı `src/turkish_rag/segment.py` içindeki `SentenceSplitter._boundaries`. Kısaltma, tarih ve liste numarası içeren bir metinle örnekle. Cümle içeriğiyle beraber başlangıç ve bitiş konumları da mevcut testlerde kontrol ediliyor.
- Her deney kopyasında `packages/turkish_rag` eşdeğeri dizinden aşağıdaki komutu çalıştır. Hazırlık incelemesinde bu komut **119 test geçti** sonucu verdi. Aynı testi iki sürümde yeniden çalıştır ve sonuçlarını ayrı kaydet.

```powershell
python -B -m pytest -p no:cacheprovider -o pythonpath=src tests/test_segment.py
```

### Her iki vakaya uygulanacak sıra

1. Depo yolunu, tam Git commit kimliğini, kaynak kapsamını, Python sürümünü ve planlanan test komutunu kaydet. Kaynak veya testlerde yerel değişiklik varsa çalışma kopyasıyla Git sürümünü karıştırma. Karşılaştırmada kullanılan sürümü açıkça belirt.
2. Aynı Git commit’ten iki deney kopyası oluştur. Git’teki izlenen kaynak ve gereken test/fikstür dosyalarını kopyala. `git archive` kullanırsan çıktıyı çalışma alanı içindeki deney dizinine yaz. İki kopyanın aynı başlangıcı kullandığını doğrula. Dosya içeriklerini sunuma taşırken örneği anlamak için gereken kısa kod kesitlerini kullan.
3. **Önce** kopyasında testleri ve taramayı çalıştır. Tarama kapsamı ve ayarlarıyla beraber çıktı dosyalarını sakla. Makul kapsamda aday kodu seç ve seçim nedenini ölçümden önceki davranış senaryosuyla birlikte yaz.
4. **Sonra** kopyasında en az bir seçili fonksiyonu davranışını koruyacak şekilde refaktör et. Yeni bir yardımcı fonksiyon eklendiyse onu da sonuçlarda göster. Bir kararın yardımcıya taşınması, kendiliğinden toplam karmaşıklığın azaldığını göstermez. Hedef fonksiyona ek olarak modüldeki en yüksek puanı ve değişen diğer fonksiyonları incele.
5. İki kopyada aynı test komutları ve girdileriyle koşum yap. Aynı ölçüm kurallarıyla ikinci raporu üret ve iki JSON’u `compare` komutuyla karşılaştır. Geçen, başarısız ve atlanan test sayılarını kaydet. Testler değiştirildiyse nedenini ve hangi iki sürüme uygulandığını kaydet.
6. Vaka tablosunda fonksiyon, önce ve sonra dallanma puanı, önce ve sonra fiziksel aralık, mutlak fark, modül maksimumu ve test sonucu yer alsın. Yüzde fark verilirse yalnızca başlangıç değeri pozitifken `(sonra - önce) / önce × 100` formülünü uygula.
7. `experiments/README.md` içinde kullanılan komutları, kapsamı ve tekrar etme adımlarını yaz. `experiments/results.md` içinde iki vaka tablosunu, kısa refaktör gerekçesini ve sınırlılıkları ver. Çalıştırma gerçekleşmediyse ilgili hücreyi **Ölçülmedi** olarak işaretle. Ölçüm değişmediyse bunu aynen raporla. Testlerin geçtiğini yalnızca çalıştırma çıktısı doğruluyorsa belirt.

### Sonuçların yorumu

Operasyonel başarı, aracın ölçüm ve karşılaştırmayı tekrarlanabilir biçimde üretmesiyle değerlendirilir. Araştırma sonucu ölçümün yönüne bağlıdır. İki farklı örneğin sonuçlarından sektör geneli hakkında çıkarım yapma. Fiziksel satır aralığı kod stili ve yorumlardan etkilenir. Testler yalnızca çalıştırılan senaryolar için davranış kanıtı sağlar. Bir bileşik kalite yüzdesi üretmek yerine hangi fonksiyonun hangi ölçümde nasıl değiştiğini göster.

## Uygulama sırası ve kabul testleri

Geliştirme sırasında her aşamanın kabul testlerini önce yaz ve beklenen nedenle başarısız olduklarını gör. İlgili davranışı ekleyip testleri yeniden çalıştır. Özellikle iç içe kapsamlar, kodlama hataları, bozuk dosyayla kısmi tarama, belirsiz fonksiyon adları ve tekrarlanabilir çıktı için aşağıdaki testleri koru.

### 1. Metrik çekirdeği

- [ ] `FunctionMetric` veri tipini ve `analyze_source` arayüzünü tanımla. Testte düz bir fonksiyonu `1`, `if a and b` içeren fonksiyonu `3`, `if/elif/else` içeren fonksiyonu `3` olarak doğrula.
- [ ] Bir `async for`, bir `except`, tek filtreli bir comprehension ve guard içeren `match` için ayrı beklenen değerleri sabitle. Guard’lı bir literal `case` ve ardından koşulsuz `case _` içeren fonksiyonun puanı `3` olsun.
- [ ] İç fonksiyonun `if` düğümünün dış fonksiyonun puanını artırmadığını, metot adının sınıf adıyla kaydedildiğini ve dekoratörün fiziksel aralığa eklenmediğini doğrula.
- [ ] `python -m pytest -q tests/test_metrics.py` ile çekirdeği doğrula.

### 2. Tarama ve veri modeli

- [ ] `scan_path` akışını uygula. Geçerli ve bozuk bir `.py` dosyası içeren klasörde geçerli ölçümün ve bir hatanın birlikte raporlandığını doğrula.
- [ ] BOM, kodlama bildirimi, Türkçe ve boşluklu yollar, boş klasör, bağlantı, hariç tutulan klasör, tek dosya ve UTF-8 çıktı durumlarını test et. Bağlantı testinde platform izin vermiyorsa atlama nedenini görünür yaz.
- [ ] `python -m pytest -q tests/test_scan.py` ile taramayı doğrula.

### 3. Karşılaştırma ve raporlar

- [ ] Tekil eşleşmenin satır numarası değişse de bulunduğunu doğrula. Örnek kayıtta `7 → 4` farkı `-3` olsun. Ekleme, kaldırma, belirsiz kimlik ve tarama hatası statülerini test et.
- [ ] Tekrarlı tarama JSON çıktısını karşılaştır. Bozuk şema ve HTML’de kaçış gereken dinamik değerleri test et.
- [ ] `python -m pytest -q tests/test_compare.py tests/test_report.py` ile karşılaştırma ve raporları doğrula.

### 4. Komut satırı ve normal kullanım

- [ ] Kullanıcıya dokümante edilen komutlarla örnek projenin iki sürümünü ayrı dizinlere tara ve sonuçları karşılaştır. İki tarama raporu çiftinin ve bir karşılaştırma raporu çiftinin üretildiğini doğrula. Geçersiz girdi için `1`, kısmi tarama için `2` çıkış kodunu test et.
- [ ] HTML dosyasını tarayıcıda aç ve çevrimdışı görünüm, Türkçe karakterler, tablo filtresi ve kıyas ekranını gözle kontrol et.
- [ ] `python -m pytest -q` ile araç testlerini, README komutlarını gerçek bir çıktı klasörüyle doğrula.

### 5. Deneyler ve ders teslimi

- [ ] İki vaka için başlangıç/sadeleştirilmiş taramaları, karşılaştırma raporlarını, test koşumlarını ve kısa kod farklarını hazırla.
- [ ] Sunuma koyduğun sayıları karşılaştırma JSON’larından ve test çıktılarından tek tek doğrula.
- [ ] PPTX dosyasını gerçekten sunum olarak aç veya slaytları render et. Kesik metin, bozuk Türkçe karakter, okunaksız tablo ve kaynak gösterimi açısından her slaytı incele. Akademik özetle slaytların bulgularının tutarlı olduğunu doğrula.

## PowerPoint sunumu ve akademik özet

`teslim/Python-Kod-Kalitesi-Sunum.pptx` dosyasını Türkçe, 16:9 formatında oluştur. Sunum derslikte normal PowerPoint akışıyla anlatılabilsin. Ekran görüntüleri ve tablolar canlı demo gerektirmeden projenin işleyişini göstersin. Resmî süre verilirse slayt sayısını bu süreye uyarla. Başlangıç olarak şu akışı kullan.

| Slayt | İçerik |
|---|---|
| 1 | Proje başlığı, ders, ekip ve 4. başlıkla bağlantı |
| 2 | Bakım sorunu ve araştırma sorusu |
| 3 | İki metriğin tanımı ve kısa bir Python örneği |
| 4 | Kaynaktan AST’ye, metriklere ve HTML raporuna giden akış |
| 5 | SunTech örneği, seçilen fonksiyon ve refaktör gerekçesi |
| 6 | SunTech’in ölçüm tablosu, rapor ekranı ve test sonucu |
| 7 | Dijital Asistan’dan örnek girdi ve ikinci vaka sonucu |
| 8 | Bulgular, sınırlılıklar ve kaynaklar |

SunTech’in önce/sonra ölçümlerini aynı ölçekte göster. Tam ekran terminal veya uzun kod blokları yerine okunur boyutta kısa kod kesiti ve rapor tablosu kullan. Ekip adları ve sunum tarihi verilirse kapakta kullan. Tarih için dersin Excel çizelgesi esas alınır. Sunumdan sonra öğretim elemanının açacağı ödevde istenen teslimler PPTX ve özettir.

`teslim/Akademik-Ozet.md` içinde problem, amaç, yöntem, iki vaka, ölçülen bulgular, sınırlılıklar ve sonuç bölümlerini bir sayfaya sığacak uzunlukta yaz. Öğretim elemanı bir dosya biçimi veya şablon belirtirse özeti o biçime dönüştür. Proje başlığı ve metrik tanımları sunumla aynı olsun. Gerçek sonuçları yaz. Başlangıç kontrolündeki 21 ve 119 test sayılarını, son sürüm çalıştırmalarının kanıtı olarak kullanma.

## Kaynaklar ve tamamlanma ölçütü

- AST yapısı ve Python düğümleri için [Python 3.12 AST dokümantasyonu](https://docs.python.org/3.12/library/ast.html).
- Çevrimsel karmaşıklık yaklaşımı için [NIST SP 500-235](https://www.nist.gov/publications/structured-testing-testing-methodology-using-cyclomatic-complexity-metric).
- İki vaka için gerçek commit kimliklerini ve taranan kaynak yollarını deney raporunda belirt. Sunumda kullanıcıya özel mutlak yollar yerine proje ve modül adlarını kullan.

İş, belgelenen komutlarla tarama ve karşılaştırma çıktıları alınabildiğinde, testler ve ölçümler tekrar edilebildiğinde, kalan sınırlılıklar raporlandığında ve Türkçe PPTX ile akademik özet aynı doğrulanmış bulguları içerdiğinde tamamlanır. Son yanıtında araç, deney sonuçları ve ders teslim dosyalarının konumlarını ver. Doğrulayamadığın adımları dosya ve komutla birlikte belirt.
