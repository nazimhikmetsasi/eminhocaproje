import json
from collections import Counter
from dataclasses import asdict
from html import escape
from pathlib import Path, PurePosixPath, PureWindowsPath
from statistics import median
from tempfile import NamedTemporaryFile

from kodkalitesi.models import (
    BRANCH_THRESHOLD,
    LINE_THRESHOLD,
    METRIC_RULES_VERSION,
    SCHEMA_VERSION,
    ComparisonResult,
    FunctionMetric,
    ScanIssue,
    ScanResult,
)

STATUS_LABELS = {
    "matched": "Eşleşti",
    "added": "Eklendi",
    "removed": "Kaldırıldı",
    "ambiguous": "Belirsiz eşleşme",
    "unmeasured": "Ölçülemedi",
}


def header(report_type: str, version: str) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "report_type": report_type,
        "python_version": version,
        "metric_rules_version": METRIC_RULES_VERSION,
    }


def metrics_summary(items: list[FunctionMetric]) -> dict:
    scores = [item.branch_score for item in items]
    spans = [item.line_span for item in items]
    return {
        "function_count": len(items),
        "max_branch_score": max(scores, default=0),
        "median_branch_score": median(scores) if scores else 0,
        "max_line_span": max(spans, default=0),
        "median_line_span": median(spans) if spans else 0,
        "flagged_functions": sum(
            item.branch_score >= BRANCH_THRESHOLD or item.line_span >= LINE_THRESHOLD
            for item in items
        ),
        "branch_threshold": BRANCH_THRESHOLD,
        "line_threshold": LINE_THRESHOLD,
    }


def safe_relative_path(value: str, *, allow_root: bool = False) -> bool:
    if value == ".":
        return allow_root
    return bool(
        value
        and "\\" not in value
        and not PurePosixPath(value).is_absolute()
        and not PureWindowsPath(value).drive
        and ".." not in PurePosixPath(value).parts
    )


def load_scan(path: Path) -> ScanResult:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise TypeError
        version = data["python_version"]
        if (
            type(version) is not str
            or not version
            or any(
                type(data[key]) is not type(value) or data[key] != value
                for key, value in header("scan", version).items()
            )
        ):
            raise ValueError
        summary = data["summary"]
        counts = [
            summary[key] for key in ("scanned_files", "failed_files", "excluded_files")
        ]
        if any(type(count) is not int or count < 0 for count in counts):
            raise ValueError
        if not isinstance(data["functions"], list) or not isinstance(
            data["issues"], list
        ):
            raise TypeError
        functions = [FunctionMetric(**item) for item in data["functions"]]
        issues = [ScanIssue(**item) for item in data["issues"]]
        for item in functions:
            if any(
                type(getattr(item, key)) is not int
                for key in ("start_line", "end_line", "line_span", "branch_score")
            ):
                raise ValueError
            if not (
                all(
                    type(getattr(item, key)) is str and getattr(item, key)
                    for key in ("path", "qualified_name", "kind")
                )
                and safe_relative_path(item.path)
                and 1 <= item.start_line <= item.end_line
                and item.line_span == item.end_line - item.start_line + 1
                and item.branch_score >= 1
            ):
                raise ValueError
        for item in issues:
            if not (
                type(item.path) is str
                and type(item.kind) is str
                and item.kind
                and type(item.is_directory) is bool
                and safe_relative_path(item.path, allow_root=item.is_directory)
                and (item.line is None or (type(item.line) is int and item.line >= 1))
            ):
                raise ValueError
        if counts[1] and not issues:
            raise ValueError
    except (ValueError, TypeError, KeyError, RecursionError) as error:
        raise ValueError(
            "Geçersiz tarama raporu veya uyumsuz rapor/metrik sürümü."
        ) from error
    return ScanResult(functions, issues, *counts, python_version=version)


def atomically_write(path: Path, value: str) -> None:
    temporary = None
    try:
        with NamedTemporaryFile(
            "w", encoding="utf-8", newline="\n", dir=path.parent, delete=False
        ) as handle:
            temporary = Path(handle.name)
            handle.write(value)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


