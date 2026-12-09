import stat
import tokenize
from pathlib import Path

from kodkalitesi.metrics import analyze_source
from kodkalitesi.models import FunctionMetric, ScanIssue, ScanResult

IGNORED_DIRS = frozenset(
    {
        ".git",
        ".venv",
        "venv",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        "node_modules",
        "build",
        "dist",
    }
)


def is_link(path: Path) -> bool:
    return path.is_symlink() or path.is_junction()


def scan_path(path: Path) -> ScanResult:
    path = Path(path)
    if is_link(path):
        raise ValueError("Bir kaynak dosyası veya gerçek bir klasör seçin.")
    if not path.exists():
        raise ValueError("Kaynak yolu bulunamadı.")
    if not path.is_dir() and not (path.is_file() and path.suffix.lower() == ".py"):
        raise ValueError("Bir .py dosyası veya kaynak klasörü seçin.")

    functions: list[FunctionMetric] = []
    issues: list[ScanIssue] = []
    scanned_files = 0
    failed_files = 0
    excluded_files = 0
    root = path if path.is_dir() else path.parent
    pending = [(path, False)]

    while pending:
        entry, excluded = pending.pop()
        name = entry.relative_to(root).as_posix()
        try:
            if is_link(entry):
                if entry.suffix.lower() == ".py":
                    excluded_files += 1
                continue
            file_mode = entry.stat().st_mode
        except OSError as error:
            if not excluded:
                is_python_file = entry.suffix.lower() == ".py" and entry != root
                failed_files += int(is_python_file)
                issues.append(
                    ScanIssue(
                        name, type(error).__name__, is_directory=not is_python_file
                    )
                )
            continue
        if stat.S_ISDIR(file_mode):
            ignored = excluded or (entry != path and entry.name in IGNORED_DIRS)
            try:
                pending.extend((child, ignored) for child in entry.iterdir())
            except OSError as error:
                if not ignored:
                    issues.append(
                        ScanIssue(name, type(error).__name__, is_directory=True)
                    )
            continue
        if not stat.S_ISREG(file_mode) or entry.suffix.lower() != ".py":
            continue
        if excluded:
            excluded_files += 1
            continue
        try:
            with tokenize.open(entry) as source:
                functions.extend(analyze_source(source.read(), name))
        except (
            OSError,
            SyntaxError,
            UnicodeError,
            RecursionError,
            LookupError,
        ) as error:
            failed_files += 1
            issues.append(
                ScanIssue(name, type(error).__name__, getattr(error, "lineno", None))
            )
        else:
            scanned_files += 1

    functions.sort(
        key=lambda item: (
            -item.branch_score,
            -item.line_span,
            item.path,
            item.qualified_name,
            item.start_line,
        )
    )
    issues.sort(key=lambda issue: (issue.path, issue.kind, issue.line or 0))
    return ScanResult(functions, issues, scanned_files, failed_files, excluded_files)
