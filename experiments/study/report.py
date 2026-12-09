"""Build the offline research report from observed trial records."""

import argparse
import csv
import io
import json
from collections import Counter
from html import escape
from pathlib import Path

from experiments.run import CASES
from experiments.study.run import DESTINATION
from kodkalitesi.report import atomically_write, html_document

LABELS = {
    "line_span": "Fiziksel uzunluk",
    "branch_score": "Dallanma puanı",
    "missing_branches": "Çalıştırılmamış dal",
}
NAMES = {
    "suntech-cati-radari": "SunTech Çatı Radarı",
    "dijitalAsistan": "Dijital Asistan",
}


def tr(value: float) -> str:
    return f"{value:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def table(headings: list[str], rows: list[list]) -> str:
    headers = "".join(f"<th scope='col'>{escape(h)}</th>" for h in headings)
    data = "".join(
        "<tr>" + "".join(f"<td>{escape(str(cell))}</td>" for cell in row) + "</tr>"
        for row in rows
    )
    return f'<div class="table"><table><thead><tr>{headers}</tr></thead><tbody>{data}</tbody></table></div>'


def case_section(data: dict) -> str:
    case = data["project"]
    outcomes = Counter(row["status"] for row in data["trials"])
    groups = []
    for fraction in (0.2, 0.1, 0.3):
        records = [r for r in data["evaluation"] if r["fraction"] == fraction]
        rows = []
        for r in records:
            recall = "Tanımsız" if r["recall"] is None else f"%{tr(100 * r['recall'])}"
            rows.append(
                [
                    LABELS[r["metric"]],
                    r["survived"],
                    r["valid"],
                    recall,
                    tr(r["tie_expected"]),
                ]
            )
        result = table(
            [
                "Sıralama",
                "Seçimde sağ kalan",
                "Seçimde denenen geçerli değişiklik",
                "Tüm sağ kalanlardan bulunan pay",
                "Eşitlikte beklenen sayı",
            ],
            rows,
        )
        names = "".join(
            f"<li><b>{LABELS[r['metric']]}</b> · {escape(', '.join(r['selected']))}</li>"
            for r in records
        )
        groups.append(
            f"<details {'open' if fraction == 0.2 else ''}><summary><b>%{int(100 * fraction)} bütçe · "
            f"{records[0]['k']} fonksiyon</b></summary>{result}"
            f"<p>Rastgele seçimin beklenen getirisi {tr(records[0]['random_expected'])} sağ kalan değişiklik.</p>"
            f"<details><summary>Seçilen fonksiyonlar</summary><ul>{names}</ul></details></details>"
        )
    return (
        f"<section><h2>{NAMES[case]}</h2><p>{len(data['functions'])} fonksiyon ölçüldü. "
        f"{data['eligible_functions']} fonksiyon sıralama karşılaştırmasına girdi. "
        f"{len(data['control_tests'])} başlangıç testi geçti.</p><p>{len(data['trials'])} değişikliğin "
        f"{outcomes['killed']} tanesini testler yakaladı. {outcomes['survived']} değişiklikte testler geçti. "
        f"Geçersiz veya zaman aşımına uğrayan koşum sayısı {outcomes['invalid'] + outcomes['timeout']}.</p>"
        + "".join(groups)
        + f'<p><a href="{case}/priority.html">Fonksiyon bazında ölçümler</a> · '
        f'<a href="{case}/study.json">Tek tek değişiklikler ve test kimlikleri</a></p></section>'
    )


