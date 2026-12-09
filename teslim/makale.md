% MANİSA CELAL BAYAR ÜNİVERSİTESİ
% MÜHENDİSLİK VE DOĞA BİLİMLERİ FAKÜLTESİ
% YAZILIM MÜHENDİSLİĞİ BÖLÜMÜ
% YZM 4313 YAZILIM MÜHENDİSLİĞİ UYGULAMALARI
% Python Projelerinde Fonksiyon Düzeyinde Hata Tahmini: BugsInPy Üzerinde Statik Kod Metriklerinin ve Sınıflandırıcıların Karşılaştırılması
% [EKIP_UYELERI]
% Danışman: Doç. Dr. Emin Borandağ
% [SUNUM_TARIHI]
% Manisa – 2026

# ÖZET

Yazılım ekipleri her fonksiyonu eşit titizlikle test edemez. Hata tahmini, sınırlı test bütçesinin hangi fonksiyonlara harcanacağını statik kod metriklerinden öngörmeyi amaçlar. Bu çalışma, Python için fonksiyon düzeyinde hata tahminini BugsInPy veri setinin 17 projesindeki 501 gerçek hata üzerinde inceler. Hata düzeltme yamalarının eski taraftaki değişen satırları, en içteki fonksiyon kuralıyla fonksiyonlara eşlenmiş ve aynı sürümün kopyaları ayıklanarak 14.242 benzersiz fonksiyon sürümü elde edilmiştir; bunların 808'i (%5,7) hatalıdır. Her fonksiyon için 21 metrik hesaplanmıştır. Üç araştırma sorusu sorulmuştur. Birincisinde geliştirilen statik analiz aracının dallanma puanı radon çevrimsel karmaşıklığı ile karşılaştırılmış, Spearman ρ = 0,995 bulunmuştur; fonksiyonların %95,16'sında puanlar birebir aynıdır. İkincisinde dokuz sınıflandırıcı, gruplu 10 katlı çapraz doğrulamayla yalnızca kod boyutunu kullanan tabanla kıyaslanmıştır. Taban medyan AUC = 0,69 elde etmiştir. Tabanı sınırda anlamlı biçimde geçen tek model lojistik regresyondur (AUC = 0,70; Holm p = 0,049; Cliff's δ = 0,18) ve etki küçüktür. Üçüncüsünde çoğunluk oylamasıyla 21 metrikten dokuzu seçilmiş, lojistik regresyonda AUC değişmemiştir (RF ve kNN'de düşmüştür). Aynı hat NASA CM1 üzerinde AUC = 0,84 üretmiştir. Bulgular, fonksiyon düzeyinde statik metriklerin boyutun ötesinde sınırlı bilgi taşıdığını göstermektedir.

**Anahtar Kelimeler:** Yazılım hata tahmini, Python, BugsInPy, statik kod metrikleri, sınıflandırıcı karşılaştırması, öznitelik seçimi, fonksiyon düzeyi tahmin

# ABSTRACT