STYLE = """
*{box-sizing:border-box}body{margin:0;color:#143234;background:#f5f6ee;font:16px/1.5 system-ui,sans-serif}
header{background:#143234;color:#f5f6ee;border-bottom:5px solid #abd37b;padding:36px max(24px,calc((100% - 1120px)/2));}
header p{margin:0;color:#c7e3b2}h1{font-size:clamp(30px,5vw,52px);line-height:1.08;margin:10px 0 0;letter-spacing:-.035em}
main{max-width:1168px;margin:auto;padding:26px 24px 52px}h2{font-size:23px;margin:0 0 12px}p{margin:0 0 16px}
.cards{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:24px}.card{flex:1 1 175px;border:1px solid #bfcfc1;
background:#fffef8;padding:14px 18px;border-radius:7px}.card strong{display:block;font-size:31px;line-height:1.15}
.card span,.muted{color:#486264}.toolbar{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
input{font:inherit;color:inherit;background:#fffef8;border:1px solid #6c8582;border-radius:5px;padding:7px 10px}
.table{overflow:auto;border:1px solid #c6d2c5;border-radius:7px;background:#fffef8;margin:10px 0 20px}
table{border-collapse:collapse;width:100%;text-align:left}th,td{padding:9px 10px;border-bottom:1px solid #dae2d7}
th{background:#e2eee0;white-space:nowrap;vertical-align:bottom}td{vertical-align:top}td:first-child{overflow-wrap:anywhere}
tr:last-child td{border-bottom:0}tr[hidden]{display:none}code{font-size:.88em;overflow-wrap:anywhere}
.num{font-variant-numeric:tabular-nums;white-space:nowrap}.flag{color:#81480f;font-weight:bold}.down{color:#126552;font-weight:bold}
.notice{border:1px solid #b6814a;background:#fff0d6;padding:12px 16px;margin:0 0 20px;border-radius:6px}
section+section{margin-top:24px}ul{padding-left:20px}@media print{header{padding:12px 24px}input{display:none}main{padding:12px}}
"""


def card(value: object, label: str) -> str:
    return f'<div class="card"><strong>{escape(str(value))}</strong><span>{escape(label)}</span></div>'


def table_section(title: str, columns: list[str], rows: list[str], empty: str) -> str:
    if not rows:
        return f"<section><h2>{title}</h2><p>{empty}</p></section>"
    columns_html = "".join(f'<th scope="col">{column}</th>' for column in columns)
    return (
        f'<section><div class="toolbar"><h2>{title}</h2><label>Fonksiyon veya dosya '
        '<input id="filter" type="search" aria-controls="measurements"></label></div>'
        f'<div class="table"><table id="measurements"><thead><tr>{columns_html}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div><p id="no-results" hidden>Eşleşen kayıt bulunamadı.</p></section>'
    )


def issue_list(issues: list[ScanIssue], label: str) -> str:
    if not issues:
        return ""
    rows = "".join(
        f"<li><code>{escape(issue.path)}</code> · {escape(issue.kind)}"
        f"{f' · satır {issue.line}' if issue.line else ''}</li>"
        for issue in issues
    )
    return f'<section class="notice"><h2>{label}</h2><ul>{rows}</ul></section>'


def html_document(title: str, body: str) -> str:
    return f"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{STYLE}</style></head>
