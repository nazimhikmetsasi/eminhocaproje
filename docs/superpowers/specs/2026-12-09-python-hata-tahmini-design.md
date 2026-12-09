# Tasarım · Python Projelerinde Fonksiyon Düzeyinde Hata Tahmini

**Ders** · YZM 4313 Yazılım Mühendisliği Uygulamaları · Doç. Dr. Emin Borandağ
**Tarih** · 2026-12-09 · **Durum** · Uygulandı
**Sapma (2026-12-09)** · Fonksiyon sürümleri hata anlık görüntüleri arasında tekilleştirildi.

## Neden yön değişiyor

Hocanın ders materyalleri (Hafta-1 tanıtım, Hafta-4 Yazılım Kalite) şunu gösteriyor:

- Proje notu %40 eder. Teslim edilecekler **PowerPoint sunumu** ve **Word dosyası olarak bildiri veya makale**. Bir sayfalık Markdown özet bu şartı karşılamaz.
- Kalite haftası radon (CC, MI, raw, Halstead), SonarQube ve NASA CM1 hata veri seti üzerine kurulu.
- Hocanın kendi araştırma alanı makine öğrenmesiyle yazılım hata tahmini: Borandağ vd. (ComSIS, 2018) çoğunluk oylamalı öznitelik seçimi, Yucalar vd. (2020) PROMISE verisinde topluluk sınıflandırıcılar.

Mevcut proje, yani kendi AST aracı ve iki fonksiyonluk refaktör deneyi, bu çizginin dışında kalıyor ve dört kişilik bir ekip için ince. Yeni yön, mevcut aracı koruyor ve onu hocanın alanındaki bir araştırmanın ölçüm katmanı yapıyor.

## Araştırma soruları

- **AS1 · Ölçümün geçerliliği.** Aracın dallanma puanı radon'un çevrimsel karmaşıklığıyla ne kadar uyumlu? Uyum Spearman korelasyonuyla ölçülür. Farklar `with`, `assert`, comprehension ve `match` sayımına göre gruplanıp açıklanır.
- **AS2 · Hata tahmini.** Fonksiyon düzeyindeki statik metrikler gerçek hatalı Python fonksiyonlarını ayırt edebiliyor mu? Hangi sınıflandırıcı en iyi sonucu veriyor? Sonuç, yalnızca satır sayısına dayalı bir tabanla karşılaştırıldığında nasıl?
- **AS3 · Öznitelik seçimi.** Hocanın çalışmasındaki gibi birden fazla filtre yönteminin çoğunluk oyuyla seçilen metrikler performansı koruyor mu? Hangi metrikler öne çıkıyor?
- **Ek bulgu · Test zayıflığı.** Mevcut mutasyon ve test önceliği çalışması kısa bir bölüm olarak kalır. Ölçeği büyütülmez.

## Veri

