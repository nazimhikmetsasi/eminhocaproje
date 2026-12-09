# Python Fonksiyon Düzeyinde Hata Tahmini · Uygulama Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** BugsInPy'deki gerçek Python hatalarından fonksiyon düzeyinde etiketli bir veri seti çıkarmak, aracın ve radon'un metrikleriyle hata tahmini deneylerini (AS1, AS2, AS3, NASA CM1) yürütmek ve sonuçları Word makalesi ile PowerPoint sunumuna dönüştürmek.

**Architecture:** `experiments/faults/` altında, her biri tek bir işten sorumlu küçük modüller olacak. `bugsinpy` meta veriyi okur, `labels` yamayı fonksiyonlara eşler, `mine` git'ten veri setini üretir, `features` radon metriklerini ekler, `agreement` AS1'i, `models` sınıflandırıcıları ve istatistiği hesaplar, `run` hepsini koşturur, `report` tablo ve şekil üretir. Çekirdek `kodkalitesi` paketi değişmez; bu modüller yalnızca onun `scan_path`, `FunctionMetric` ve `atomically_write` arayüzlerini kullanır.

**Tech Stack:** Python 3.13, git, radon, scikit-learn, scipy, numpy, matplotlib, python-docx, Node.js ve pptxgenjs.

**Tasarım:** [2026-12-09-python-hata-tahmini-design.md](../specs/2026-12-09-python-hata-tahmini-design.md)

## Global Constraints

- Python `>=3.12`. Komutlar Windows'ta proje kökünden (`D:\projeler2\eminhocaproje`) çalışır.
- `kodkalitesi` paketi yalnızca standart kütüphaneyi kullanır. Yeni bağımlılıklar `pyproject.toml` içindeki `[study]` ekstrasına girer.
- BugsInPy projelerinin kodu hiçbir zaman çalıştırılmaz ve import edilmez. Projeler yalnızca `git diff` ve `git show` ile okunur.
- Klonlar ve dosya kopyaları `experiments/work/faults/` altında durur. Bu klasör `.gitignore`'da olduğu için Git'e girmez.
- Kanıt dosyaları `experiments/evidence/faults/` altına UTF-8 ve `\n` satır sonuyla yazılır.
- Rastgelelik içeren her işlemde `random_state=0` kullanılır. Aynı girdiyle tekrar koşum aynı çıktıyı üretmelidir.
- **Commit ve push'u kullanıcı yapar.** Her görevin son adımı kullanıcıya verilecek komutlardır; ajan `git commit` veya `git push` çalıştırmaz.
- Takvim 2 haftadır, teslim yaklaşık 2026-12-23. Kesme sırası önce NASA CM1, sonra AS3. Projeler arası doğrulama bu planda yoktur ve yalnızca zaman kalırsa eklenir.

## Dosya yapısı

| Dosya | Sorumluluk |
|---|---|
| `pyproject.toml` | `[study]` ekstrasına radon, scikit-learn, scipy, matplotlib ve python-docx eklenir |
| `experiments/faults/__init__.py` | Boş paket dosyası |
| `experiments/faults/bugsinpy.py` | `project.info` ve `bug.info` dosyalarını okur, `Bug` listesi döner |
| `experiments/faults/labels.py` | `git diff -U0` çıktısından değişen eski satırları bulur ve en içteki fonksiyonu etiketler |
| `experiments/faults/mine.py` | Klonlama, hatalı sürüm kopyaları, tarama, etiketli CSV ve veri seti özeti |
| `experiments/faults/features.py` | Fonksiyon başına radon CC, raw, Halstead, MI ve AS1 yapı sayıları |
| `experiments/faults/agreement.py` | AS1: Spearman uyumu ve farkların açıklanması |
| `experiments/faults/models.py` | Sınıflandırıcılar, gruplu çapraz doğrulama, Friedman, Wilcoxon-Holm, Cliff's delta, çoğunluk oylaması, CM1 okuyucu |
| `experiments/faults/run.py` | Bütün analizleri koşturur ve `results.json` ile `folds.csv` yazar |
| `experiments/faults/report.py` | Şekiller ve `experiments/results-faults.md` |
| `experiments/faults/build_slides.cjs` | Sonuçlardan sunumu üretir |
| `experiments/build_paper.py` | `teslim/makale.md` dosyasını bölüm düzenindeki Word dosyasına çevirir |
| `experiments/data/cm1.csv` | Hocanın verdiği NASA CM1 verisinin kopyası |
| `teslim/makale.md`, `teslim/Bildiri.docx` | Makale kaynağı ve Word çıktısı |
| `tests/test_faults_*.py` | Her modülün testleri |

---

### Task 1: Çalışma bağımlılıkları ve BugsInPy meta verisi (Gün 1)

**Files:**
- Modify: `pyproject.toml`
- Create: `experiments/faults/__init__.py`, `experiments/faults/bugsinpy.py`
- Test: `tests/test_faults_bugsinpy.py`

**Interfaces:**
- Produces: `Bug(project: str, bug_id: int, github_url: str, buggy_commit: str, fixed_commit: str)` (frozen dataclass), `read_info(text: str) -> dict[str, str]`, `load_bugs(root: Path, projects: list[str] | None = None) -> list[Bug]`

- [ ] **Adım 1: Bağımlılıkları ekle ve kur**

`pyproject.toml` içinde `study` satırını şununla değiştir:

```toml
study = ["pytest==9.1.1", "coverage==7.16.1", "radon>=6", "scikit-learn>=1.5", "scipy>=1.13", "matplotlib>=3.9", "python-docx>=1.1"]
```

Run: `python -m pip install -e ".[study]"`
Expected: `Successfully installed ... radon-...` (diğerleri zaten kurulu: scikit-learn 1.8.0, scipy 1.17.1, matplotlib 3.10.9, python-docx).

- [ ] **Adım 2: Başarısız testi yaz**

`experiments/faults/__init__.py` boş dosya olarak oluşturulur. `tests/test_faults_bugsinpy.py`:

```python
from experiments.faults.bugsinpy import Bug, load_bugs, read_info


def test_read_info_ignores_noise():
    text = 'python_version="3.8.3"\n# yorum\nbuggy_commit_id = "abc"\n\n'
    assert read_info(text) == {"python_version": "3.8.3", "buggy_commit_id": "abc"}


def test_load_bugs_reads_projects_in_numeric_order(tmp_path):
    project = tmp_path / "projects" / "demo"
    for number in ("10", "2", "notes"):
        (project / "bugs" / number).mkdir(parents=True)
    (project / "project.info").write_text(
        'github_url="https://github.com/o/demo/"\nstatus="OK"\n', encoding="utf-8"
    )
    for number, (buggy, fixed) in {"2": ("aaa", "bbb"), "10": ("ccc", "ddd")}.items():
        (project / "bugs" / number / "bug.info").write_text(
            f'python_version="3.8.3"\nbuggy_commit_id="{buggy}"\n'
            f'fixed_commit_id="{fixed}"\ntest_file="tests/t.py"\n',
            encoding="utf-8",
        )
    url = "https://github.com/o/demo"
    assert load_bugs(tmp_path) == [
        Bug("demo", 2, url, "aaa", "bbb"),
        Bug("demo", 10, url, "ccc", "ddd"),
    ]
    assert load_bugs(tmp_path, ["demo"]) == load_bugs(tmp_path)
```

- [ ] **Adım 3: Testin başarısız olduğunu gör**

Run: `python -B -m pytest -q -p no:cacheprovider tests/test_faults_bugsinpy.py`
Expected: FAIL, `ModuleNotFoundError: No module named 'experiments.faults.bugsinpy'`

- [ ] **Adım 4: Uygulamayı yaz**

`experiments/faults/bugsinpy.py`:

```python
"""Read BugsInPy project and bug metadata."""

import re
from dataclasses import dataclass
from pathlib import Path

INFO_LINE = re.compile(r'^\s*([A-Za-z_]+)\s*=\s*"(.*)"\s*$')


@dataclass(frozen=True)
class Bug:
    project: str
    bug_id: int
    github_url: str
    buggy_commit: str
    fixed_commit: str


def read_info(text: str) -> dict[str, str]:
    values = {}
    for line in text.splitlines():
        match = INFO_LINE.match(line)
        if match:
            values[match[1]] = match[2]
    return values


def load_bugs(root: Path, projects: list[str] | None = None) -> list[Bug]:
    base = Path(root) / "projects"
    names = projects or sorted(p.name for p in base.iterdir() if p.is_dir())
    bugs = []
    for name in names:
        info = read_info((base / name / "project.info").read_text(encoding="utf-8"))
        url = info["github_url"].rstrip("/")
        bug_dirs = [p for p in (base / name / "bugs").iterdir() if p.name.isdigit()]
        for bug_dir in sorted(bug_dirs, key=lambda p: int(p.name)):
            bug = read_info((bug_dir / "bug.info").read_text(encoding="utf-8"))
            bugs.append(
                Bug(name, int(bug_dir.name), url, bug["buggy_commit_id"], bug["fixed_commit_id"])
            )
    return bugs
```

- [ ] **Adım 5: Testin geçtiğini gör**

Run: `python -B -m pytest -q -p no:cacheprovider tests/test_faults_bugsinpy.py`
Expected: `2 passed`

- [ ] **Adım 6: BugsInPy'yi indir ve gerçek biçimi doğrula**

Run: `git clone --depth 1 https://github.com/soarsmu/BugsInPy experiments/work/BugsInPy`
Run: `python -B -c "from pathlib import Path; from experiments.faults.bugsinpy import load_bugs; b = load_bugs(Path('experiments/work/BugsInPy')); print(len(b), sorted({x.project for x in b}))"`
Expected: 17 proje ve yaklaşık 493 hata. Sayı farklıysa gerçek sayıyı not al ve makalede onu kullan. `KeyError` alırsan ilgili `bug.info` dosyasını aç, alan adını kontrol et ve `read_info` testine o örneği ekleyerek düzelt.

- [ ] **Adım 7: Commit (kullanıcı çalıştırır)**

```cmd
git add pyproject.toml experiments/faults tests/test_faults_bugsinpy.py
git commit -m "BugsInPy meta veri okuyucusu ve calisma bagimliliklari"
```

---

### Task 2: Yama ayrıştırma ve en içteki fonksiyon etiketi (Gün 1)

**Files:**
- Create: `experiments/faults/labels.py`
- Test: `tests/test_faults_labels.py`

**Interfaces:**
- Consumes: `kodkalitesi.models.FunctionMetric` (`path, qualified_name, kind, start_line, end_line, line_span, branch_score`), `kodkalitesi.metrics.analyze_source(source: str, relative_path: str) -> list[FunctionMetric]`. İç fonksiyonun nitelikli adı `dis.ic` biçimindedir.
- Produces: `is_source_path(path: str) -> bool`, `changed_old_lines(diff: str) -> dict[str, set[int]]`, `faulty_functions(functions: list[FunctionMetric], lines: set[int]) -> set[tuple[str, int]]` (nitelikli ad, başlangıç satırı)