<body><header><p>Python Kod Kalitesi Analiz Aracı</p><h1>{title}</h1></header><main>{body}</main>
<script>
const filter = document.getElementById('filter');
if (filter) {{
  const rows = Array.from(document.querySelectorAll('#measurements tbody tr'));
  const status = document.getElementById('no-results');
  filter.addEventListener('input', () => {{
    const query = filter.value.trim().toLocaleLowerCase('tr');
    for (const row of rows) {{
      const name = row.cells[0].textContent.toLocaleLowerCase('tr');
      const file = row.cells[1].textContent.toLocaleLowerCase('tr');
      row.hidden = !name.includes(query) && !file.includes(query);
    }}
    status.hidden = rows.some(row => !row.hidden);
  }});
}}
</script></body></html>"""


def write_scan(result: ScanResult, out: Path) -> None:
    data = header("scan", result.python_version)
    summary = metrics_summary(result.functions)
    summary.update(
        {
            key: getattr(result, key)
            for key in ("scanned_files", "failed_files", "excluded_files")
        }
    )
    data.update(
        summary=summary,
        functions=[asdict(item) for item in result.functions],
        issues=[asdict(issue) for issue in result.issues],
    )
    cards = "".join(
        card(summary[key], label)
        for key, label in (
            ("scanned_files", "Taranan dosya"),
            ("failed_files", "Hatalı dosya"),
            ("excluded_files", "Hariç tutulan dosya"),
            ("function_count", "Ölçülen fonksiyon"),
            ("flagged_functions", "Eşiğe ulaşan fonksiyon"),
        )
    )
    rows = [
        f"<tr><td><code>{escape(item.qualified_name)}</code></td><td><code>{escape(item.path)}</code></td>"
        f'<td class="num">{item.start_line}</td>'
        f'<td class="num {"flag" if item.line_span >= LINE_THRESHOLD else ""}">{item.line_span}</td>'
        f'<td class="num {"flag" if item.branch_score >= BRANCH_THRESHOLD else ""}">{item.branch_score}</td></tr>'
        for item in result.functions
    ]
    table = table_section(
        "Fonksiyon ölçümleri",
        ["Fonksiyon", "Dosya", "Başlangıç", "Fiziksel satır aralığı", "Dallanma puanı"],
        rows,
        "Ölçülen fonksiyon bulunamadı.",
    )
    note = f'<p class="muted">Eşikler · Dallanma ≥ {BRANCH_THRESHOLD} veya fiziksel aralık ≥ {LINE_THRESHOLD} satır.</p>'
    body = f'<div class="cards">{cards}</div>{note}{issue_list(result.issues, "Kısmi tarama")}{table}'
    out.mkdir(parents=True, exist_ok=True)
    atomically_write(out / "scan.html", html_document("Tarama sonucu", body))
    atomically_write(
        out / "scan.json", json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    )


def metric_cell(item: FunctionMetric | None, field_name: str) -> str:
    return f'<td class="num">{getattr(item, field_name) if item else "—"}</td>'


def delta_cell(value: int | None) -> str:
    if value is None:
        return '<td class="num">—</td>'
    color = "down" if value < 0 else "flag" if value > 0 else ""
    return f'<td class="num {color}">{value:+d}</td>'


def write_comparison(result: ComparisonResult, out: Path) -> None:
    matched = [change for change in result.changes if change.status == "matched"]
    old = metrics_summary([change.before for change in matched if change.before])
    new = metrics_summary([change.after for change in matched if change.after])
    counts = Counter(change.status for change in result.changes)
    data = header("comparison", result.after.python_version)
    data.update(
        summary={
            "statuses": {status: counts[status] for status in STATUS_LABELS},
            "before": old,
            "after": new,
        },
        before_python_version=result.before.python_version,
        after_python_version=result.after.python_version,
        issues={
            "before": [asdict(issue) for issue in result.before.issues],
            "after": [asdict(issue) for issue in result.after.issues],
        },
        changes=[
            dict(
                asdict(change),
                branch_delta=change.branch_delta,
                line_delta=change.line_delta,
            )
            for change in result.changes
        ],
    )
    cards = card(len(matched), "Eşleşen fonksiyon") + "".join(
        card(f"{old[key]:g} → {new[key]:g}", label)
        for key, label in (
            ("max_branch_score", "Maksimum puan"),
            ("median_branch_score", "Medyan puan"),
            ("flagged_functions", "Eşiğe ulaşan fonksiyon"),
        )
    )
    order = sorted(
        result.changes,
        key=lambda change: (
            -abs(change.branch_delta or 0),
            -abs(change.line_delta or 0),
            change.path,
            change.qualified_name,
        ),
    )
    rows = []
    for change in order:
        old_metric, new_metric = change.before, change.after
        rows.append(
            f"<tr><td><code>{escape(change.qualified_name)}</code></td><td><code>{escape(change.path)}</code></td>"
            f"<td>{STATUS_LABELS[change.status]}</td>"
            f"{metric_cell(old_metric, 'branch_score')}{metric_cell(new_metric, 'branch_score')}"
            f"{delta_cell(change.branch_delta)}{metric_cell(old_metric, 'line_span')}"
            f"{metric_cell(new_metric, 'line_span')}{delta_cell(change.line_delta)}</tr>"
        )
    table = table_section(
        "Fonksiyon karşılaştırması",
        [
            "Fonksiyon",
            "Dosya",
            "Durum",
            "Puan önce",
            "Puan sonra",
            "Δ puan",
            "Satır önce",
            "Satır sonra",
            "Δ satır",
        ],
        rows,
        "Karşılaştırılacak fonksiyon bulunamadı.",
    )
    status_text = " · ".join(f"{STATUS_LABELS[k]} {counts[k]}" for k in STATUS_LABELS)
    body = (
        f'<div class="cards">{cards}</div><p class="muted">{status_text}</p>'
        '<p class="muted">Özet kutuları iki sürümde eşleşen fonksiyonları kapsar.</p>'
        f"{issue_list(result.before.issues, 'Önce raporundaki hatalar')}"
        f"{issue_list(result.after.issues, 'Sonra raporundaki hatalar')}{table}"
    )
    out.mkdir(parents=True, exist_ok=True)
    atomically_write(
        out / "comparison.html", html_document("Sürüm karşılaştırması", body)
    )
    atomically_write(
        out / "comparison.json", json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    )