- **Kaynak.** BugsInPy (Widyasari vd., ESEC/FSE 2020). 17 gerçek Python projesinden 493 hata içerir. Her hata için hatalı ve düzeltilmiş commit kimliği ile düzeltme yaması verilir.
- **Etiketleme.** Her hata için düzeltmeden önceki commit kullanılır. Düzeltmenin dokunduğu kaynak dosyalardaki tüm fonksiyonlar ölçülür. Yamanın eski taraftaki değişen satırlarıyla örtüşen fonksiyonlar **hatalı**, kalanlar **temiz** etiketi alır. Test dosyaları kapsam dışıdır.
- **İç içe fonksiyonlar.** Dış fonksiyonun satır aralığı iç fonksiyonu da kapsar. Değişen bir satır birden fazla fonksiyonun aralığına düşerse yalnızca onu içeren en içteki fonksiyon hatalı sayılır. Aksi halde iç fonksiyondaki bir düzeltme dış fonksiyonu da yanlışlıkla hatalı gösterir.
- **Temiz sınıfın seçimi.** Temiz fonksiyonlar yalnızca düzeltmenin dokunduğu dosyalardan alınır. Böylece veri yönetilebilir kalır. Ancak bu fonksiyonlar zaten hatalı bir dosyada bulunduğu için seçim yanlılığı oluşur; bu durum geçerlilik tehditlerinde yazılır.
- **Sıra.** Hat önce üç küçük projede (tqdm, httpie, black) uçtan uca doğrulanır, ardından 17 projenin tamamı işlenir. Klonlar D: sürücüsünde, Git'e girmeyen `experiments/work/` altında tutulur.
- **Erişim.** Projeler `git clone --filter=blob:none` ile çekilir ve dosyalar `git show <commit>:<yol>` ile okunur. Hiçbir proje kodu çalıştırılmaz ve BugsInPy'nin çalışma ortamı kurulmaz.
- **Yeniden kullanım.** Okunan dosyalar geçici bir klasöre yazılıp `scan_path` ile taranır. Bu, `experiments/study/run.py` içindeki mevcut kalıptır; kodlama, BOM ve sözdizimi hatası yönetimini hazır ve testli olarak getirir.
- **Ayrıştırma hataları.** Python 3.13 AST'si eski sözdizimini okuyamayabilir. Böyle dosyalar aracın mevcut kısmi tarama mekanizmasıyla kayda geçer ve sayıları raporlanır.
- **Referans veri.** Hocanın verdiği NASA CM1 (`cm1.csv`). Aynı sınıflandırıcılar burada da koşulur ve sonuçlar Python verisiyle yan yana konur.

## Öznitelikler

- Mevcut araçtan dallanma puanı ve fiziksel satır aralığı.
- radon'dan fonksiyon başına çevrimsel karmaşıklık, raw (LOC, LLOC, SLOC, yorum, boş satır, çok satırlı metin), Halstead (h1, h2, N1, N2, kelime dağarcığı, uzunluk, hacim, zorluk, efor, zaman, tahmini hata) ve bunlardan hesaplanan bakım yapılabilirlik indeksi.
- radon sonuçları tarama kayıtlarına dosya yolu, nitelikli ad ve başlangıç satırıyla bağlanır. `kodkalitesi/priority.py` coverage verisini aynı anahtarla bağlıyor.
- radon yalnızca çalışma bağımlılığıdır (`[study]`). Analiz aracının çekirdeği standart kütüphaneyle kalır.

## Modeller ve değerlendirme

- **Sınıflandırıcılar.** Lojistik regresyon, Naive Bayes, karar ağacı, k-NN ve rastgele orman. Topluluklar: soft voting, bagging, AdaBoost ve gradient boosting (scikit-learn).
- **Tabanlar.** Rastgele sınıflandırıcı ve yalnızca LOC kullanan lojistik regresyon. Karmaşıklık metrikleri boyutla güçlü ilişkili olduğundan boyut tabanı şarttır.
- **Doğrulama.** Tüm projelerin verisi birleştirilir ve gruplu 10 katlı çapraz doğrulama yapılır. Grup, proje ve dosya yoludur. Aynı dosya birden fazla hatada yeniden kopyalandığı için aynı fonksiyon farklı katmanlara düşüp eğitimden teste sızabilirdi; dosya gruplaması bunu önler. Projeler arası doğrulama (proje bazında birini-dışarıda-bırak) isteğe bağlıdır ve yalnızca takvimde zaman kalırsa yapılır.
- **Ölçütler.** AUC, F-ölçüsü ve MCC. Sınıf dengesizliği `class_weight` ile ele alınır.
- **İstatistik.** Sınıflandırıcıların genel farkı Friedman testiyle sınanır. İkili karşılaştırmalarda Holm düzeltmeli Wilcoxon testi kullanılır, etki büyüklüğü Cliff's delta ile verilir.
- **Öznitelik seçimi.** ANOVA F, karşılıklı bilgi ve rastgele orman önemi yöntemlerinin her biri metriklerin en iyi yarısını seçer. En az iki yöntemin seçtiği metrikler kullanılır.

## Kod yerleşimi