def build(directory: Path) -> None:
    studies = [
        json.loads((directory / case.name / "study.json").read_text(encoding="utf-8"))
        for case in CASES
    ]
    followup = json.loads(
        (directory / "battery-followup.json").read_text(encoding="utf-8")
    )
    observed = {
        "survived": "Tüm testler geçti",
        "killed": "Test yakaladı",
        "invalid": "Geçersiz",
        "timeout": "Zaman aşımı",
    }
    battery = table(
        [
            "Pil modülünde satır",
            "Operatör değişimi",
            "Mevcut testler",
            "Ek sınır testleriyle",
        ],
        [
            [
                r["line"],
                f"{r['old']} → {r['new']}",
                observed[r["before"]],
                observed[r["status"]],
            ]
            for r in followup["mutations"]
        ],
    )
    metrics = followup["refactor_metrics_score_and_span"]
    before = metrics["before"]["pil_simule_et"]
    after = metrics["after"]["pil_simule_et"]
    summation = [sum(item[0] for item in group.values()) for group in metrics.values()]
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(
        [
            "project",
            "commit",
            "path",
            "function",
            "line",
            "utf8_column",
            "original",
            "replacement",
            "status",
            "line_span",
            "branch_score",
            "missing_branches",
            "total_branches",
            "failing_tests",
        ]
    )
    for study in studies:
        functions = {(f["path"], f["qualified_name"]): f for f in study["functions"]}
        for trial in study["trials"]:
            f = functions[trial["path"], trial["qualified_name"]]
            writer.writerow(
                [
                    study["project"],
                    study["commit"],
                    f["path"],
                    f["qualified_name"],
                    trial["line"],
                    trial["column"],
                    trial["old"],
                    trial["new"],
                    trial["status"],
                    f["line_span"],
                    f["branch_score"],
                    f["missing_branches"],
                    f["total_branches"],
                    " | ".join(trial.get("failing_tests", [])),
                ]
            )
    atomically_write(directory / "mutasyonlar.csv", stream.getvalue())
    body = (
        "<section><h2>Aynı inceleme bütçesinde hangi sıralama test açıklarını görünür kılıyor?</h2>"
        "<p>Her deneyde tek bir karşılaştırma operatörü değişti. Mevcut testler hâlâ geçiyorsa "
        "değişiklik sağ kaldı. İlk K fonksiyondaki sağ kalan sayısı, seçimin getirisini gösterir. "
        "Eşit puanda dosya ve fonksiyon adı sıralamayı belirler.</p></section>"
    )
    body += "".join(case_section(study) for study in studies)
    body += (
        f"<section><h2>Bir test açığının doğrulanması</h2><p>SunTech pil simülasyonuna üç sınır testi eklendi. "
        f"Özgün sürümde {followup['augmented_tests']} test geçti. Şarj sonrası tüketim ve sıfır üretim "
        f"girdileri üç operatör değişikliğinin etkisini görünür kıldı.</p>{battery}"
        f"<p>Pilsiz tasarruf hesabı ayrı bir fonksiyona alındı. Hedef fonksiyonun puanı {before[0]}’den "
        f"{after[0]}’ye, satır aralığı {before[1]}’den {after[1]}’e indi. Yardımcı fonksiyon dâhil "
        f"modül puanı toplamı {summation[0]}’den {summation[1]}’e çıktı. "
        f"{followup['differential_cases']} girdi birleşiminde iki sürümün saatlik dizileri ve sonuç alanları eşleşti.</p>"
        '<p><a href="battery-followup.json">Doğrulama kaydı</a> · <a href="battery-refactor.patch">Kod farkı</a></p></section>'
    )
    body += (
        "<section><h2>Yorum sınırları</h2><p>Sonuçlar iki kod tabanına, seçilmiş test kapsamlarına ve "
        "karşılaştırma operatörlerine aittir. Fonksiyonların inceleme süreleri farklı olabilir. "
        "Bütçe fonksiyon sayısıyla ölçüldü. Sağ kalan değişiklikler arasında eşdeğer davranışlar bulunabilir. "
        "Her satırda getiriyi, denenmiş değişiklik sayısı ve eşit puan etkisiyle birlikte okuyun.</p></section>"
    )
    body += '<p><a href="mutasyonlar.csv" download>İki vakanın değişiklik tablosunu indir (CSV)</a></p>'
    atomically_write(
        directory / "arastirma.html", html_document("Test önceliği deneyi", body)
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, default=DESTINATION)
    build(parser.parse_args().evidence)