Software teams cannot test every function with equal care. Fault prediction tries to decide from static code metrics where a limited testing budget should go. This study examines function-level fault prediction for Python on 501 real bugs from 17 projects in the BugsInPy dataset. Changed lines on the old side of each fix patch were mapped to functions with an innermost-function rule, and duplicate copies of the same version were removed, which left 14,242 unique function versions, 808 of them (5.7%) faulty. Twenty-one metrics were computed for every function. Three research questions were asked. First, the branch score of our static analysis tool was compared with radon cyclomatic complexity, giving a Spearman ρ of 0.995. Second, nine classifiers were compared under grouped 10-fold cross-validation against a baseline that uses code size only. The baseline reached a median AUC of 0.69. Only logistic regression beat it, and only marginally significantly (AUC = 0.70; Holm p = 0.049; Cliff's δ = 0.18), and the effect is small. Third, majority-vote feature selection kept nine of the 21 metrics; AUC was unchanged for logistic regression but fell for RF and kNN. The same pipeline reached an AUC of 0.84 on NASA CM1. The results indicate that function-level static metrics carry little information beyond size.

**Keywords:** Software fault prediction, Python, BugsInPy, static code metrics, classifier comparison, feature selection, function-level prediction

# 1. GİRİŞ

Bir yazılım projesinde test ve inceleme için ayrılan zaman sınırlıdır; binlerce fonksiyonun hepsi aynı derinlikte incelenemez. Hata tahmini, dikkatin önce hangi fonksiyonlara yöneltileceği kararına veri sağlar: statik özellikler ölçülür, geçmiş hatalarla ilişkisi öğrenilir ve yeni kod için hata olasılığı kestirilir.

Literatürdeki çalışmaların büyük bölümü modül ya da dosya düzeyinde yürümüş, özellikle NASA'nın C ve C++ veri setlerine dayanmıştır (Menzies ve ark., 2007). Bu veri setleri eskidir, Python'u kapsamaz ve etiketleri modül düzeyindedir. Python'da hatayı fonksiyona bağlayan gerçek hata kayıtları BugsInPy ile ortaya çıkmıştır (Widyasari ve ark., 2020).

Bu çalışma, dersin kalite haftalarında geliştirilen Python Kod Kalitesi Analiz Aracı'nı gerçek hatalardan türetilmiş etiketlerle bir hata tahmini hattına dönüştürür.

Yöntemin zayıf noktası baştan bellidir: çevrimsel karmaşıklık, Halstead ölçüleri ve satır sayıları kod boyutuyla güçlü biçimde ilişkilidir. Bir model, boyuttan fazlasını öğrendiğini ancak yalnızca boyutu kullanan tabanı geçerek gösterebilir. Bu taban bu nedenle özellikle kurulmuştur.

**Çalışmanın amacı.** Bu çalışmanın amacı, Python projelerinde fonksiyon düzeyinde hata tahmininin ne ölçüde mümkün olduğunu üç soruyla yanıtlamaktır. AS1: aracın dallanma puanı, yerleşik bir araç olan radon'un çevrimsel karmaşıklığıyla ne kadar uyumludur? AS2: yaygın sınıflandırıcılar, yalnızca kod boyutunu kullanan bir tabana göre anlamlı bir kazanç sağlar mı? AS3: çoğunluk oylamasıyla seçilen daha küçük bir metrik kümesi tahmin başarımını korur mu? Aynı hat NASA CM1 üzerinde de çalıştırılmıştır.

# 2. GENEL BİLGİLER

## 2.1. Statik kod metrikleri

Hata tahmininde en sık kullanılan ölçü McCabe'in çevrimsel karmaşıklığıdır; programın akış grafiğindeki bağımsız yol sayısını, pratikte karar noktası sayısının bir fazlasını verir (McCabe, 1976). Halstead ölçüleri operatör ve operand sayılarından hacim, efor ve tahmini hata gibi büyüklükler türetir (Halstead, 1977). Bakım yapılabilirlik indeksi (MI) ise çevrimsel karmaşıklığı, Halstead hacmini ve satır sayısını birleştirir (Coleman ve ark., 1994). Çalışmadaki 21 metrik bu üç ailenin tamamını kapsar; bunlar Python'da radon ile üretilir (Lacchia, 2023).

## 2.2. NASA veri setleri ve sınırlılıkları

Menzies ve arkadaşları, NASA MDP özniteliklerinden Naive Bayes ile umut verici hata tahmincileri öğrenilebileceğini göstermiş, CM1 gibi veri setleri ölçüt olmuştur (Menzies ve ark., 2007). Shepperd ve arkadaşları ise bu veri setlerindeki tekrarlanan ve tutarsız kayıtlara dikkat çekmiştir (Shepperd ve ark., 2013).

## 2.3. Sınıflandırıcı karşılaştırmaları

Lessmann ve arkadaşları birçok sınıflandırıcıyı karşılaştırmış (Lessmann ve ark., 2008); Hall ve arkadaşlarının derlemesi başarımın öznitelik, model ve bağlam seçimine bağlı olduğunu göstermiştir (Hall ve ark., 2012). Karşılaştırmada Friedman testi ve düzeltilmiş ikili sıra testleri kullanılmıştır (Demšar, 2006); modeller scikit-learn ile kurulmuştur (Pedregosa ve ark., 2011).

## 2.4. Fonksiyon düzeyinde tahmin

Giger ve arkadaşları metot düzeyinde hata tahminini önermiş (Giger ve ark., 2012); Pascarella ve arkadaşları ise gerçekçi bir doğrulamada başarımın sanıldığından düşük kaldığını göstermiştir (Pascarella ve ark., 2018).

## 2.5. Danışmanın çalışmaları ve Python için boşluk

Borandağ ve arkadaşları, birden çok öznitelik seçim yönteminin sonuçlarını birleştiren çoğunluk oylaması algoritmasını önermiştir (Borandağ ve ark., 2019). Yücalar ve arkadaşları sınıflandırıcıları birleştirerek tahmin yeteneğini artırmayı incelemiştir (Yücalar ve ark., 2020).

Anılan çalışmaların çoğu C, C++ ya da Java verisine dayanır. Python için fonksiyon düzeyinde, gerçek hatalara dayanan bir karşılaştırma sınırlıdır; bu çalışma bu boşluğu BugsInPy ile doldurmayı hedefler.

# 3. MATERYAL VE YÖNTEMLER

## 3.1. Python Kod Kalitesi Analiz Aracı

Araç, Python kaynak dosyalarını çalıştırmadan, soyut sözdizim ağacı (AST) üzerinden inceler. Her fonksiyon ve metot için iki ölçü üretir. Fiziksel satır aralığı bitiş satırı eksi başlangıç satırı artı birdir. Dallanma puanı ise 1'den başlar ve her if ve elif, koşullu ifade, döngü ve except bloğu için bir puan ekler; and ve or zincirlerinde operand sayısının bir eksiği kadar puan eklenir. Comprehension içindeki döngü ve süzgeçler sayılır, iç fonksiyonlar ayrı ölçülür. Çekirdek yalnızca standart kütüphaneye dayanır; aracın çekirdeği 23 birim testiyle kapsanır.

Refaktör denemesinde SunTech'te uygunluk_skoru_hesapla'nın dallanma puanı 6'dan 5'e, Dijital Asistan'da SentenceSplitter._boundaries'in puanı 13'ten 7'ye düşmüş; testler (21 ve 119) refaktör öncesi ve sonrası geçmiştir.

## 3.2. Veri seti

Veri kaynağı BugsInPy'dir (Widyasari ve ark., 2020). Çalışmada 17 proje ve 501 hata kullanılmıştır; 477 hata en az bir hatalı fonksiyon üretmiştir. Proje kodu çalıştırılmamış; yalnızca düzeltmeden önceki commit'teki dosyalar git show ile okunmuştur.

**Etiketleme.** Her hata için düzeltmenin dokunduğu kaynak dosyalar düzeltmeden önceki commit'teki halleriyle taranır. Yamanın eski taraftaki değişen satırlarıyla satır aralığı örtüşen fonksiyon hatalı, diğerleri temiz sayılır. Bir değişiklik birden çok (iç içe) aralığa düşerse yalnızca değişen satırı içeren en içteki fonksiyon hatalı işaretlenir; böylece iç fonksiyondaki düzeltme dış fonksiyonu yanlışlıkla hatalı göstermez. Test dosyaları (test_*, *_test.py ve tests/ altındakiler) kapsam dışıdır.

**Temiz sınıfın seçimi.** Temiz fonksiyonlar yalnızca düzeltmenin dokunduğu dosyalardan alınmıştır; bu, bölüm 4.6'da tartışılan bir seçim yanlılığı getirir.

**Veri temizliği.** Ham tabloda (functions.csv) 38.517 fonksiyon satırı elde edilmiştir; bunların 829'u hatalıdır (Tablo 3.1'in toplamı). 39 satır radon ayrıştırma hatası vermiştir (IndentationError). 165 satırda radon çevrimsel karmaşıklık üretememiştir, çünkü fonksiyon içinde tanımlı sınıfların metotlarını raporlamaz. Çıkarma sonrası 38.313 satır kalmış, 822'si hatalıdır.