Mevcut `experiments/` düzeni izlenir:

| Dosya | Sorumluluk |
|---|---|
| `experiments/faults/mine.py` | BugsInPy meta verisi ve yamalar → etiketli fonksiyon satırları (CSV) |
| `experiments/faults/features.py` | Aracın ve radon'un metriklerini satırlara ekler |
| `experiments/faults/models.py` | Sınıflandırıcılar, doğrulama, öznitelik seçimi, istatistik testleri |
| `experiments/faults/report.py` | Tablo ve şekiller (bildiri ve sunum için) |
| `experiments/evidence/faults/` | Veri seti, sonuç JSON/CSV'leri ve şekiller |
| `tests/test_faults_*.py` | Her modülün testleri (etiketleme, madencilik, öznitelikler, modeller, rapor) |

## Teslim dosyaları

- **`teslim/Bildiri.docx`** · Türkçe makale. Bölümler: Özet/Abstract, Giriş, Literatür, Materyal ve Yöntem, Bulgular ve Tartışma, Sonuç, Kaynaklar. Times New Roman 12 punto ve 1,5 satır aralığı kullanılır (bölüm şablonu). Hedef uzunluk 10–15 sayfa. Şablon %30 benzerlik sınırı koyduğu için metin özgün yazılır.
- **`teslim/Python-Kod-Kalitesi-Sunum.pptx`** · Mevcut üretici betikle yeniden kurulur. 15 dakikalık anlatım varsayılır, bu da 12–14 slayt eder. Tek kişinin anlatabileceği akışta olur ve bir slayt ekip iş bölümünü gösterir.
- Eski refaktör deneyi sunumda aracın kullanım örneği (demo) olarak kalır, araştırma iddiası olarak sunulmaz. `teslim/Akademik-Ozet.md` bildiriyle değiştirilir.

## Ekip iş bölümü (sunum ve bildiri için)

1. Veri seti madenciliği ve etiketleme (BugsInPy).
2. Metrik çıkarımı ve araç geçerliliği (AS1).
3. Sınıflandırıcılar, öznitelik seçimi ve istatistik (AS2, AS3).
4. Ek test zayıflığı bulgusu, bildiri yazımı ve sunum.

## Takvim (2 hafta, teslim yaklaşık 2026-12-23)

| Gün | İş |
|---|---|
| 1 | Pilot: 3 projede madencilik, etiketleme ve tarama |
| 2–3 | 17 projenin tamamı ve veri seti özeti |
| 4 | radon metrikleri ve AS1 |
| 5–7 | Sınıflandırıcılar, istatistik testleri, AS3 ve NASA CM1 |
| 8–11 | Makale |
| 12–13 | Sunum ve sayıların son kontrolü |
| 14 | Yedek gün |

Takvim kayarsa önce NASA CM1 karşılaştırması, sonra AS3 çıkarılır. Ek test bölümü zaten hazır olduğu için makalede bir paragraf olarak kalır.

## Geçerlilik tehditleri (bildiride yer alacak)

- Düzeltme commit'leri hatayla ilgisiz değişiklikler de içerebilir, bu da etiket gürültüsü yaratır.
- BugsInPy her hata için tek bir düzeltme verir. Temiz etiketli bir fonksiyonda henüz bulunmamış bir hata olabilir.
- Metrikler boyutla ilişkilidir; bu yüzden boyut tabanı raporlanır.
- Temiz fonksiyonlar yalnızca düzeltilen dosyalardan seçildi. Proje genelindeki hatalı/temiz oranı ve model performansı farklı olabilir.
- 17 projeden Python ekosisteminin geneline çıkarım yapılamaz.

## Tamamlanma ölçütü

Veri seti ve tüm sonuçlar tek komut dizisiyle yeniden üretilebilir olmalı. Bildirideki ve sunumdaki her sayı `evidence/faults` altındaki dosyalardan doğrulanmalı. `python -B -m pytest -q` geçmeli. Bildiri Word dosyası olarak açılıp her sayfası kontrol edilmeli.