- [ ] **Adım 1: Başarısız testi yaz**

`tests/test_faults_labels.py`:

```python
from experiments.faults.labels import changed_old_lines, faulty_functions, is_source_path
from kodkalitesi.metrics import analyze_source

DIFF = """diff --git a/pkg/a.py b/pkg/a.py
index 1..2 100644
--- a/pkg/a.py
+++ b/pkg/a.py
@@ -3,2 +3,2 @@ def f():
-    x = 1
-    y = 2
+    x = 3
+    y = 4
@@ -10,0 +11,1 @@ def g():
+    return 0
@@ -20 +21 @@
--- removed line that looks like a header
+++ added line
diff --git a/tests/test_a.py b/tests/test_a.py
--- a/tests/test_a.py
+++ b/tests/test_a.py
@@ -1 +1 @@
-x
+y
diff --git a/README.md b/README.md
--- a/README.md
+++ b/README.md
@@ -1 +1 @@
-a
+b
"""


def test_changed_old_lines_keeps_source_files_only():
    assert changed_old_lines(DIFF) == {"pkg/a.py": {3, 4, 10, 20}}


def test_insertion_at_file_start_maps_to_first_line():
    diff = "diff --git a/m.py b/m.py\n--- a/m.py\n+++ b/m.py\n@@ -0,0 +1 @@\n+import os\n"
    assert changed_old_lines(diff) == {"m.py": {1}}


def test_is_source_path():
    assert is_source_path("pkg/core.py")
    for path in ("tests/x.py", "pkg/test_x.py", "pkg/x_test.py", "conftest.py", "a.txt"):
        assert not is_source_path(path)


SOURCE = """def dis(x):
    def ic(y):
        return y + 1
    return ic(x)


def yalniz():
    return 2
"""


def test_innermost_function_gets_the_label():
    functions = analyze_source(SOURCE, "m.py")
    assert faulty_functions(functions, {3}) == {("dis.ic", 2)}
    assert faulty_functions(functions, {4, 8}) == {("dis", 1), ("yalniz", 7)}
    assert faulty_functions(functions, {6}) == set()
```

- [ ] **Adım 2: Testin başarısız olduğunu gör**

Run: `python -B -m pytest -q -p no:cacheprovider tests/test_faults_labels.py`
Expected: FAIL, `ModuleNotFoundError`

- [ ] **Adım 3: Uygulamayı yaz**

`experiments/faults/labels.py`:

```python
"""Map a bug-fix diff onto the functions of the buggy version."""

import re
from pathlib import PurePosixPath

from kodkalitesi.models import FunctionMetric

HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+\d+(?:,\d+)? @@")
TEST_DIRS = frozenset({"test", "tests", "testing"})


def is_source_path(path: str) -> bool:
    pure = PurePosixPath(path)
    name = pure.name.lower()
    if pure.suffix != ".py" or name == "conftest.py":
        return False
    if name.startswith("test_") or name.endswith("_test.py"):
        return False
    return not TEST_DIRS & {part.lower() for part in pure.parts[:-1]}


def changed_old_lines(diff: str) -> dict[str, set[int]]:
    """Old-side line numbers touched by a `git diff -U0` patch, per source file."""
    # ponytail: git quotes paths with unusual characters; such files are skipped.
    changed: dict[str, set[int]] = {}
    current = None
    in_header = False
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            in_header, current = True, None
        elif in_header and line.startswith("--- "):
            target = line[4:]
            path = target[2:] if target.startswith("a/") else None
            current = path if path and is_source_path(path) else None
        elif line.startswith("@@"):
            in_header = False
            match = HUNK.match(line)
            if current and match:
                start = int(match[1])
                count = 1 if match[2] is None else int(match[2])
                lines = changed.setdefault(current, set())
                if count == 0:
                    lines.add(max(start, 1))  # insertion after old line `start`
                else:
                    lines.update(range(start, start + count))
    return changed


def faulty_functions(
    functions: list[FunctionMetric], lines: set[int]
) -> set[tuple[str, int]]:
    """A changed line belongs to the innermost function whose range contains it."""
    faulty = set()
    for line in lines:
        containing = [f for f in functions if f.start_line <= line <= f.end_line]
        if containing:
            inner = max(containing, key=lambda f: f.start_line)
            faulty.add((inner.qualified_name, inner.start_line))
    return faulty
```

- [ ] **Adım 4: Testin geçtiğini gör**

Run: `python -B -m pytest -q -p no:cacheprovider tests/test_faults_labels.py`
Expected: `4 passed`

- [ ] **Adım 5: Commit (kullanıcı çalıştırır)**

```cmd
git add experiments/faults/labels.py tests/test_faults_labels.py
git commit -m "Yama satirlarini en icteki fonksiyona esleyen etiketleme"
```

---

### Task 3: Madencilik hattı ve pilot (Gün 1)

**Files:**
- Create: `experiments/faults/mine.py`
- Test: `tests/test_faults_mine.py`

**Interfaces:**
- Consumes: `Bug`, `load_bugs` (Task 1); `changed_old_lines`, `faulty_functions` (Task 2); `kodkalitesi.scan.scan_path(path: Path) -> ScanResult`; `kodkalitesi.report.atomically_write(path: Path, value: str)`; `experiments.run.ROOT`, `experiments.run.WORK`
- Produces: `FIELDS` (CSV sütunları), `DESTINATION = ROOT/"experiments"/"evidence"/"faults"`, `SNAPSHOTS = WORK/"faults"/"snapshots"`, `git(repo: Path, *args: str) -> bytes`, `mine_bug(bug: Bug, repo: Path, snapshots: Path) -> tuple[list[dict], list[dict]]`, `read_csv(path: Path) -> list[dict[str, str]]`, `write_csv(path: Path, fields: tuple[str, ...], rows: list[dict]) -> None`, `summarize(bugs, rows, issues) -> list[dict]`. Kopya dosyası yolu: `SNAPSHOTS/<proje>/<hata no>/<yol>`.

- [ ] **Adım 1: Başarısız testi yaz**

`tests/test_faults_mine.py` gerçek bir küçük git deposu kurar, ağ kullanmaz:

```python
import subprocess
from pathlib import Path

from experiments.faults.bugsinpy import Bug
from experiments.faults.mine import mine_bug, read_csv, summarize, write_csv


def commit(repo: Path, files: dict[str, str]) -> str:
    for name, text in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com",
         "commit", "-q", "-m", "c"],
        check=True,
    )
    head = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    )
    return head.stdout.strip()


def test_mine_bug_labels_only_the_changed_function(tmp_path):
    repo = tmp_path / "repo"
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    buggy = commit(repo, {
        "pkg/mod.py": "def ok(x):\n    return x\n\n\ndef bad(x):\n    if x:\n        return 1\n    return 0\n",
        "tests/test_mod.py": "def test_bad():\n    assert True\n",
    })
    fixed = commit(repo, {
        "pkg/mod.py": "def ok(x):\n    return x\n\n\ndef bad(x):\n    if x > 0:\n        return 1\n    return 0\n",
        "tests/test_mod.py": "def test_bad():\n    assert 1\n",
    })
    rows, issues = mine_bug(Bug("demo", 1, "", buggy, fixed), repo, tmp_path / "snap")
    assert issues == []
    assert [(r["path"], r["qualified_name"], r["faulty"]) for r in rows] == [
        ("pkg/mod.py", "ok", 0),
        ("pkg/mod.py", "bad", 1),
    ]
    snapshot = tmp_path / "snap" / "demo" / "1" / "pkg" / "mod.py"
    assert "if x:" in snapshot.read_text(encoding="utf-8")


def test_csv_round_trip_and_summary(tmp_path):
    rows = [{"project": "demo", "bug_id": 1, "path": "a.py", "faulty": 1},
            {"project": "demo", "bug_id": 1, "path": "a.py", "faulty": 0}]
    write_csv(tmp_path / "x.csv", ("project", "bug_id", "path", "faulty"), rows)
    assert read_csv(tmp_path / "x.csv")[0] == {"project": "demo", "bug_id": "1", "path": "a.py", "faulty": "1"}
    bugs = [Bug("demo", 1, "", "a", "b"), Bug("demo", 2, "", "c", "d")]
    issues = [{"project": "demo", "bug_id": 2, "path": "", "kind": "no_source_change"}]
    assert summarize(bugs, rows, issues) == [{
        "project": "demo", "bugs": 2, "bugs_with_faulty": 1, "files": 1,
        "functions": 2, "faulty": 1, "issues": 1,
    }]
```

- [ ] **Adım 2: Testin başarısız olduğunu gör**

Run: `python -B -m pytest -q -p no:cacheprovider tests/test_faults_mine.py`
Expected: FAIL, `ModuleNotFoundError`

- [ ] **Adım 3: Uygulamayı yaz**

`experiments/faults/mine.py`:

```python
"""Build the function-level fault dataset from BugsInPy without running project code."""

import argparse
import csv
import io
import shutil
import subprocess
from pathlib import Path

from experiments.faults.bugsinpy import Bug, load_bugs
from experiments.faults.labels import changed_old_lines, faulty_functions
from experiments.run import ROOT, WORK
from kodkalitesi.report import atomically_write
from kodkalitesi.scan import scan_path

PILOT = ("tqdm", "httpie", "black")
FIELDS = (
    "project", "bug_id", "path", "qualified_name", "kind",
    "start_line", "end_line", "line_span", "branch_score", "faulty",
)
ISSUE_FIELDS = ("project", "bug_id", "path", "kind")
SUMMARY_FIELDS = ("project", "bugs", "bugs_with_faulty", "files", "functions", "faulty", "issues")
DESTINATION = ROOT / "experiments" / "evidence" / "faults"
CLONES = WORK / "faults" / "clones"
SNAPSHOTS = WORK / "faults" / "snapshots"


def git(repo: Path, *args: str) -> bytes:
    process = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=False)
    if process.returncode:
        raise RuntimeError(process.stderr.decode("utf-8", "replace").strip()[:300])
    return process.stdout


def ensure_clone(url: str, destination: Path) -> Path:
    if not (destination / ".git").exists():
        destination.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["git", "clone", "--quiet", "--filter=blob:none", "--no-checkout", url, str(destination)],
            check=True,
        )
    return destination


def issue(bug: Bug, kind: str, path: str = "") -> dict:
    return {"project": bug.project, "bug_id": bug.bug_id, "path": path, "kind": kind}


def mine_bug(bug: Bug, repo: Path, snapshots: Path) -> tuple[list[dict], list[dict]]:
    issues = []
    parent = git(repo, "rev-parse", f"{bug.fixed_commit}^").decode().strip()
    if not parent.startswith(bug.buggy_commit):
        issues.append(issue(bug, "buggy_not_parent"))
    diff = git(
        repo, "diff", "-U0", "--no-renames", "--diff-filter=M", bug.buggy_commit, bug.fixed_commit
    ).decode("utf-8", "replace")
    changed = changed_old_lines(diff)
    if not changed:
        return [], issues + [issue(bug, "no_source_change")]
    target = snapshots / bug.project / str(bug.bug_id)
    shutil.rmtree(target, ignore_errors=True)
    for path in changed:
        file = target / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(git(repo, "show", f"{bug.buggy_commit}:{path}"))
    scan = scan_path(target)
    issues += [issue(bug, i.kind, i.path) for i in scan.issues]
    rows = []
    for path, lines in sorted(changed.items()):
        functions = sorted((f for f in scan.functions if f.path == path), key=lambda f: f.start_line)
        faulty = faulty_functions(functions, lines)
        for f in functions:
            rows.append({
                "project": bug.project, "bug_id": bug.bug_id, "path": f.path,
                "qualified_name": f.qualified_name, "kind": f.kind,
                "start_line": f.start_line, "end_line": f.end_line,
                "line_span": f.line_span, "branch_score": f.branch_score,
                "faulty": int((f.qualified_name, f.start_line) in faulty),
            })
    return rows, issues


def write_csv(path: Path, fields: tuple[str, ...], rows: list[dict]) -> None:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fields, lineterminator="\n", extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    atomically_write(path, buffer.getvalue())


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def summarize(bugs: list[Bug], rows: list[dict], issues: list[dict]) -> list[dict]:
    summary = []
    for project in sorted({b.project for b in bugs}):
        mine = [r for r in rows if r["project"] == project]
        summary.append({
            "project": project,
            "bugs": sum(b.project == project for b in bugs),
            "bugs_with_faulty": len({r["bug_id"] for r in mine if int(r["faulty"])}),
            "files": len({(r["bug_id"], r["path"]) for r in mine}),
            "functions": len(mine),
            "faulty": sum(int(r["faulty"]) for r in mine),
            "issues": sum(i["project"] == project for i in issues),
        })
    return summary


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="BugsInPy'den fonksiyon düzeyinde veri seti üret.")
    parser.add_argument("--bugsinpy", type=Path, default=WORK / "BugsInPy")
    parser.add_argument("--projects", nargs="*", help="Boş bırakılırsa 17 projenin tamamı.")
    parser.add_argument("--out", type=Path, default=DESTINATION)
    args = parser.parse_args(argv)
    bugs = load_bugs(args.bugsinpy, args.projects or None)
    rows, issues = [], []
    for bug in bugs:
        try:
            repo = ensure_clone(bug.github_url, CLONES / bug.project)
            bug_rows, bug_issues = mine_bug(bug, repo, SNAPSHOTS)
        except (RuntimeError, subprocess.CalledProcessError) as error:
            bug_rows, bug_issues = [], [issue(bug, f"git: {error}"[:200])]
        rows += bug_rows
        issues += bug_issues
        faulty = sum(r["faulty"] for r in bug_rows)
        print(f"{bug.project} {bug.bug_id}: {len(bug_rows)} fonksiyon, {faulty} hatalı", flush=True)
    write_csv(args.out / "functions.csv", FIELDS, rows)
    write_csv(args.out / "issues.csv", ISSUE_FIELDS, issues)
    write_csv(args.out / "dataset-summary.csv", SUMMARY_FIELDS, summarize(bugs, rows, issues))


if __name__ == "__main__":
    main()
```

- [ ] **Adım 4: Testin geçtiğini gör**