**Tekilleştirme.** Değişmemiş bir dosya, ona dokunan her hatanın anlık görüntüsüne kopyalanır. Tekilleştirme yapılmadığında, temizlik sonrası kalan 822 hatalı satırın 317'sinin başka bir hatanın anlık görüntüsünde temiz etiketli özdeş bir kopyası bulunmuştur (312 karışık sürüm). Bu yüzden aynı sürümler tek kayda indirilmiş (anahtar: proje, dosya yolu, nitelikli ad ve 21 metrik değerinin tümü); bir sürüm herhangi bir hatada hatalıysa hatalı sayılmıştır. Özdeş olmayan ama birbirine çok benzeyen sürümler ayrı kayıt olarak kalabilir. Sonuçta 14.242 benzersiz sürüm kalmış, 808'i (%5,7) hatalıdır.

**Sorunlar.** Hat sekiz sorun kaydetmiştir: beş değişen dosyada hiç fonksiyon bulunmamıştır (modül düzeyi kod ya da metotsuz sınıflar; pysnooper/__init__.py'deki tek def bir docstring içindedir), iki hatada hatalı commit düzeltmenin ebeveyni değil, bir hatada kaynak değişikliği yok. Sayılar Tablo 3.1'dedir.

Tablo 3.1. BugsInPy projelerine göre ham veri sayıları (tekilleştirme öncesi)

| Proje | Hata | Hatalı fonksiyonu olan hata | Dosya | Fonksiyon satırı | Hatalı satır | Sorun |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| PySnooper | 3 | 3 | 8 | 73 | 13 | 2 |
| ansible | 18 | 18 | 19 | 460 | 29 | 0 |
| black | 23 | 22 | 26 | 2.830 | 68 | 0 |
| cookiecutter | 4 | 4 | 5 | 33 | 8 | 1 |
| fastapi | 16 | 15 | 18 | 269 | 47 | 1 |
| httpie | 5 | 5 | 6 | 65 | 7 | 0 |
| keras | 45 | 42 | 56 | 3.470 | 107 | 2 |
| luigi | 33 | 32 | 35 | 1.621 | 52 | 0 |
| matplotlib | 30 | 28 | 36 | 4.001 | 40 | 1 |
| pandas | 169 | 162 | 212 | 16.762 | 251 | 0 |
| sanic | 5 | 3 | 4 | 174 | 3 | 1 |
| scrapy | 40 | 39 | 49 | 715 | 61 | 0 |
| spacy | 10 | 7 | 11 | 294 | 8 | 0 |
| thefuck | 32 | 32 | 36 | 231 | 43 | 0 |
| tornado | 16 | 16 | 19 | 1.369 | 20 | 0 |
| tqdm | 9 | 7 | 10 | 343 | 11 | 0 |
| youtube-dl | 43 | 42 | 54 | 5.807 | 61 | 0 |

Tablo ham satırlara aittir; tekilleştirme sonrası 14.242 benzersiz sürüm kalmıştır.

## 3.3. Öznitelikler

21 öznitelik hesaplanmıştır: aracımızdan dallanma puanı ve satır aralığı; radon'dan çevrimsel karmaşıklık, satır sayıları, Halstead ölçüleri ve bakım yapılabilirlik indeksi (MI). Öznitelikler log(1+x) dönüşümünden geçirilmiştir (negatifler önce sıfıra kırpılmıştır).

## 3.4. Modeller ve değerlendirme

**Sınıflandırıcılar.** Dokuz sınıflandırıcı karşılaştırılmıştır: lojistik regresyon (LR), Naive Bayes (NB), karar ağacı (DT), k-en yakın komşu (kNN), rastgele orman (RF), yumuşak oylamalı topluluk (Voting; LR, NB ve RF), Bagging, AdaBoost ve gradyan artırma (GBM). LR, DT ve RF dengeli sınıf ağırlığı kullanır; diğerleri kullanmaz. Tohum 0'dır.

**Tabanlar.** Biri sınıf oranına göre rastgele tahmin eden, diğeri yalnızca SLOC ile çalışan lojistik regresyon (boyut tabanı) olmak üzere iki taban kullanılmıştır. Karmaşıklık ölçüleri boyutla ilişkili olduğundan karşılaştırmanın asıl hakemi ikincisidir.

**Doğrulama.** Tüm satırlar birleştirilmiş ve proje ile dosya yolundan oluşan grup anahtarıyla gruplu, katmanlı 10 katlı çapraz doğrulama uygulanmıştır; böylece aynı fonksiyon hem eğitimde hem testte yer almaz.

**Ölçütler.** AUC, F1 ve MCC, katman başına hesaplanıp katmanlar arası medyanla raporlanmıştır. Pozitif sınıf nadir olduğundan F1 ve MCC 0,5 eşiğine bağlıdır; birincil ölçüt eşikten bağımsız AUC'dir.

**İstatistik.** Modellerin genel farkı Friedman testiyle sınanmıştır. Her modelin katman AUC'leri boyut tabanıyla Wilcoxon işaretli sıra testiyle karşılaştırılmış, p değerleri Holm yöntemiyle düzeltilmiştir. Etki büyüklüğü Cliff's δ ile verilmiştir; |δ| < 0,147 ihmal edilebilir, < 0,33 küçük, < 0,474 orta, daha büyüğü büyük kabul edilmiştir.

## 3.5. AS3: çoğunluk oylaması

Borandağ ve ark.'nın (2019) fikrini izleyerek ANOVA F, karşılıklı bilgi ve rastgele orman önemi yöntemlerinin her biri metriklerin en iyi yarısını seçer; en az iki yöntemin seçtikleri tutulur. Seçim tüm veride bir kez yapılarak metrik listesi elde edilmiş, başarım ise seçimin her katmanın eğitim kısmında yeniden yapıldığı düzenle ölçülmüştür; bu, test verisinden sızmayı önler.

## 3.6. NASA CM1

Aynı sınıflandırıcılar NASA CM1 veri setinde (498 modül, 49 hatalı) çalıştırılmıştır. Dosya grubu olmadığından gruplu olmayan, katmanlı 10 katlı doğrulama kullanılmış, öznitelikler log dönüşümünden geçirilmiştir.

## 3.7. Donanım ve yazılım

Python 3.13.5, scikit-learn 1.8.0, scipy 1.17.1, numpy 2.3.5 ve radon 6.0.1 kullanılmıştır; tohum 0'dır. İki koşum bayt düzeyinde özdeş results.json ve folds.csv üretmiştir.

# 4. ARAŞTIRMA BULGULARI VE TARTIŞMA

## 4.1. AS1: aracın dallanma puanı ile radon çevrimsel karmaşıklığı

14.242 fonksiyon sürümünde aracın dallanma puanı ile radon çevrimsel karmaşıklığı arasındaki Spearman korelasyonu ρ = 0,995'tir ve puanların %95,16'sı (13.553 fonksiyon) birebir aynıdır. Fark, radon çevrimsel karmaşıklığından aracın dallanma puanının çıkarılmasıyla bulunur ve olduğu yerde çoğunlukla 1 veya 2 puandır (sırasıyla 516 ve 116 fonksiyon); pozitif değer radon'un daha yüksek puan verdiği anlamına gelir. Fonksiyonların %96,93'ünde fark, with, assert, döngü else ve try else yapılarının toplamına tam eşittir (radon bunları sayar, araç saymaz); sıfırdan farklı 689 farkın 616'sı (%89,4) bu yapılarla açıklanır. Kalan uyuşmazlık, yapı toplamı pozitif olduğu hâlde farkı sıfır olan 364 fonksiyonu da içerir; bu fonksiyonlarda sayımlar birbirini götürmekte ya da araç radon'un saymadığı bir şeyi saymaktadır.

## 4.2. AS2: sınıflandırıcı karşılaştırması

Boyut tabanı, yalnızca SLOC ile medyan AUC = 0,69 elde etmiştir. Bu değer rastgele tahminin (AUC = 0,51) belirgin üzerindedir. Genel fark Friedman testiyle anlamlıdır (p < 0,001). İkili karşılaştırmalar Tablo 4.1'de, katman bazlı AUC dağılımları Şekil 4.1'de verilmiştir.

Tablo 4.1. AS2: sınıflandırıcıların gruplu 10 katlı çapraz doğrulamadaki medyan sonuçları ve boyut tabanına karşı Holm düzeltmeli p değerleri

| Model | AUC | F1 | MCC | Holm p | Cliff's δ |
| --- | ---: | ---: | ---: | ---: | ---: |
| LR | 0,70 | 0,17 | 0,15 | 0,049 | 0,18 |
| NB | 0,67 | 0,16 | 0,10 | 0,252 | −0,12 |
| DT | 0,49 | 0,12 | 0,05 | 0,018 | −1,00 |
| kNN | 0,62 | 0,00 | 0,00 | 0,018 | −0,56 |
| RF | 0,56 | 0,03 | 0,00 | 0,018 | −0,86 |
| Voting | 0,67 | 0,18 | 0,12 | 0,035 | −0,24 |
| Bagging | 0,67 | 0,04 | 0,11 | 0,049 | −0,22 |
| AdaBoost | 0,70 | 0,00 | 0,00 | 0,375 | 0,06 |
| GBM | 0,70 | 0,02 | 0,03 | 0,252 | 0,14 |

![Şekil 4.1. Modellerin katman bazlı AUC dağılımı (kesikli çizgi: yalnızca boyut kullanan tabanın medyanı)](experiments/evidence/faults/auc.png)

Tabanı sınırda anlamlı biçimde geçen tek model lojistik regresyondur (AUC = 0,70; Holm p = 0,049). Ancak etki küçüktür (Cliff's δ = 0,18) ve medyan AUC farkı yaklaşık 0,02'dir. AdaBoost ve GBM tabanla aynı düzeydedir (AUC = 0,70, anlamlı fark yok). Naive Bayes de anlamlı bir fark göstermemiştir (p = 0,252). Karar ağacı, kNN, rastgele orman, Voting ve Bagging ise tabandan anlamlı olarak kötüdür.

Bu örüntü, boyut karıştırıcısıyla uyumludur: fonksiyon düzeyinde statik metrikler boyuttan öte çok az bilgi taşır. Bu sonuç yöntemin başarısızlığı değil, boyut etkisinin güçlü olduğunun göstergesidir.

Ağaç tabanlı modellerin tabandan kötü çıkması için olası açıklama doğrulama düzenidir: dosya bazlı gruplama nedeniyle test katmanındaki fonksiyonlar, eğitimde görülen dosyalardan farklı kod kalıplarına aittir. Derin ağaç ve topluluk modelleri projeye özgü kalıpları ezberleyerek aşırı uyum göstermiş, doğrusal model ise "daha büyük, daha riskli" ilişkisini öğrendiğinden daha iyi genelleşmiş olabilir (DT'nin AUC'si 0,49'dur).

F1 ve MCC düşüktür; pozitif sınıf nadirdir (%5,7) ve kNN, AdaBoost ile GBM 0,5 eşiğinde neredeyse hiç hatalı tahmini üretmez (kNN ve AdaBoost'ta F1 = 0,00). Bu iki ölçüt eşiğe bağlı olduğundan birincil ölçüt eşikten bağımsız AUC'dir; AUC sıralama kalitesini ölçer.

## 4.3. AS3: çoğunluk oylamasıyla öznitelik seçimi

Çoğunluk oyuyla 21 metrikten dokuzu seçilmiştir: branch_score, radon_cc, lloc, sloc, N1, length, effort, time ve mi. Tablo 4.2, seçimin her katmanda eğitim verisi içinde yeniden yapıldığı düzenin AUC'sini tüm metriklerle karşılaştırır.

Tablo 4.2. AS3: katman içi öznitelik seçimli ve seçimsiz medyan AUC

| Model | AUC (seçimli) | AUC (tüm metrikler) |
| --- | ---: | ---: |
| Rastgele | 0,51 | 0,51 |
| LR | 0,70 | 0,70 |
| NB | 0,68 | 0,67 |
| DT | 0,49 | 0,49 |
| kNN | 0,60 | 0,62 |
| RF | 0,51 | 0,56 |
| Voting | 0,66 | 0,67 |
| Bagging | 0,67 | 0,67 |
| AdaBoost | 0,69 | 0,70 |
| GBM | 0,69 | 0,70 |

Yalnızca lojistik regresyonda AUC değişmemiştir (0,70'e karşı 0,70); seçimli LR'nin boyut tabanına karşı farkı anlamlı değildir (Holm p = 0,336). Metriklerin yarısından azıyla AUC korunmuş, ancak LOC'tan farkın anlamlılığı kaybolmuştur (0,049 → 0,336); bu, Borandağ ve ark.'nın (2019) sonucuyla uyumludur. Ancak RF 0,56'dan 0,51'e, kNN 0,62'den 0,60'a düşmüştür; bulgu bu nedenle tüm sınıflandırıcılara genellenemez.

## 4.4. NASA CM1 ile karşılaştırma

Aynı hat NASA CM1'de (498 modül, 49 hatalı) lojistik regresyonla AUC = 0,84 vermiştir (Tablo 4.3); Python verisindeki en iyi değer 0,70'tir. CM1 aynı anda boyut, etiket düzeyi, dil ve doğrulama türü bakımından farklıdır; bu yüzden fark tek bir nedene bağlanamaz. Olası açıklamalar, etiket tanımlarının ve veri kalitesinin farklı olmasıdır; CM1'in belgelenmiş kalite sorunları vardır (Shepperd ve ark., 2013). Bir veri setinin diğerinden "daha iyi" olduğu sonucu çıkarılmamıştır.

Tablo 4.3. NASA CM1 üzerinde AUC ve MCC (katmanlı 10 katlı doğrulama, medyan)

| Model | AUC | MCC |
| --- | ---: | ---: |
| Rastgele | 0,44 | −0,11 |
| LR | 0,84 | 0,40 |
| NB | 0,80 | 0,23 |
| DT | 0,58 | 0,14 |
| kNN | 0,74 | 0,00 |
| RF | 0,80 | 0,00 |
| Voting | 0,82 | 0,25 |
| Bagging | 0,75 | 0,00 |
| AdaBoost | 0,76 | −0,02 |
| GBM | 0,72 | −0,05 |

Rastgele ormanın CM1'de (0,80) Python'dan (0,56) çok daha iyi olması, gruplu doğrulamanın ağaç modellerini cezalandırdığı yorumuyla uyumlu olabilir; ancak CM1'de grup bilgisi yoktur ve veri setleri başka açılardan da farklıdır.

## 4.5. Ek bulgu: test zayıflığı ve pil vakası

SunTech'in 30 hesaplama fonksiyonundan 24'ünde karşılaştırma operatörü vardı; 53 değişiklikten mevcut testler 8'ini yakaladı, 45'i sağ kaldı. SunTech'te ilk beş fonksiyon, uzunluk sıralamasında 45 sağ kalan değişikliğin 13'üne (%28,9), dallanma ve çalıştırılmamış dal sıralamalarında 15'er tanesine (%33,3) ulaştı; rastgele beş fonksiyon için beklenen getiri 9,375'tir.

SunTech'in pil_simule_et fonksiyonunun dallanma puanı 21, uzunluğu 147 satırdı. Ölçülen 14 dalın üçü başlangıç testlerinde çalışmıyor ve denenen üç operatör değişikliğini de mevcut 21 test kaçırıyordu. İki ek senaryo (sıfıra bölme durumları; %81 verimle şarj ve deşarj) tasarlandı; genişletilmiş 24 testin tamamı özgün sürümde geçti ve üç değişikliği de yakaladı. Refaktörde pilsiz tasarruf hesabı ayrı yardımcıya taşındı: hedefin puanı 21'den 17'ye, aralığı 147'den 125'e indi; yardımcı 5 puan aldı ve modül toplamı 22'den 23'e çıktı. 180 girdili karşılaştırmada sonuçlar refaktör öncesi ve sonrası eşleşti.

Metrikler, test eksiği olan bölgeleri işaret eden bir öncelik olabilir; iki vakadan genelleme yapılamaz.

## 4.6. Geçerlilik tehditleri

1. **Etiket gürültüsü.** Düzeltme commit'i ilgisiz değişiklikler içerebilir.
2. **Seçim yanlılığı.** Temiz fonksiyonlar yalnızca düzeltilen dosyalardan alınmıştır.
3. **Tekilleştirme anahtarı.** Özdeş kodun vekili metrik değerleridir; metrikleri aynı farklı kodlar birleşmiş olabilir.
4. **Fonksiyon sonrası eklemeler.** Fonksiyondan hemen sonra eklenen satırlar o fonksiyona atfedilmiştir.
5. **Test dosyası sezgisi.** Yardımcı modüller dışarıda kalmış olabilir.
6. **Halstead sıfırları.** radon, operatör içermeyen fonksiyonlarda sıfır verir.
7. **Genelleme.** 17 proje tüm ekosistemi temsil etmez.
8. **Doğrulama birimi.** Gruplama dosyaya göredir, projeye göre değil.
9. **Bağımsızlık.** On katın AUC'leri eğitim verisini paylaşır; Wilcoxon testinin bağımsızlık varsayımı yaklaşık olarak sağlanır ve p değerleri büyük olasılıkla iyimserdir (Nadeau ve Bengio, 2003).

# 5. SONUÇ VE ÖNERİLER

1. 14.242 benzersiz fonksiyon sürümünden oluşan, 808'i (%5,7) hatalı bir Python veri seti üretilmiştir.
2. Araç dallanma puanı radon çevrimsel karmaşıklığıyla Spearman ρ = 0,995 düzeyinde uyumludur; puanların %95,16'sı birebir aynıdır.
3. Boyut tabanı medyan AUC = 0,69 elde etmiştir; yalnızca lojistik regresyon bunu sınırda anlamlı biçimde geçmiştir (AUC = 0,70; Holm p = 0,049; Cliff's δ = 0,18); statik metrikler boyutun ötesinde az bilgi taşır.
4. Çoğunluk oylamasıyla 21 metrikten dokuzu seçilmiş; AUC yalnızca lojistik regresyonda değişmemiş, RF ve kNN'de düşmüştür.
5. NASA CM1'de aynı hat AUC = 0,84 üretmiştir.
6. Metrikler test eksiği olan fonksiyonları işaret edebilir; projeler arası doğrulama gelecek çalışmadır.

# KAYNAKLAR

Borandağ, E., Özçift, A., Kılınç, D., Yücalar, F. (2019). Majority vote feature selection algorithm in software fault prediction. Computer Science and Information Systems, 16(2), 515–539. https://doi.org/10.2298/CSIS180312039B

Coleman, D., Ash, D., Lowther, B., Oman, P. (1994). Using metrics to evaluate software system maintainability. Computer, 27(8), 44–49. https://doi.org/10.1109/2.303623

Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. Journal of Machine Learning Research, 7, 1–30. https://jmlr.org/papers/v7/demsar06a.html

Giger, E., D'Ambros, M., Pinzger, M., Gall, H.C. (2012). Method-level bug prediction. Proceedings of the ACM-IEEE International Symposium on Empirical Software Engineering and Measurement (ESEM), 171–180. https://doi.org/10.1145/2372251.2372285

Hall, T., Beecham, S., Bowes, D., Gray, D., Counsell, S. (2012). A systematic literature review on fault prediction performance in software engineering. IEEE Transactions on Software Engineering, 38(6), 1276–1304. https://doi.org/10.1109/TSE.2011.103

Halstead, M.H. (1977). Elements of Software Science. Elsevier, New York.

Lacchia, M. (2023). Radon (Sürüm 6.0.1) [Yazılım]. https://radon.readthedocs.io

Lessmann, S., Baesens, B., Mues, C., Pietsch, S. (2008). Benchmarking classification models for software defect prediction: A proposed framework and novel findings. IEEE Transactions on Software Engineering, 34(4), 485–496. https://doi.org/10.1109/TSE.2008.35

McCabe, T.J. (1976). A complexity measure. IEEE Transactions on Software Engineering, SE-2(4), 308–320. https://doi.org/10.1109/TSE.1976.233837

Menzies, T., Greenwald, J., Frank, A. (2007). Data mining static code attributes to learn defect predictors. IEEE Transactions on Software Engineering, 33(1), 2–13. https://doi.org/10.1109/TSE.2007.256941

Nadeau, C., Bengio, Y. (2003). Inference for the generalization error. Machine Learning, 52(3), 239–281. https://doi.org/10.1023/A:1024068626366

Pascarella, L., Palomba, F., Bacchelli, A. (2018). Re-evaluating method-level bug prediction. 2018 IEEE 25th International Conference on Software Analysis, Evolution and Reengineering (SANER), 592–601. https://doi.org/10.1109/SANER.2018.8330264

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O. ve ark. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html

Shepperd, M., Song, Q., Sun, Z., Mair, C. (2013). Data quality: Some comments on the NASA software defect datasets. IEEE Transactions on Software Engineering, 39(9), 1208–1215. https://doi.org/10.1109/TSE.2013.11

Widyasari, R., Sim, S.Q., Lok, C., Qi, H., Phan, J., Tay, Q. ve ark. (2020). BugsInPy: A database of existing bugs in Python programs to enable controlled testing and debugging studies. Proceedings of the 28th ACM Joint Meeting on European Software Engineering Conference and Symposium on the Foundations of Software Engineering (ESEC/FSE), 1556–1560. https://doi.org/10.1145/3368089.3417943

Yücalar, F., Özçift, A., Borandağ, E., Kılınç, D. (2020). Multiple-classifiers in software quality engineering: Combining predictors to improve software fault prediction ability. Engineering Science and Technology, an International Journal, 23(4), 938–950. https://doi.org/10.1016/j.jestch.2019.10.005

# EKLER

## Ek A. Tekrar üretim komutları

Aşağıdaki komutlar proje kökünde çalıştırılır; Python 3.12 veya üzeri gerekir.

python -m pip install -e '.[study]'
git clone --depth 1 https://github.com/soarsmu/BugsInPy experiments/work/BugsInPy
python -B -m experiments.faults.mine
python -B -m experiments.faults.features
python -B -m experiments.faults.run
python -B -m experiments.faults.report
python -B -m pytest -q
python -m experiments.build_paper


mine komutu BugsInPy projelerini klonlayıp etiketli tabloyu üretir, features radon metriklerini ekler, run AS1–AS3 ve CM1'i koşar, report tablo ve şekli yazar.

## Ek B. Ekip iş bölümü

[EKIP_IS_BOLUMU]
