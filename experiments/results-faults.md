# Hata tahmini sonuçları

## Veri seti

| Proje | Hata | Hatalı fonksiyonu olan hata | Dosya | Fonksiyon | Hatalı | Sorun |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| PySnooper | 3 | 3 | 8 | 73 | 13 | 2 |
| ansible | 18 | 18 | 19 | 460 | 29 | 0 |
| black | 23 | 22 | 26 | 2830 | 68 | 0 |
| cookiecutter | 4 | 4 | 5 | 33 | 8 | 1 |
| fastapi | 16 | 15 | 18 | 269 | 47 | 1 |
| httpie | 5 | 5 | 6 | 65 | 7 | 0 |
| keras | 45 | 42 | 56 | 3470 | 107 | 2 |
| luigi | 33 | 32 | 35 | 1621 | 52 | 0 |
| matplotlib | 30 | 28 | 36 | 4001 | 40 | 1 |
| pandas | 169 | 162 | 212 | 16762 | 251 | 0 |
| sanic | 5 | 3 | 4 | 174 | 3 | 1 |
| scrapy | 40 | 39 | 49 | 715 | 61 | 0 |
| spacy | 10 | 7 | 11 | 294 | 8 | 0 |
| thefuck | 32 | 32 | 36 | 231 | 43 | 0 |
| tornado | 16 | 16 | 19 | 1369 | 20 | 0 |
| tqdm | 9 | 7 | 10 | 343 | 11 | 0 |
| youtube-dl | 43 | 42 | 54 | 5807 | 61 | 0 |

Aynı fonksiyon sürümü birden fazla hatanın kopyasında yer aldığı için 38313 satır, 14242 benzersiz fonksiyon sürümüne indirildi; bir sürüm herhangi bir hatada hatalıysa hatalı sayıldı.

## AS1 · Ölçüm uyumu

14242 fonksiyonda Spearman ρ = 0,995. Puanların %95,16 kadarı birebir aynı. Fonksiyonların %96,93 kadarında fark `with`, `assert` ve `else` dallarının toplamına eşit; sıfırdan farklı 689 farkın 616 tanesi (%89,40) bu yapılarla açıklanıyor.

## AS2 · Sınıflandırıcılar (10 katlı gruplu çapraz doğrulama, medyan)

14242 fonksiyon, 808 hatalı. Yalnızca LOC tabanı AUC = 0,69. Friedman p < 0,001.

| Model | AUC | F1 | MCC | Holm p (AUC, LOC'a karşı) | Cliff's δ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rastgele | 0,51 | 0,07 | 0,01 | – | – |
| LR | 0,70 | 0,17 | 0,15 | 0,049 | 0,18 |
| NB | 0,67 | 0,16 | 0,10 | 0,252 | -0,12 |
| DT | 0,49 | 0,12 | 0,05 | 0,018 | -1,00 |
| kNN | 0,62 | 0,00 | 0,00 | 0,018 | -0,56 |
| RF | 0,56 | 0,03 | 0,00 | 0,018 | -0,86 |
| Voting | 0,67 | 0,18 | 0,12 | 0,035 | -0,24 |
| Bagging | 0,67 | 0,04 | 0,11 | 0,049 | -0,22 |
| AdaBoost | 0,70 | 0,00 | 0,00 | 0,375 | 0,06 |
| GBM | 0,70 | 0,02 | 0,03 | 0,252 | 0,14 |

## AS3 · Çoğunluk oylaması

Tüm veride seçilen metrikler: branch_score, radon_cc, lloc, sloc, N1, length, effort, time, mi.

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

## NASA CM1

498 modül, 49 hatalı.

| Model | AUC | MCC |
| --- | ---: | ---: |
| Rastgele | 0,44 | -0,11 |
| LR | 0,84 | 0,40 |
| NB | 0,80 | 0,23 |
| DT | 0,58 | 0,14 |
| kNN | 0,74 | 0,00 |
| RF | 0,80 | 0,00 |
| Voting | 0,82 | 0,25 |
| Bagging | 0,75 | 0,00 |
| AdaBoost | 0,76 | -0,02 |
| GBM | 0,72 | -0,05 |