Run: `python -B -m pytest -q -p no:cacheprovider tests/test_faults_mine.py`
Expected: `2 passed` (Windows'taki "LF will be replaced by CRLF" uyarıları zararsızdır).

- [ ] **Adım 5: Pilotu çalıştır**

Run: `python -B -m experiments.faults.mine --projects tqdm httpie black --out experiments/work/faults/pilot`
Expected: Her hata için bir satır, örneğin `black 1: 412 fonksiyon, 1 hatalı`. Sonra şunları kontrol et:
- `experiments/work/faults/pilot/dataset-summary.csv` içinde üç proje var ve `bugs_with_faulty` her projede `bugs` sayısına yakın.
- `issues.csv` içindeki `buggy_not_parent`, `no_source_change` ve sözdizimi hatası sayıları not edilir.
- Rastgele 3 hatalı satırı elle doğrula: `git -C experiments/work/faults/clones/black diff <buggy> <fixed> -- <yol>` çıktısındaki değişikliğin gerçekten o fonksiyonda olduğunu gör. Uyuşmazlık varsa önce `labels.py` için bir test ekle, sonra düzelt.

- [ ] **Adım 6: Commit (kullanıcı çalıştırır)**

```cmd
git add experiments/faults/mine.py tests/test_faults_mine.py
git commit -m "BugsInPy madencilik hatti ve pilot"
```

---

### Task 4: 17 projenin tamamı (Gün 2–3)

**Files:**
- Create (çıktı): `experiments/evidence/faults/functions.csv`, `issues.csv`, `dataset-summary.csv`

**Interfaces:**
- Consumes: `python -B -m experiments.faults.mine` (Task 3)
- Produces: Sonraki görevlerin girdisi olan `functions.csv` ve `SNAPSHOTS` altındaki dosya kopyaları

- [ ] **Adım 1: Tam koşumu arka planda başlat**

Run: `python -B -m experiments.faults.mine *> experiments/work/faults/mine.log`
Expected: pandas tembel blob indirmesi yüzünden uzun sürer (yaklaşık 30–90 dakika). Uzun koşumu arka planda çalıştır ve bitmesini bekle.

- [ ] **Adım 2: Sonuçları denetle**

Run: `python -B -c "import csv; rows=list(csv.DictReader(open('experiments/evidence/faults/dataset-summary.csv', encoding='utf-8'))); [print(r) for r in rows]"`
Expected: 17 satır. Klonlanamayan veya tamamen başarısız olan bir proje varsa `issues.csv` içindeki `git:` satırlarına bak. Sorun ağdan kaynaklanıyorsa yalnızca o projeyi yeniden çalıştır; tam koşum dosyaları ezeceği için önce ikinci koşumu ayrı bir `--out` klasörüne yazdır, sonra CSV'leri birleştirmek yerine tam koşumu tekrarla.

- [ ] **Adım 3: Veri seti boyutunu kaydet**

`experiments/evidence/faults/dataset-summary.csv` makalenin "Materyal" tablosunun kaynağıdır. Toplam fonksiyon sayısı, hatalı fonksiyon oranı, `buggy_not_parent` ve sözdizimi hatası sayıları bu dosyadan ve `issues.csv`'den alınır.

- [ ] **Adım 4: Commit (kullanıcı çalıştırır)**

```cmd
git add experiments/evidence/faults
git commit -m "BugsInPy fonksiyon duzeyinde veri seti"
```

---

### Task 5: radon öznitelikleri (Gün 4)

**Files:**
- Create: `experiments/faults/features.py`
- Test: `tests/test_faults_features.py`

**Interfaces:**
- Consumes: `read_csv`, `write_csv`, `DESTINATION`, `SNAPSHOTS`, `FIELDS` (Task 3)
- Produces: `FEATURES` (21 ad, sıra sabit: `branch_score, line_span, radon_cc, loc, lloc, sloc, comments, multi, blank, h1, h2, N1, N2, vocabulary, length, volume, difficulty, effort, time, bugs, mi`), `CONSTRUCTS = ("with", "assert", "loop_else", "try_else")`, `segment(source, start, end) -> str`, `radon_cc_by_line(source) -> dict[int, int]`, `function_features(source, start, end, cc_by_line) -> dict`, `construct_counts(code: str) -> dict[str, int]`, çıktı `features.csv` = `FIELDS` + `FEATURES[2:]` + `CONSTRUCTS` + `feature_error`

- [ ] **Adım 1: Başarısız testi yaz**

`tests/test_faults_features.py`:

```python
from experiments.faults.features import (
    construct_counts, function_features, radon_cc_by_line, segment,
)

SOURCE = """class Sinif:
    def metot(self, xs):
        for x in xs:
            if x:
                return x
        return None


def dis(a):
    def ic(b):
        if b:
            return 1
        return 0
    return ic(a)
"""


def test_radon_cc_by_line_covers_methods_and_closures():
    cc = radon_cc_by_line(SOURCE)
    assert cc[2] == 3   # for + if
    assert cc[9] == 1   # iç fonksiyonun dalı dış fonksiyona katılmaz
    assert cc[10] == 2


def test_segment_dedents_a_method():
    assert segment(SOURCE, 2, 6).startswith("def metot(self, xs):\n    for x in xs:")


def test_function_features_has_all_columns():
    values = function_features(SOURCE, 2, 6, radon_cc_by_line(SOURCE))
    assert values["radon_cc"] == 3
    assert values["sloc"] == 5
    assert values["h1"] >= 1 and values["volume"] > 0
    assert 0 <= values["mi"] <= 100


def test_construct_counts_skip_nested_definitions():
    code = (
        "def f(p):\n"
        "    with open(p) as h:\n"
        "        assert h\n"
        "    for x in p:\n"
        "        pass\n"
        "    else:\n"
        "        pass\n"
        "    try:\n"
        "        pass\n"
        "    except OSError:\n"
        "        pass\n"
        "    else:\n"
        "        pass\n"
        "    def g():\n"
        "        with open(p):\n"
        "            pass\n"
    )
    assert construct_counts(code) == {"with": 1, "assert": 1, "loop_else": 1, "try_else": 1}
```

- [ ] **Adım 2: Testin başarısız olduğunu gör**

Run: `python -B -m pytest -q -p no:cacheprovider tests/test_faults_features.py`
Expected: FAIL, `ModuleNotFoundError`

- [ ] **Adım 3: Uygulamayı yaz**

`experiments/faults/features.py`:

```python
"""Add radon metrics and AS1 construct counts to each mined function."""

import argparse
import ast
import textwrap
import tokenize
from pathlib import Path

from radon.complexity import cc_visit
from radon.metrics import h_visit, mi_visit
from radon.raw import analyze

from experiments.faults.mine import DESTINATION, FIELDS, SNAPSHOTS, read_csv, write_csv

RAW = ("loc", "lloc", "sloc", "comments", "multi", "blank")
HALSTEAD = ("h1", "h2", "N1", "N2", "vocabulary", "length", "volume",
            "difficulty", "effort", "time", "bugs")
FEATURES = ("branch_score", "line_span", "radon_cc", *RAW, *HALSTEAD, "mi")
CONSTRUCTS = ("with", "assert", "loop_else", "try_else")
NESTED = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)
OUTPUT_FIELDS = (*FIELDS, *FEATURES[2:], *CONSTRUCTS, "feature_error")


def segment(source: str, start: int, end: int) -> str:
    return textwrap.dedent("\n".join(source.splitlines()[start - 1 : end])) + "\n"


def radon_cc_by_line(source: str) -> dict[int, int]:
    result: dict[int, int] = {}

    def walk(blocks) -> None:
        for block in blocks:
            if hasattr(block, "methods"):
                walk(block.methods)
                walk(getattr(block, "inner_classes", []))
            else:
                result[block.lineno] = block.complexity
                walk(getattr(block, "closures", []))

    walk(cc_visit(source))
    return result


def function_features(source: str, start: int, end: int, cc_by_line: dict[int, int]) -> dict:
    code = segment(source, start, end)
    raw = analyze(code)
    halstead = h_visit(code).total
    values = {"radon_cc": cc_by_line.get(start)}
    values.update({name: getattr(raw, name) for name in RAW})
    values.update({name: getattr(halstead, name) for name in HALSTEAD})
    values["mi"] = mi_visit(code, True)
    return values


def construct_counts(code: str) -> dict[str, int]:
    """Constructs radon counts but this tool's branch score does not."""
    counts = dict.fromkeys(CONSTRUCTS, 0)
    stack = list(ast.parse(code).body[0].body)
    while stack:
        node = stack.pop()
        if isinstance(node, NESTED):
            continue
        if isinstance(node, (ast.With, ast.AsyncWith)):
            counts["with"] += 1
        elif isinstance(node, ast.Assert):
            counts["assert"] += 1
        elif isinstance(node, (ast.For, ast.AsyncFor, ast.While)) and node.orelse:
            counts["loop_else"] += 1
        elif isinstance(node, (ast.Try, ast.TryStar)) and node.orelse:
            counts["try_else"] += 1
        stack.extend(ast.iter_child_nodes(node))
    return counts


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Fonksiyonlara radon metriklerini ekle.")
    parser.add_argument("--functions", type=Path, default=DESTINATION / "functions.csv")
    parser.add_argument("--snapshots", type=Path, default=SNAPSHOTS)
    parser.add_argument("--out", type=Path, default=DESTINATION / "features.csv")
    args = parser.parse_args(argv)
    groups: dict[tuple[str, str, str], list[dict]] = {}
    for row in read_csv(args.functions):
        groups.setdefault((row["project"], row["bug_id"], row["path"]), []).append(row)
    output, failed = [], 0
    for (project, bug_id, path), rows in groups.items():
        with tokenize.open(args.snapshots / project / bug_id / path) as handle:
            source = handle.read()
        try:
            cc = radon_cc_by_line(source)
        except Exception:  # ponytail: radon kendi ayrıştırıcısında düşerse CC boş kalır
            cc = {}
        for row in rows:
            start, end = int(row["start_line"]), int(row["end_line"])
            try:
                values = function_features(source, start, end, cc)
                values.update(construct_counts(segment(source, start, end)))
                values["feature_error"] = ""
            except Exception as error:  # third-party analysis boundary; reason is recorded
                values = {"feature_error": type(error).__name__}
                failed += 1
            output.append({**row, **values})
    write_csv(args.out, OUTPUT_FIELDS, output)
    print(f"{len(output)} fonksiyon, {failed} öznitelik hatası", flush=True)


if __name__ == "__main__":
    main()
```

- [ ] **Adım 4: Testin geçtiğini gör**

Run: `python -B -m pytest -q -p no:cacheprovider tests/test_faults_features.py`
Expected: `4 passed`. `cc[2] == 3` başarısız olursa kurulu radon sürümünün o yapıyı nasıl saydığını `python -c "from radon.complexity import cc_visit; ..."` ile gör ve beklenen değeri radon'un davranışına göre düzelt; bu sayı AS1 tartışmasında kullanılacak.

- [ ] **Adım 5: Tam veride çalıştır**

Run: `python -B -m experiments.faults.features`
Expected: `N fonksiyon, k öznitelik hatası`. `k`, N'in %1'inden büyükse `feature_error` sütunundaki türleri say ve en sık olanı düzelt.

- [ ] **Adım 6: Commit (kullanıcı çalıştırır)**

```cmd
git add experiments/faults/features.py tests/test_faults_features.py experiments/evidence/faults/features.csv
git commit -m "radon oznitelikleri ve AS1 yapi sayilari"
```

---

### Task 6: AS1 · ölçüm uyumu (Gün 4)

**Files:**
- Create: `experiments/faults/agreement.py`
- Test: `tests/test_faults_agreement.py`

**Interfaces:**
- Consumes: `CONSTRUCTS` (Task 5); `features.csv` satırları (`dict[str, str]`)
- Produces: `agreement(rows: list[dict]) -> dict` anahtarları `n, spearman_rho, p_value, exact_match_share, explained_share, differences`

- [ ] **Adım 1: Başarısız testi yaz**

`tests/test_faults_agreement.py`:

```python
import pytest

from experiments.faults.agreement import agreement


def row(ours, radon, **constructs):
    values = {"with": 0, "assert": 0, "loop_else": 0, "try_else": 0, **constructs}
    return {"branch_score": str(ours), "radon_cc": str(radon), **{k: str(v) for k, v in values.items()}}


def test_agreement_explains_differences_by_constructs():
    rows = [
        row(1, 2, **{"with": 1}),  # `with` Python anahtar kelimesi olduğu için sözlükle verilir
        row(3, 3),
        row(2, 4, **{"assert": 1}),
        {"branch_score": "5", "radon_cc": ""},
    ]
    result = agreement(rows)
    assert result["n"] == 3
    assert result["spearman_rho"] == pytest.approx(0.5)
    assert result["exact_match_share"] == pytest.approx(1 / 3)
    assert result["explained_share"] == pytest.approx(2 / 3)
    assert result["differences"] == {"0": 1, "1": 1, "2": 1}
```

- [ ] **Adım 2: Testin başarısız olduğunu gör**

Run: `python -B -m pytest -q -p no:cacheprovider tests/test_faults_agreement.py`
Expected: FAIL, `ModuleNotFoundError`

- [ ] **Adım 3: Uygulamayı yaz**

`experiments/faults/agreement.py`:

```python
"""AS1: how closely this tool's branch score follows radon's cyclomatic complexity."""

from collections import Counter

from scipy.stats import spearmanr

from experiments.faults.features import CONSTRUCTS


def agreement(rows: list[dict]) -> dict:
    usable = [r for r in rows if r.get("radon_cc") not in ("", None)]
    ours = [int(r["branch_score"]) for r in usable]
    theirs = [int(float(r["radon_cc"])) for r in usable]
    rho, p_value = spearmanr(ours, theirs)
    differences = [t - o for o, t in zip(ours, theirs)]
    explained = [
        d == sum(int(r[name]) for name in CONSTRUCTS) for d, r in zip(differences, usable)
    ]
    return {
        "n": len(usable),
        "spearman_rho": float(rho),
        "p_value": float(p_value),
        "exact_match_share": sum(d == 0 for d in differences) / len(differences),
        "explained_share": sum(explained) / len(explained),
        "differences": {str(k): v for k, v in sorted(Counter(differences).items())},
    }
```

- [ ] **Adım 4: Testin geçtiğini gör**

Run: `python -B -m pytest -q -p no:cacheprovider tests/test_faults_agreement.py`
Expected: `1 passed`

- [ ] **Adım 5: Commit (kullanıcı çalıştırır)**

```cmd
git add experiments/faults/agreement.py tests/test_faults_agreement.py
git commit -m "AS1 olcum uyumu analizi"
```

---

### Task 7: Sınıflandırıcılar ve istatistik (Gün 5–6)

**Files:**
- Create: `experiments/faults/models.py`
- Test: `tests/test_faults_models.py`

**Interfaces:**
- Produces: `SEED = 0`, `logistic() -> Pipeline`, `classifiers() -> dict[str, estimator]` (anahtarlar `Rastgele, LR, NB, DT, kNN, RF, Voting, Bagging, AdaBoost, GBM`), `evaluate(X: np.ndarray, y: np.ndarray, groups: np.ndarray | None = None, models: dict | None = None, select=None, folds: int = 10) -> list[dict]` (her satır `fold, model, auc, f1, mcc`), `summarize(results) -> dict[str, dict[str, float]]` (medyanlar), `holm(p_values: dict[str, float]) -> dict[str, float]`, `cliffs_delta(a, b) -> float`, `compare(results, baseline: list[float], metric: str) -> dict`

- [ ] **Adım 1: Başarısız testi yaz**

`tests/test_faults_models.py`:

```python
import numpy as np
import pytest
from sklearn.datasets import make_classification

from experiments.faults.models import cliffs_delta, compare, evaluate, holm, logistic, summarize


def test_holm_is_monotone_and_capped():
    assert holm({"a": 0.01, "b": 0.04, "c": 0.03}) == pytest.approx({"a": 0.03, "c": 0.06, "b": 0.06})
    assert holm({"a": 0.6, "b": 0.7})["b"] == 1.0


def test_cliffs_delta():
    assert cliffs_delta([3, 4], [1, 2]) == 1.0
    assert cliffs_delta([1, 2], [1, 2]) == 0.0


def data():
    X, y = make_classification(n_samples=400, n_features=6, n_informative=2, n_redundant=0,
                               weights=[0.8], shuffle=False, random_state=0)
    return X, y, np.arange(400) % 40


def test_evaluate_runs_every_model_on_every_fold():
    X, y, groups = data()
    results = evaluate(X, y, groups)
    assert len(results) == 10 * 10
    medians = summarize(results)
    assert medians["RF"]["auc"] > 0.8
    assert 0.35 < medians["Rastgele"]["auc"] < 0.65


def test_compare_reports_friedman_and_baseline_tests():
    X, y, groups = data()
    results = evaluate(X, y, groups)
    baseline = [r["auc"] for r in evaluate(X[:, [5]], y, groups, models={"LOC-LR": logistic()})]
    report = compare(results, baseline, "auc")
    assert 0 <= report["friedman"]["p"] <= 1
    assert set(report["vs_baseline"]) == {"LR", "NB", "DT", "kNN", "RF", "Voting", "Bagging", "AdaBoost", "GBM"}
    assert report["vs_baseline"]["RF"]["cliffs_delta"] > 0
```

- [ ] **Adım 2: Testin başarısız olduğunu gör**

Run: `python -B -m pytest -q -p no:cacheprovider tests/test_faults_models.py`
Expected: FAIL, `ModuleNotFoundError`

- [ ] **Adım 3: Uygulamayı yaz**

`experiments/faults/models.py`:

```python
"""Classifiers, grouped cross-validation and the statistical comparison (AS2)."""

import numpy as np
from scipy.stats import friedmanchisquare, wilcoxon
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import (
    AdaBoostClassifier, BaggingClassifier, GradientBoostingClassifier,
    RandomForestClassifier, VotingClassifier,
)
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, matthews_corrcoef, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

SEED = 0
METRICS = ("auc", "f1", "mcc")


def logistic():
    return make_pipeline(
        StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced")
    )


def classifiers() -> dict:
    rf = RandomForestClassifier(
        n_estimators=300, class_weight="balanced", random_state=SEED, n_jobs=-1
    )
    return {
        "Rastgele": DummyClassifier(strategy="stratified", random_state=SEED),
        "LR": logistic(),
        "NB": GaussianNB(),
        "DT": DecisionTreeClassifier(class_weight="balanced", min_samples_leaf=5, random_state=SEED),
        "kNN": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=15)),
        "RF": rf,
        "Voting": VotingClassifier(
            [("lr", logistic()), ("nb", GaussianNB()), ("rf", rf)], voting="soft"
        ),
        "Bagging": BaggingClassifier(
            DecisionTreeClassifier(min_samples_leaf=5, random_state=SEED),
            n_estimators=100, random_state=SEED, n_jobs=-1,
        ),
        "AdaBoost": AdaBoostClassifier(n_estimators=200, random_state=SEED),
        "GBM": GradientBoostingClassifier(random_state=SEED),
    }


def evaluate(X, y, groups=None, models=None, select=None, folds: int = 10) -> list[dict]:
    if groups is None:
        splitter = StratifiedKFold(folds, shuffle=True, random_state=SEED)
    else:
        splitter = StratifiedGroupKFold(folds, shuffle=True, random_state=SEED)
    models = models or classifiers()
    results = []
    for fold, (train, test) in enumerate(splitter.split(X, y, groups)):
        if len(set(y[test])) < 2:
            raise ValueError(f"Katman {fold} tek sınıf içeriyor; katman sayısını düşür.")
        columns = select(X[train], y[train]) if select else list(range(X.shape[1]))
        for name, model in models.items():
            fitted = clone(model).fit(X[train][:, columns], y[train])
            proba = fitted.predict_proba(X[test][:, columns])[:, 1]
            predicted = fitted.predict(X[test][:, columns])
            results.append({
                "fold": fold, "model": name,
                "auc": float(roc_auc_score(y[test], proba)),
                "f1": float(f1_score(y[test], predicted, zero_division=0)),
                "mcc": float(matthews_corrcoef(y[test], predicted)),
            })
    return results


def scores(results: list[dict], metric: str) -> dict[str, list[float]]:
    by_model: dict[str, list[float]] = {}
    for row in sorted(results, key=lambda r: r["fold"]):
        by_model.setdefault(row["model"], []).append(row[metric])
    return by_model


def summarize(results: list[dict]) -> dict[str, dict[str, float]]:
    return {
        model: {m: float(np.median(scores(results, m)[model])) for m in METRICS}
        for model in scores(results, "auc")
    }


def holm(p_values: dict[str, float]) -> dict[str, float]:
    ordered = sorted(p_values.items(), key=lambda item: item[1])
    adjusted, running = {}, 0.0
    for rank, (name, p) in enumerate(ordered):
        running = max(running, min(1.0, (len(ordered) - rank) * p))
        adjusted[name] = running
    return adjusted


def cliffs_delta(a, b) -> float:
    greater = sum(x > y for x in a for y in b)
    less = sum(x < y for x in a for y in b)
    return (greater - less) / (len(a) * len(b))


def compare(results: list[dict], baseline: list[float], metric: str) -> dict:
    tested = {n: s for n, s in scores(results, metric).items() if n != "Rastgele"}
    statistic, p_value = friedmanchisquare(*tested.values())
    raw = {n: float(wilcoxon(s, baseline).pvalue) for n, s in tested.items()}
    adjusted = holm(raw)
    return {
        "friedman": {"statistic": float(statistic), "p": float(p_value)},
        "baseline_median": float(np.median(baseline)),
        "vs_baseline": {
            n: {"median": float(np.median(s)), "p_holm": adjusted[n],
                "cliffs_delta": cliffs_delta(s, baseline)}
            for n, s in tested.items()
        },
    }
```

- [ ] **Adım 4: Testin geçtiğini gör**

Run: `python -B -m pytest -q -p no:cacheprovider tests/test_faults_models.py`
Expected: `4 passed`. GBM ve Voting yüzünden birkaç dakika sürebilir.

- [ ] **Adım 5: Commit (kullanıcı çalıştırır)**

```cmd
git add experiments/faults/models.py tests/test_faults_models.py
git commit -m "Siniflandiricilar, gruplu capraz dogrulama ve istatistik testleri"
```

---

### Task 8: AS3 çoğunluk oylaması ve NASA CM1 (Gün 6)

**Files:**
- Modify: `experiments/faults/models.py` (sonuna iki fonksiyon)
- Create: `experiments/data/cm1.csv`
- Test: `tests/test_faults_models.py` (yeni testler)

**Interfaces:**
- Produces: `majority_vote(X, y, keep: int | None = None) -> list[int]` (en az iki yöntemin seçtiği sütun indeksleri, artan sırada), `load_cm1(path: Path) -> tuple[np.ndarray, np.ndarray, list[str]]`

- [ ] **Adım 1: Başarısız testleri ekle**

`tests/test_faults_models.py` sonuna:

```python
from experiments.faults.models import load_cm1, majority_vote


def test_majority_vote_keeps_informative_columns():
    X, y, _ = data()
    selected = majority_vote(X, y)
    assert {0, 1} <= set(selected)
    assert selected == sorted(selected)


def test_load_cm1(tmp_path):
    path = tmp_path / "cm1.csv"
    path.write_text("loc,v(g),defects\n1.1,1.4,false\n12,3,true\n", encoding="utf-8")
    X, y, names = load_cm1(path)
    assert names == ["loc", "v(g)"]
    assert X.tolist() == [[1.1, 1.4], [12.0, 3.0]]
    assert y.tolist() == [0, 1]
```

- [ ] **Adım 2: Testlerin başarısız olduğunu gör**

Run: `python -B -m pytest -q -p no:cacheprovider tests/test_faults_models.py -k "majority or cm1"`
Expected: FAIL, `ImportError: cannot import name 'load_cm1'`

- [ ] **Adım 3: Uygulamayı ekle**

`experiments/faults/models.py` dosyasının import bloğuna şu üç satırı ekle:

```python
import csv
from pathlib import Path
from sklearn.feature_selection import f_classif, mutual_info_classif
```

Dosyanın sonuna şu iki fonksiyonu ekle:

```python
def majority_vote(X, y, keep: int | None = None) -> list[int]:
    """Borandağ et al. (2019): keep columns chosen by at least two of three filters."""
    keep = keep or (X.shape[1] + 1) // 2
    forest = RandomForestClassifier(n_estimators=200, random_state=SEED, n_jobs=-1).fit(X, y)
    rankings = (
        np.nan_to_num(f_classif(X, y)[0]),
        mutual_info_classif(X, y, random_state=SEED),
        forest.feature_importances_,
    )
    votes = np.zeros(X.shape[1], dtype=int)
    for ranking in rankings:
        votes[np.argsort(-ranking, kind="stable")[:keep]] += 1
    return [i for i in range(X.shape[1]) if votes[i] >= 2]


def load_cm1(path: Path) -> tuple[np.ndarray, np.ndarray, list[str]]:
    with Path(path).open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    names = [name for name in rows[0] if name != "defects"]
    X = np.array([[float(row[name]) for name in names] for row in rows])
    y = np.array([row["defects"].strip().lower() in ("true", "yes", "1") for row in rows], dtype=int)
    return X, y, names
```

- [ ] **Adım 4: Testlerin geçtiğini gör**

Run: `python -B -m pytest -q -p no:cacheprovider tests/test_faults_models.py`
Expected: `6 passed`

- [ ] **Adım 5: CM1 verisini kopyala**

Run: `Copy-Item "C:\Users\pc\OneDrive\Masaüstü\DERSLER\not\Hafta-4-Yazılım Kalite\cm1 (1).csv" experiments\data\cm1.csv` (önce `New-Item -ItemType Directory -Force experiments\data`)
Run: `python -B -c "from experiments.faults.models import load_cm1; X, y, n = load_cm1('experiments/data/cm1.csv'); print(X.shape, y.sum(), n[:5])"`
Expected: `(498, 21)` ve hatalı modül sayısı (yaklaşık 49). Farklıysa gerçek değeri makalede kullan.

- [ ] **Adım 6: Commit (kullanıcı çalıştırır)**

```cmd
git add experiments/faults/models.py tests/test_faults_models.py experiments/data/cm1.csv
git commit -m "AS3 cogunluk oylamasi ve NASA CM1 okuyucu"
```

---

### Task 9: Deney koşucusu ve rapor (Gün 7)

**Files:**
- Create: `experiments/faults/run.py`, `experiments/faults/report.py`
- Create (çıktı): `experiments/evidence/faults/results.json`, `folds.csv`, `auc.png`, `as1.png`, `experiments/results-faults.md`
- Test: `tests/test_faults_report.py`

**Interfaces:**
- Consumes: `agreement` (Task 6); `FEATURES` (Task 5); `evaluate, compare, summarize, logistic, majority_vote, load_cm1, SEED` (Task 7–8); `read_csv, write_csv, DESTINATION` (Task 3); `experiments.study.report.tr(value: float) -> str` (ondalık virgüllü sayı)
- Produces: `results.json` anahtarları `meta, as1, as2, as3, cm1`; `report.markdown(result: dict, summary: list[dict]) -> str`

- [ ] **Adım 1: `run.py` dosyasını yaz**

```python
"""Run AS1, AS2, AS3 and the NASA CM1 comparison on the mined dataset."""

import json
import platform
from importlib.metadata import version

import numpy as np

from experiments.faults.agreement import agreement
from experiments.faults.features import FEATURES
from experiments.faults.mine import DESTINATION, read_csv, write_csv
from experiments.faults.models import (
    SEED, compare, evaluate, load_cm1, logistic, majority_vote, summarize,
)
from experiments.run import ROOT
from kodkalitesi.report import atomically_write

CM1 = ROOT / "experiments" / "data" / "cm1.csv"


def matrix(rows: list[dict], names: tuple[str, ...]) -> np.ndarray:
    values = np.array([[float(r[n]) for n in names] for r in rows])
    return np.log1p(np.clip(values, 0, None))


def main() -> None:
    rows = [r for r in read_csv(DESTINATION / "features.csv") if not r["feature_error"] and r["radon_cc"]]
    X, y = matrix(rows, FEATURES), np.array([int(r["faulty"]) for r in rows])
    groups = np.array([f"{r['project']}:{r['path']}" for r in rows])
    full = evaluate(X, y, groups)
    loc = evaluate(X[:, [FEATURES.index("sloc")]], y, groups, models={"LOC-LR": logistic()})
    selected = evaluate(X, y, groups, select=majority_vote)
    X_cm1, y_cm1, cm1_names = load_cm1(CM1)
    cm1 = evaluate(np.log1p(np.clip(X_cm1, 0, None)), y_cm1)
    baseline = {m: [r[m] for r in sorted(loc, key=lambda r: r["fold"])] for m in ("auc", "mcc")}
    result = {
        "meta": {
            "python": platform.python_version(), "seed": SEED, "features": list(FEATURES),
            "versions": {p: version(p) for p in ("scikit-learn", "scipy", "numpy", "radon")},
            "groups": "project:path", "folds": 10,
        },
        "as1": agreement(rows),
        "as2": {
            "functions": len(y), "faulty": int(y.sum()),
            "summary": summarize(full), "loc_baseline": summarize(loc)["LOC-LR"],
            "auc": compare(full, baseline["auc"], "auc"),
            "mcc": compare(full, baseline["mcc"], "mcc"),
        },
        "as3": {
            "selected_on_all_data": [FEATURES[i] for i in majority_vote(X, y)],
            "summary": summarize(selected),
            "auc": compare(selected, baseline["auc"], "auc"),
        },
        "cm1": {"rows": len(y_cm1), "faulty": int(y_cm1.sum()), "features": cm1_names,
                "summary": summarize(cm1)},
    }
    folds = [{"setting": s, **r} for s, rs in
             (("tum", full), ("loc", loc), ("secim", selected), ("cm1", cm1)) for r in rs]
    write_csv(DESTINATION / "folds.csv", ("setting", "fold", "model", "auc", "f1", "mcc"), folds)
    atomically_write(DESTINATION / "results.json", json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(result["as2"]["summary"], indent=1))


if __name__ == "__main__":
    main()
```

- [ ] **Adım 2: Rapor için başarısız testi yaz**

Grafik kodunu yazmadan önce `dataviz` skill'ini oku. `tests/test_faults_report.py`:

```python
from experiments.faults.report import markdown


def test_markdown_uses_turkish_decimals_and_lists_models():
    result = {
        "as1": {"n": 10, "spearman_rho": 0.912, "exact_match_share": 0.5, "explained_share": 0.8},
        "as2": {"functions": 10, "faulty": 2, "loc_baseline": {"auc": 0.61, "f1": 0.2, "mcc": 0.1},
                "auc": {"friedman": {"statistic": 3.0, "p": 0.04},
                        "vs_baseline": {"RF": {"median": 0.74, "p_holm": 0.01, "cliffs_delta": 0.6}}},
                "summary": {"RF": {"auc": 0.74, "f1": 0.3, "mcc": 0.2}}},
        "as3": {"selected_on_all_data": ["sloc", "volume"], "summary": {"RF": {"auc": 0.73, "f1": 0.3, "mcc": 0.2}}},
        "cm1": {"rows": 498, "faulty": 49, "summary": {"RF": {"auc": 0.7, "f1": 0.3, "mcc": 0.2}}},
    }
    summary = [{"project": "black", "bugs": "23", "bugs_with_faulty": "22", "files": "30",
                "functions": "900", "faulty": "40", "issues": "1"}]
    text = markdown(result, summary)
    assert "0,91" in text and "| RF | 0,74 |" in text and "black" in text and "sloc, volume" in text
```

- [ ] **Adım 3: Testin başarısız olduğunu gör**

Run: `python -B -m pytest -q -p no:cacheprovider tests/test_faults_report.py`
Expected: FAIL, `ModuleNotFoundError`

- [ ] **Adım 4: `report.py` dosyasını yaz**

```python
"""Tables and figures for the paper and the slides."""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from experiments.faults.mine import DESTINATION, read_csv
from experiments.run import ROOT
from experiments.study.report import tr
from kodkalitesi.report import atomically_write

OUTPUT = ROOT / "experiments" / "results-faults.md"


def markdown(result: dict, summary: list[dict]) -> str:
    as1, as2, as3, cm1 = result["as1"], result["as2"], result["as3"], result["cm1"]
    lines = ["# Hata tahmini sonuçları", "", "## Veri seti", "",
             "| Proje | Hata | Hatalı fonksiyonu olan hata | Dosya | Fonksiyon | Hatalı | Sorun |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    lines += [f"| {r['project']} | {r['bugs']} | {r['bugs_with_faulty']} | {r['files']} | "
              f"{r['functions']} | {r['faulty']} | {r['issues']} |" for r in summary]
    lines += ["", "## AS1 · Ölçüm uyumu", "",
              f"{as1['n']} fonksiyonda Spearman ρ = {tr(as1['spearman_rho'])}. Puanların "
              f"%{tr(100 * as1['exact_match_share'])} kadarı birebir aynı; farkların "
              f"%{tr(100 * as1['explained_share'])} kadarı `with`, `assert` ve `else` dallarıyla açıklanıyor.",
              "", "## AS2 · Sınıflandırıcılar (10 katlı gruplu çapraz doğrulama, medyan)", "",
              f"{as2['functions']} fonksiyon, {as2['faulty']} hatalı. Yalnızca LOC tabanı AUC = "
              f"{tr(as2['loc_baseline']['auc'])}. Friedman p = {tr(as2['auc']['friedman']['p'])}.", "",
              "| Model | AUC | F1 | MCC | Holm p (AUC, LOC'a karşı) | Cliff's δ |",
              "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for name, test in as2["auc"]["vs_baseline"].items():
        s = as2["summary"][name]
        lines.append(f"| {name} | {tr(s['auc'])} | {tr(s['f1'])} | {tr(s['mcc'])} | "
                     f"{tr(test['p_holm'])} | {tr(test['cliffs_delta'])} |")
    lines += ["", "## AS3 · Çoğunluk oylaması", "",
              f"Tüm veride seçilen metrikler: {', '.join(as3['selected_on_all_data'])}.", "",
              "| Model | AUC (seçimli) | AUC (tüm metrikler) |", "| --- | ---: | ---: |"]
    lines += [f"| {n} | {tr(s['auc'])} | {tr(as2['summary'][n]['auc'])} |"
              for n, s in as3["summary"].items() if n in as2["summary"]]
    lines += ["", "## NASA CM1", "", f"{cm1['rows']} modül, {cm1['faulty']} hatalı.", "",
              "| Model | AUC | MCC |", "| --- | ---: | ---: |"]
    lines += [f"| {n} | {tr(s['auc'])} | {tr(s['mcc'])} |" for n, s in cm1["summary"].items()]
    return "\n".join(lines) + "\n"


def figures(result: dict, folds: list[dict]) -> None:
    models = list(result["as2"]["auc"]["vs_baseline"])
    data = [[float(r["auc"]) for r in folds if r["setting"] == "tum" and r["model"] == m] for m in models]
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.boxplot(data, tick_labels=models)
    ax.axhline(result["as2"]["loc_baseline"]["auc"], linestyle="--", color="gray",
               label="Yalnızca LOC (medyan)")
    ax.set_ylabel("AUC")
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(DESTINATION / "auc.png", dpi=200)
    plt.close(fig)


def main() -> None:
    result = json.loads((DESTINATION / "results.json").read_text(encoding="utf-8"))
    figures(result, read_csv(DESTINATION / "folds.csv"))
    atomically_write(OUTPUT, markdown(result, read_csv(DESTINATION / "dataset-summary.csv")))


if __name__ == "__main__":
    main()
```

Not: AS1 için ikinci bir şekil (dallanma puanı ve radon CC dağılımı) gerekiyorsa `dataviz` skill'inin önerdiği biçimde `figures` içine ekle ve `as1.png` olarak kaydet.

- [ ] **Adım 5: Testin geçtiğini gör**

Run: `python -B -m pytest -q -p no:cacheprovider tests/test_faults_report.py`
Expected: `1 passed`

- [ ] **Adım 6: Tam koşum**

Run: `python -B -m experiments.faults.run` (arka planda; büyük veride 10–40 dakika)
Run: `python -B -m experiments.faults.report`
Expected: `results.json`, `folds.csv`, `auc.png` ve `experiments/results-faults.md` oluşur. `StratifiedGroupKFold` tek sınıflı katman hatası verirse bu, bir projenin dosyalarının çok büyük olduğunu gösterir; `folds` değerini 5'e düşür ve makalede belirt.

- [ ] **Adım 7: Tekrarlanabilirliği doğrula**

Run: `Get-FileHash experiments/evidence/faults/results.json`, ardından `python -B -m experiments.faults.run` ve aynı hash komutunu tekrar çalıştır.
Expected: İki hash aynı. Farklıysa hangi modelin rastgelelik kaynağının `random_state` almadığını bul ve düzelt.

- [ ] **Adım 8: Commit (kullanıcı çalıştırır)**

```cmd
git add experiments/faults/run.py experiments/faults/report.py tests/test_faults_report.py experiments/evidence/faults experiments/results-faults.md
git commit -m "Hata tahmini deneyleri, sonuc tablolari ve sekiller"
```

---

### Task 10: Makale (Gün 8–11)

**Files:**
- Create: `teslim/makale.md`, `experiments/build_paper.py`, `teslim/Bildiri.docx`
- Delete: `teslim/Akademik-Ozet.md`

**Interfaces:**
- Consumes: `experiments/results-faults.md`, `experiments/evidence/faults/results.json`, `dataset-summary.csv`, `auc.png`, `experiments/study/README.md` (ek bulgu), `experiments/results.md` (demo)
- Produces: `teslim/Bildiri.docx`

- [ ] **Adım 1: Ekip bilgisini kullanıcıdan al**

Dört ekip üyesinin adı, danışman unvanı ve adı (Doç. Dr. Emin Borandağ) ile sunum tarihi kullanıcıdan istenir. Bunlar gelmeden kapak yazılmaz.

- [ ] **Adım 2: Kaynakları doğrula**

Her kaynak web üzerinden yayın sayfasıyla karşılaştırılır; cilt, sayı, sayfa ve DOI düzeltilir. Doğrulanamayan kaynak listeden çıkarılır. Başlangıç listesi:
- McCabe, T.J. A complexity measure. IEEE Transactions on Software Engineering. 1976, SE-2(4), 308–320.
- Halstead, M.H. Elements of Software Science. Elsevier, New York, 1977.
- Coleman, D., Ash, D., Lowther, B., Oman, P. Using metrics to evaluate software system maintainability. Computer. 1994, 27(8), 44–49.
- Menzies, T., Greenwald, J., Frank, A. Data mining static code attributes to learn defect predictors. IEEE Transactions on Software Engineering. 2007, 33(1), 2–13.
- Lessmann, S., Baesens, B., Mues, C., Pietsch, S. Benchmarking classification models for software defect prediction. IEEE Transactions on Software Engineering. 2008, 34(4), 485–496.
- Hall, T., Beecham, S., Bowes, D., Gray, D., Counsell, S. A systematic literature review on fault prediction performance in software engineering. IEEE Transactions on Software Engineering. 2012, 38(6), 1276–1304.
- Shepperd, M., Song, Q., Sun, Z., Mair, C. Data quality: some comments on the NASA software defect datasets. IEEE Transactions on Software Engineering. 2013, 39(9), 1208–1215.
- Giger, E., D'Ambros, M., Pinzger, M., Gall, H.C. Method-level bug prediction. ESEM 2012.
- Pascarella, L., Palomba, F., Bacchelli, A. Re-evaluating method-level bug prediction. SANER 2018.
- Widyasari, R. ve ark. BugsInPy: a database of existing bugs in Python programs to enable controlled testing and debugging studies. ESEC/FSE 2020.
- Demšar, J. Statistical comparisons of classifiers over multiple data sets. Journal of Machine Learning Research. 2006, 7, 1–30.
- Borandağ, E., Özçift, A., Kılınç, D., Yücalar, F. Majority vote feature selection algorithm in software fault prediction. Computer Science and Information Systems. DOI: 10.2298/CSIS180312039B (cilt ve sayfa klasördeki PDF'ten okunur).
- Yucalar, F., Ozcift, A., Borandag, E., Kilinc, D. Multiple-classifiers in software quality engineering: Combining predictors to improve software fault prediction ability. Engineering Science and Technology, an International Journal. 2020 (cilt ve sayfa klasördeki PDF'ten okunur).
- Pedregosa, F. ve ark. Scikit-learn: Machine learning in Python. Journal of Machine Learning Research. 2011, 12, 2825–2830.

- [ ] **Adım 3: `teslim/makale.md` dosyasını yaz**

Biçim kuralları: `% ` ile başlayan satırlar kapakta ortalı ve kalın olur; `# ` ana bölümdür ve yeni sayfada başlar; `## ` alt bölümdür; `|` tablolar; `![Şekil 4.1. ...](experiments/evidence/faults/auc.png)` şekildir; `Tablo x.y.` ile başlayan satır ortalı başlıktır; `**kalın**` desteklenir. Atıflar şablondaki gibi "(Menzies ve ark., 2007)" biçimindedir. Metin özgün yazılır; benzerlik sınırı %30'dur.

Bölümler ve içerikleri:
1. **Kapak** (`%` satırları): üniversite, fakülte, bölüm, ders adı ve kodu, makale başlığı, ekip adları, danışman, Manisa–2026.
2. **ÖZET / ABSTRACT**: her biri en fazla 250 kelime; problem, veri (BugsInPy, gerçek hata sayısı), yöntem, AS1–AS3'ün ana sayıları; en fazla 7 anahtar kelime.
3. **1. GİRİŞ**: test bütçesi sorunu, hata tahmininin amacı; son paragraf "Çalışmanın amacı".
4. **2. GENEL BİLGİLER**: McCabe, Halstead, MI; NASA MDP ve sınırlılıkları (Shepperd ve ark.); sınıflandırıcı karşılaştırmaları (Lessmann ve ark., Hall ve ark.); fonksiyon düzeyinde tahmin (Giger ve ark., Pascarella ve ark.); hocanın iki çalışması; Python için boşluk.
5. **3. MATERYAL VE YÖNTEMLER**: 3.1 araç (AST sayım kuralı, mevcut testler, refaktör demo sonucu tek paragraf); 3.2 veri seti (BugsInPy, etiketleme, en içteki fonksiyon kuralı, temiz sınıf seçimi, Tablo: proje başına sayılar); 3.3 öznitelikler (21 metrik, log dönüşümü); 3.4 modeller ve değerlendirme (9 sınıflandırıcı, rastgele ve LOC tabanları, gruplu 10 katlı CV, AUC/F1/MCC, Friedman, Wilcoxon-Holm, Cliff's δ); 3.5 AS3 çoğunluk oylaması; 3.6 NASA CM1; donanım ve yazılım sürümleri (`results.json` içindeki `meta`).
6. **4. ARAŞTIRMA BULGULARI VE TARTIŞMA**: 4.1 AS1; 4.2 AS2 (Tablo ve `auc.png`); 4.3 AS3; 4.4 CM1 ile karşılaştırma; 4.5 ek bulgu: test zayıflığı ve pil vakası (`experiments/study/README.md` sayıları); 4.6 geçerlilik tehditleri (tasarım dokümanındaki dört madde).
7. **5. SONUÇ VE ÖNERİLER**: numaralı maddeler.
8. **KAYNAKLAR**: Adım 2'de doğrulanan liste, şablonun makale biçiminde.
9. **EKLER**: Ek A tekrar üretim komutları, Ek B ekip iş bölümü.

Her sayı yazıldığı anda `results.json` veya `results-faults.md` ile karşılaştırılır.

- [ ] **Adım 4: `experiments/build_paper.py` dosyasını yaz**

```python
"""Turn teslim/makale.md into the Word article in the department layout."""

import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "teslim" / "makale.md"
OUTPUT = ROOT / "teslim" / "Bildiri.docx"
IMAGE = re.compile(r"^!\[(.*)\]\((.+)\)$")
CENTER, JUSTIFY = WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.JUSTIFY


def set_font(style, size: int = 12, bold: bool | None = None) -> None:
    style.font.name = "Times New Roman"
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor(0, 0, 0)
    if bold is not None:
        style.font.bold = bold
    style.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Times New Roman")


def configure(document) -> None:
    set_font(document.styles["Normal"])
    normal = document.styles["Normal"].paragraph_format
    normal.line_spacing, normal.space_after = 1.5, Pt(6)
    for name in ("Heading 1", "Heading 2"):
        set_font(document.styles[name], bold=True)
    for section in document.sections:
        section.left_margin = section.right_margin = Cm(2.5)
        section.top_margin = section.bottom_margin = Cm(2.5)


def inline(paragraph, text: str) -> None:
    for part in re.split(r"(\*\*[^*]+\*\*)", text):
        if part.startswith("**") and part.endswith("**"):
            paragraph.add_run(part[2:-2]).bold = True
        elif part:
            paragraph.add_run(part)


def table(document, block: list[str]) -> None:
    rows = [[c.strip() for c in line.strip().strip("|").split("|")]
            for line in block if not set(line.strip()) <= set("|-: ")]
    grid = document.add_table(rows=len(rows), cols=len(rows[0]))
    grid.style = "Table Grid"
    for r, values in enumerate(rows):
        for c, value in enumerate(values):
            paragraph = grid.cell(r, c).paragraphs[0]
            paragraph.alignment = CENTER
            paragraph.paragraph_format.line_spacing = 1.0
            inline(paragraph, f"**{value}**" if r == 0 and value else value)


def build(source: Path = SOURCE, output: Path = OUTPUT) -> None:
    document = Document()
    configure(document)
    lines = source.read_text(encoding="utf-8").splitlines()
    index, first_section = 0, True
    while index < len(lines):
        line = lines[index].rstrip()
        index += 1
        if not line:
            continue
        if line.startswith("|"):
            block = [line]
            while index < len(lines) and lines[index].startswith("|"):
                block.append(lines[index])
                index += 1
            table(document, block)
        elif line.startswith("% "):
            paragraph = document.add_paragraph()
            paragraph.alignment = CENTER
            inline(paragraph, f"**{line[2:]}**")
        elif line.startswith("# "):
            if not first_section:
                document.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            first_section = False
            document.add_heading(line[2:], level=1)
        elif line.startswith("## "):
            document.add_heading(line[3:], level=2)
        elif match := IMAGE.match(line):
            document.add_picture(str(ROOT / match[2]), width=Cm(15))
            document.paragraphs[-1].alignment = CENTER
            caption = document.add_paragraph()
            caption.alignment = CENTER
            inline(caption, match[1])
        elif line.startswith(("Tablo ", "Şekil ")):
            caption = document.add_paragraph()
            caption.alignment = CENTER
            inline(caption, line)
        else:
            paragraph = document.add_paragraph()
            paragraph.alignment = JUSTIFY
            paragraph.paragraph_format.first_line_indent = Cm(1.25)
            inline(paragraph, line)
    document.save(output)


if __name__ == "__main__":
    build()
```

- [ ] **Adım 5: Word dosyasını üret ve sayfa sayfa kontrol et**

Run: `python -B -m experiments.build_paper`
Run (Word kuruluysa PDF'e çevirir):

```powershell
$w = New-Object -ComObject Word.Application; $d = $w.Documents.Open((Resolve-Path teslim\Bildiri.docx).Path); $d.SaveAs([ref](Join-Path (Get-Location) 'experiments\work\Bildiri.pdf'), [ref]17); $d.Close(); $w.Quit()
```

Expected: PDF 10–15 sayfa. Her sayfa okunur: Türkçe karakterler, tablo taşması, şekil boyutu, başlık numaraları, her ana bölümün yeni sayfada başlaması. Word yoksa kullanıcıdan dosyayı açıp aynı listeyle kontrol etmesi istenir.

- [ ] **Adım 6: Eski özeti kaldır**

`teslim/Akademik-Ozet.md` silinir; README'deki bağlantısı Task 12'de güncellenir.

- [ ] **Adım 7: Commit (kullanıcı çalıştırır)**

```cmd
git add teslim experiments/build_paper.py
git commit -m "Makale kaynagi ve Word ciktisi"
```

---

### Task 11: Sunum (Gün 12–13)

**Files:**
- Create: `experiments/faults/build_slides.cjs`
- Modify: `teslim/Python-Kod-Kalitesi-Sunum.pptx` (yeniden üretilir)

**Interfaces:**
- Consumes: `experiments/evidence/faults/results.json`, `auc.png`, `experiments/evidence/suntech-cati-radari/comparison-filtered.png` (demo), Task 10 Adım 1'deki ekip bilgisi
- Produces: 14 slaytlık `teslim/Python-Kod-Kalitesi-Sunum.pptx`

- [ ] **Adım 1: pptxgenjs'i çalışma klasörüne kur**

Run: `npm install --prefix experiments/work/node pptxgenjs@3`
Expected: `experiments/work/node/node_modules/pptxgenjs` oluşur.

- [ ] **Adım 2: Veri güdümlü sunum üreticisini yaz**

`experiments/faults/build_slides.cjs` (renkler mevcut sunumla aynı):

```javascript
const fs = require('node:fs');
const path = require('node:path');
const { createRequire } = require('node:module');

const root = path.join(__dirname, '..', '..');
const load = createRequire(path.join(root, 'experiments', 'work', 'node', 'index.cjs'));
const PptxGenJS = load('pptxgenjs');
const evidence = path.join(root, 'experiments', 'evidence');
const result = JSON.parse(fs.readFileSync(path.join(evidence, 'faults', 'results.json'), 'utf8'));
const team = JSON.parse(fs.readFileSync(path.join(root, 'teslim', 'ekip.json'), 'utf8'));
const C = { ink: '143234', cream: 'F5F6EE', moss: '287255', muted: '4E6562', border: 'C7D4C7' };
const tr = (v) => (Math.round(v * 100) / 100).toString().replace('.', ',');

const deck = new PptxGenJS();
deck.layout = 'LAYOUT_WIDE';
deck.lang = 'tr-TR';
deck.title = 'Python Projelerinde Fonksiyon Düzeyinde Hata Tahmini';

function slide(title, subtitle) {
  const s = deck.addSlide();
  s.background = { color: C.cream };
  s.addText(title, { x: 0.7, y: 0.4, w: 12, h: 0.8, fontFace: 'Arial', fontSize: 30, bold: true, color: C.ink });
  if (subtitle) s.addText(subtitle, { x: 0.7, y: 1.15, w: 12, h: 0.5, fontFace: 'Arial', fontSize: 16, color: C.muted });
  return s;
}

function bullets(title, subtitle, items) {
  slide(title, subtitle).addText(items.map((t) => ({ text: t, options: { bullet: true } })),
    { x: 0.9, y: 1.9, w: 11.5, h: 5, fontFace: 'Arial', fontSize: 20, color: C.ink, valign: 'top', paraSpaceAfter: 10 });
}

function table(title, subtitle, head, rows) {
  const cell = (t, bold) => ({ text: String(t), options: { bold, fontFace: 'Arial', fontSize: 15, color: C.ink, align: 'center' } });
  slide(title, subtitle).addTable([head.map((h) => cell(h, true)), ...rows.map((r) => r.map((v) => cell(v, false)))],
    { x: 0.9, y: 1.9, w: 11.5, border: { type: 'solid', color: C.border, pt: 0.8 }, fill: { color: 'FFFEF8' } });
}

function image(title, subtitle, file) {
  slide(title, subtitle).addImage({ path: file, x: 1.2, y: 1.9, w: 10.9, h: 4.9, sizing: { type: 'contain', w: 10.9, h: 4.9 } });
}

const as1 = result.as1, as2 = result.as2, as3 = result.as3, cm1 = result.cm1;
const best = Object.entries(as2.auc.vs_baseline).sort((a, b) => b[1].median - a[1].median)[0];

bullets('Python Projelerinde Fonksiyon Düzeyinde Hata Tahmini', 'YZM 4313 Yazılım Mühendisliği Uygulamaları', [...team.members, `Danışman: ${team.advisor}`, team.date]);
bullets('Problem', 'Test bütçesi sınırlıyken hangi fonksiyonlara bakmalı?', ['Her fonksiyonu eşit test etmek pahalı', 'Statik metrikler riskli fonksiyonları önceden işaretleyebilir mi?', 'NASA verisiyle çok çalışıldı; Python fonksiyonları için az kanıt var']);
bullets('Araştırma soruları', null, ['AS1 · Aracımızın dallanma puanı radon CC ile ne kadar uyumlu?', 'AS2 · 21 statik metrikle hangi sınıflandırıcı hatalı fonksiyonu en iyi ayırır? Yalnızca LOC tabanını geçer mi?', 'AS3 · Çoğunluk oylamasıyla seçilen metrikler performansı korur mu?']);
bullets('Literatür bağlamı', null, ['McCabe (1976) çevrimsel karmaşıklık, Halstead (1977) yazılım bilimi', 'NASA MDP verileri ve veri kalitesi eleştirileri', 'Topluluk sınıflandırıcılar (Yucalar ve ark., 2020)', 'Çoğunluk oylamalı öznitelik seçimi (Borandağ ve ark.)']);
image('Aracımız: AST\'den rapora', 'Refaktör deneyi: SunTech fonksiyonu 6 → 5, 21 test iki sürümde de geçti', path.join(evidence, 'suntech-cati-radari', 'comparison-filtered.png'));
bullets('Veri: BugsInPy', `${as2.functions} fonksiyon, ${as2.faulty} hatalı`, ['17 gerçek Python projesi, düzeltme commit\'leri', 'Yamanın değiştirdiği satır → onu içeren en içteki fonksiyon hatalı', 'Temiz sınıf: düzeltilen dosyalardaki diğer fonksiyonlar', 'Proje kodu çalıştırılmadı, yalnızca git ile okundu']);
bullets('Öznitelikler', '21 metrik, log(1 + x) dönüşümü', ['Aracımız: dallanma puanı, fiziksel satır aralığı', 'radon: CC, LOC/LLOC/SLOC, yorum, boş satır', 'Halstead: h1, h2, N1, N2, hacim, zorluk, efor, zaman, tahmini hata', 'Bakım yapılabilirlik indeksi']);
bullets('AS1 · Ölçüm uyumu', `Spearman ρ = ${tr(as1.spearman_rho)} (n = ${as1.n})`, [`Puanların %${tr(100 * as1.exact_match_share)} kadarı birebir aynı`, `Farkların %${tr(100 * as1.explained_share)} kadarı with, assert ve else dallarından`, 'Kalan farklar sayım kurallarının belgelenmiş ayrımları']);
bullets('Yöntem', null, ['9 sınıflandırıcı: LR, NB, DT, kNN, RF, Voting, Bagging, AdaBoost, GBM', 'Tabanlar: rastgele ve yalnızca LOC kullanan LR', 'Dosya gruplu 10 katlı çapraz doğrulama', 'AUC, F1, MCC · Friedman ve Holm düzeltmeli Wilcoxon, Cliff\'s δ']);
image('AS2 · AUC dağılımı', `En iyi medyan: ${best[0]} ${tr(best[1].median)} · LOC tabanı ${tr(as2.auc.baseline_median)}`, path.join(evidence, 'faults', 'auc.png'));
table('AS2 · LOC tabanına karşı', `Friedman p = ${tr(as2.auc.friedman.p)}`, ['Model', 'AUC', 'MCC', 'Holm p', 'Cliff\'s δ'],
  Object.entries(as2.auc.vs_baseline).map(([n, t]) => [n, tr(t.median), tr(as2.summary[n].mcc), tr(t.p_holm), tr(t.cliffs_delta)]));
table('AS3 ve NASA CM1', `Seçilen metrikler: ${as3.selected_on_all_data.join(', ')}`, ['Model', 'AUC tüm', 'AUC seçimli', 'AUC CM1'],
  ['LR', 'RF', 'Voting', 'GBM'].map((n) => [n, tr(as2.summary[n].auc), tr(as3.summary[n].auc), tr(cm1.summary[n].auc)]));
bullets('Ek bulgu ve sınırlılıklar', null, ['Pil simülasyonu: mevcut testlerin kaçırdığı 3 değişikliği yeni testler yakaladı', 'Etiket gürültüsü: düzeltme commit\'i ilgisiz değişiklik içerebilir', 'Temiz sınıf yalnızca düzeltilen dosyalardan; metrikler boyutla ilişkili', '17 projeden ekosistem geneline çıkarım yapılamaz']);
bullets('Sonuç ve ekip', null, [...team.conclusions, ...team.roles]);

deck.writeFile({ fileName: path.join(root, 'teslim', 'Python-Kod-Kalitesi-Sunum.pptx') });
```

`teslim/ekip.json` Task 10 Adım 1'deki bilgilerle ve makalenin sonuç maddeleriyle yazılır:

```json
{"members": ["Ad Soyad 1", "Ad Soyad 2", "Ad Soyad 3", "Ad Soyad 4"], "advisor": "Doç. Dr. Emin Borandağ", "date": "Sunum tarihi", "conclusions": ["Makalenin sonuç bölümündeki 2-3 madde"], "roles": ["1. üye: veri madenciliği", "2. üye: metrikler ve AS1", "3. üye: modeller ve istatistik", "4. üye: makale ve sunum"]}
```

Bu dosyadaki değerler kullanıcıdan gelen gerçek adlarla doldurulmadan sunum üretilmez.

- [ ] **Adım 3: Sunumu üret ve slaytları kontrol et**

Run: `node experiments/faults/build_slides.cjs`
Run (PowerPoint kuruluysa slaytları PNG'ye çevirir):

```powershell
$p = New-Object -ComObject PowerPoint.Application; $s = $p.Presentations.Open((Resolve-Path teslim\Python-Kod-Kalitesi-Sunum.pptx).Path, $true, $false, $false); $s.SaveAs((Join-Path (Get-Location) 'experiments\work\slide-render-faults'), 18); $s.Close(); $p.Quit()
```

Expected: 14 PNG. Her slayt okunur: taşan metin, kesik tablo, bozuk Türkçe karakter, okunmayan şekil. Sorunlu slaytta yazı boyutu veya metin kısaltılır.

- [ ] **Adım 4: Commit (kullanıcı çalıştırır)**

```cmd
git add experiments/faults/build_slides.cjs teslim
git commit -m "Hata tahmini sunumu"
```

---

### Task 12: Son doğrulama ve README (Gün 13–14)

**Files:**
- Modify: `README.md`, `docs/superpowers/specs/2026-12-09-python-hata-tahmini-design.md` (durum satırı)

- [ ] **Adım 1: Bütün testler**

Run: `python -B -m pytest -q -p no:cacheprovider`
Expected: Önceki 28 test ve yeni testlerin tamamı geçer.

- [ ] **Adım 2: Sayı denetimi**

Makaledeki ve sunumdaki her sayı `results.json`, `dataset-summary.csv` ve `experiments/study/README.md` ile tek tek karşılaştırılır. Uyuşmayan sayı kaynağından düzeltilir ve ilgili çıktı yeniden üretilir.

- [ ] **Adım 3: README'yi güncelle**

README'nin en üstüne "Araştırma · Python fonksiyonlarında hata tahmini" bölümü eklenir: tek paragraf özet, `experiments/results-faults.md` bağlantısı ve şu tekrar üretim sırası:

```powershell
python -m pip install -e ".[study]"
git clone --depth 1 https://github.com/soarsmu/BugsInPy experiments/work/BugsInPy
python -B -m experiments.faults.mine
python -B -m experiments.faults.features
python -B -m experiments.faults.run
python -B -m experiments.faults.report
python -B -m experiments.build_paper
node experiments/faults/build_slides.cjs
```

"Ders teslimi" bölümündeki `Akademik-Ozet.md` bağlantısı `teslim/Bildiri.docx` ile değiştirilir. Tasarım dokümanının durum satırı "Uygulandı" yapılır.

- [ ] **Adım 4: Bilgi grafiğini güncelle**

Run: `graphify update .`

- [ ] **Adım 5: Commit ve push (kullanıcı çalıştırır)**

```cmd
git add -A
git commit -m "Son dogrulama ve README"
git push
```
