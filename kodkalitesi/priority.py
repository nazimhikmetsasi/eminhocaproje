"""Join a static scan to function-level coverage.py branch measurements."""

import json
from collections import Counter
from dataclasses import asdict
from html import escape
from pathlib import Path, PurePosixPath

from kodkalitesi.models import FunctionMetric
from kodkalitesi.report import atomically_write, html_document, table_section


def priorities(
    functions: list[FunctionMetric], coverage: dict, prefix: str
) -> list[dict]:
    if not isinstance(coverage, dict) or not isinstance(coverage.get("meta"), dict):
        raise TypeError("Geçersiz coverage.py JSON belgesi.")
    if coverage["meta"].get("branch_coverage") is not True:
        raise ValueError(
            "Dal kapsamı gerekli. Testleri coverage run --branch ile ölçün."
        )
    if not isinstance(coverage.get("files"), dict):
        raise TypeError("Kapsam belgesinde files alanı eksik.")
    files = {key.replace("\\", "/"): value for key, value in coverage["files"].items()}
    counts = Counter((f.path, f.qualified_name) for f in functions)
    rows = []
    for f in functions:
        key = (PurePosixPath(prefix.replace("\\", "/")) / f.path).as_posix()
        entry = files.get(key, {})
        if not isinstance(entry, dict) or not isinstance(
            entry.get("functions", {}), dict
        ):
            raise TypeError("Kapsam dosyası için geçersiz fonksiyon listesi.")
        region = entry.get("functions", {}).get(f.qualified_name)
        missing = total = None
        if region is not None and not isinstance(region, dict):
            raise ValueError("Geçersiz kapsam kaydı.")
        if (
            region
            and region.get("start_line") == f.start_line
            and counts[f.path, f.qualified_name] == 1
        ):
            summary = region.get("summary")
            if not isinstance(summary, dict):
                raise ValueError("Fonksiyon kapsam özeti eksik.")
            missing, total = (
                summary.get("missing_branches"),
                summary.get("num_branches"),
            )
            if (
                type(missing) is not int
                or type(total) is not int
                or not 0 <= missing <= total
            ):
                raise ValueError("Geçersiz dal sayıları.")
        rows.append(dict(asdict(f), missing_branches=missing, total_branches=total))
    return sorted(
        rows,
        key=lambda row: (
            row["missing_branches"] is None,
            -(row["missing_branches"] or 0),
            row["path"],
            row["qualified_name"],
            row["start_line"],
        ),
    )


def write_priority(rows: list[dict], out: Path) -> None:
    columns = [
        "Fonksiyon",
        "Dosya",
        "Satır",
        "Dallanma puanı",
        "Fiziksel aralık",
        "Çalıştırılmamış dal",
        "Toplam dal",
    ]
    table = []
    for row in rows:
        cells = [
            row[key]
            for key in (
                "qualified_name",
                "path",
                "start_line",
                "branch_score",
                "line_span",
                "missing_branches",
                "total_branches",
            )
        ]
        table.append(
            "<tr>"
            + "".join(
                "<td>"
                + (escape(str(value)) if value is not None else "Ölçülemedi")
                + "</td>"
                for value in cells
            )
            + "</tr>"
        )
    matched = sum(row["missing_branches"] is not None for row in rows)
    body = (
        f"<p>{len(rows)} fonksiyonun {matched} tanesi için dal kapsamı eşleşti. "
        "Sıralama çalıştırılmamış dal sayısına göredir.</p>"
        + table_section("Test inceleme sırası", columns, table, "Fonksiyon bulunamadı.")
    )
    out.mkdir(parents=True, exist_ok=True)
    atomically_write(
        out / "priority.json", json.dumps(rows, ensure_ascii=False, indent=2) + "\n"
    )
    atomically_write(out / "priority.html", html_document("Test önceliği", body))
