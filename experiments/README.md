# Deneyleri tekrarlama

Proje kökünde Python 3.12+, `pytest` ve Git ile çalıştır. Varsayılan olarak iki repo çalışma klasörünün komşusundaki `projeler` içinde aranır. Farklı konumlar için `--suntech` ve `--dijital-asistan` seçeneklerini kullan.

```powershell
python -B -m experiments.run
python -B -m experiments.run --suntech 'C:/projeler/suntech-cati-radari' --dijital-asistan 'C:/projeler/dijitalAsistan'
```

| Proje | Git commit’i | Tarama kapsamı | Test çalıştırma dizini ve yolu |
| --- | --- | --- | --- |
| SunTech Çatı Radarı | `00400ed0f031f5bd71a44634a06bc65a52c914ca` | `backend/app/domain` | `backend` içinde `tests/domain` |
| Dijital Asistan | `e7ceec0b803871e7670abf2f2d568c5a3acc1d76` | `packages/turkish_rag/src/turkish_rag` | `packages/turkish_rag` içinde `tests/test_segment.py` |

Betik, `git archive` ile belirtilen commit’teki kaynak ve test dosyalarından iki özdeş kopya çıkarır. Önce başlangıç kopyasını test eder ve tarar. Ardından ikinci kopyada yalnızca hedef modüldeki kodu sadeleştirir. Aynı test dosyalarını ve tarama kapsamını kullanarak ölçümleri tekrarlar. `PYTHONPATH` her koşumda ilgili deney kopyasının kaynaklarına ayarlanır. Test sayıları Pytest’in JUnit XML çıktısından alınır. Kopyalar çalışma alanındaki `experiments/work` altında geçicidir.

Her vaka için `evidence` altında `once`, `sonra` ve `fark` raporları, iki test günlüğü ve `refactor.patch` bulunur. İki vakanın ortak sayısal kanıtı `evidence/results.json` dosyasındadır. [Deney sonuçları](results.md)
