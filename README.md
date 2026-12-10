# Python Kod Kalitesi Analiz Aracı

YZM 4313 yazılım kalitesi projesi. Araç, Python fonksiyonlarını ve metotlarını statik olarak ölçer. İki sürüm arasındaki farkları çevrimdışı açılan HTML raporuyla gösterir.

## Araştırma · Python fonksiyonlarında hata tahmini

BugsInPy'nin 17 projesindeki 501 gerçek hatadan 14.242 benzersiz fonksiyon sürümü (808 hatalı) çıkarıldı ve her biri için 21 metrik hesaplandı. Dal sayısını sayan AS1 aracı ile radon karmaşıklığı neredeyse birebir uyuşur (Spearman ρ = 0,995). AS2'de yalnızca lojistik regresyon boyut tabanını geçer (AUC 0,70 ve 0,69, küçük etki). AS3'te çoğunluk oylamasıyla 21 metrikten 9'u kalır ve lojistik regresyonda kayıp olmaz. Aynı hat NASA CM1 üzerinde AUC 0,84 üretir. Bu değer Python verisiyle doğrudan karşılaştırılamaz. [Sonuçlar ve yöntem](experiments/results-faults.md)

Tekrar üretim sırası:

```powershell
python -m pip install -e ".[study]"
git clone --depth 1 https://github.com/soarsmu/BugsInPy experiments/work/BugsInPy
python -B -m experiments.faults.mine
python -B -m experiments.faults.features
python -B -m experiments.faults.run
python -B -m experiments.faults.report
python -B -m experiments.build_paper
npm install --prefix experiments/work/node pptxgenjs@3
node experiments/faults/build_slides.cjs
```

## Araştırma · Test inceleme önceliği

Ekip her fonksiyonu tek tek inceleyemediğinde nereden başlamalı? Araç, fonksiyon ölçümlerini testlerin çalıştırmadığı dal sayısıyla birleştirir. İki gerçek kod tabanındaki 62 kontrollü operatör değişikliğiyle üç sıralama yöntemini karşılaştırdık. SunTech pil simülasyonunda bulguyu yeni davranış testleriyle sınadık. [Çevrimdışı araştırma raporu](experiments/evidence/study/arastirma.html) · [Araştırma sorusu, sonuçlar ve tekrarlama komutları](experiments/study/README.md)

Hazır deney verisiyle öncelik raporunu yeniden oluşturmak için proje kökünde çalıştır:

```powershell
$vaka = 'experiments/evidence/study/suntech-cati-radari'
python -m kodkalitesi prioritize "$vaka/scan.json" "$vaka/coverage.json" --prefix app/domain/hesap --out artifacts/oncelik
```

`artifacts/oncelik/priority.html` tarayıcıda açılır. Kendi projen için aynı kaynak sürümünden bir tarama JSON’u ve coverage.py fonksiyon bilgilerini içeren dal kapsamı JSON’u ver. `--prefix` kapsam belgesindeki dosya yolunun tarama köküne kadar olan bölümüdür. Eşleşme dosya, nitelikli ad ve başlangıç satırını denetler. Eşleşmeyen fonksiyonlar “Ölçülemedi” olarak gösterilir ve komut 2 döndürür.

## Kullanım

Proje kökünde Python 3.12 veya üzeriyle çalıştır. Tarama ve raporlama için Python’un standart kütüphanesi yeterlidir.

```powershell
python -m kodkalitesi scan '../projeler/suntech-cati-radari/backend/app/domain' --out artifacts/suntech
python -m kodkalitesi scan './kodkalitesi' --out artifacts/arac
```

Sürüm karşılaştırması için aynı kaynak kapsamını iki sürümde tara ve raporlarını karşılaştır.

```powershell
python -m kodkalitesi scan 'C:/ornek/once' --out artifacts/once
python -m kodkalitesi scan 'C:/ornek/sonra' --out artifacts/sonra
python -m kodkalitesi compare artifacts/once/scan.json artifacts/sonra/scan.json --out artifacts/fark
```

Tarama `scan.json` ve `scan.html`, karşılaştırma `comparison.json` ve `comparison.html` üretir. HTML dosyasını tarayıcıda aç. Arama alanına fonksiyon veya dosya adı yazarak tabloyu filtreleyebilirsin. Kaynak dosya import edilmeden AST üzerinden incelenir.

| Çıkış kodu | Anlamı |
| --- | --- |
| `0` | İşlem tamamlandı |
| `1` | Argüman, girdi veya çıktı hatası |
| `2` | Kısmi sonuç. Geçerli ölçümler ve hata listesi raporda bulunur |

## Ölçüm kuralları

- **Fiziksel satır aralığı** `bitiş - başlangıç + 1`. Fonksiyonun içindeki boş satır ve yorumlar aralığa girer. Dekoratörler dışarıda kalır.
- **Dallanma puanı** fonksiyon başına 1’den başlar. `if/elif`, koşullu ifade, döngü ve `except` başına puan ekler. Her `and` veya `or` düğümü için operand sayısının bir eksiği kadar puan ekler. Comprehension içindeki her döngü ve filtreyi sayar. `match` için her seçilebilir dalı ve guard’ı sayar, düz koşulsuz varsayılan dal ek puan almaz. İç fonksiyonlar ayrı ölçülür. Formülün ayrıntıları proje planında yer alır. [Proje planı](docs/superpowers/plans/2026-12-01-python-kod-kalitesi-proje-promptu.md)
- **Rapor eşikleri** dallanma puanı ≥ 10 veya fiziksel aralık ≥ 50 satır. Eşik, inceleme önceliği verir.
- **Karşılaştırma kimliği** kaynak köküne göre dosya yolu ve nitelikli fonksiyon adı. Dosya taşıma ve yeniden adlandırma ekleme ve kaldırma olarak görünür. Kısmi taramada hatalı dosyadaki kayıtlar ölçülemedi olarak işaretlenir.
- **Kapsam** bağlantılı dizinlere girilmez. Hariç tutulan dizinlerdeki erişilebilir `.py` dosyaları sayılır. Erişilemeyen dizinlerin içindeki dosya sayısı bilinmez.

## Testler ve deneyler

```powershell
python -m pip install -e '.[test]'
python -B -m pytest -q -p no:cacheprovider
python -B -m experiments.run
```

Deneyde asıl Git depolarından alınan sabit sürümler kullanılır. Testler ve refaktörler çalışma alanındaki deney kopyalarında çalışır. [Deney komutları](experiments/README.md) · [Ölçüm sonuçları](experiments/results.md)

## Ders teslimi

- [PowerPoint sunumu](teslim/Python-Kod-Kalitesi-Sunum.pptx)
- [Bildiri (Word)](teslim/Bildiri.docx)
- [Makale kaynağı](teslim/makale.md)
- [Kullanım kılavuzu (PDF)](teslim/Kullanim-Kilavuzu.pdf)

Kapak ve slaytlardaki ekip bilgisi `teslim/ekip.json` dosyasındadır.
