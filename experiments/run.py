"""Repeat the two version-pinned experiments from the project root."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from difflib import unified_diff
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "experiments" / "evidence"
WORK = ROOT / "experiments" / "work"


@dataclass(frozen=True)
class Case:
    name: str
    commit: str
    tracked_paths: tuple[str, ...]
    test_directory: str
    test_path: str
    test_pythonpath: str
    scan_root: str
    module: str
    function: str


CASES = (
    Case(
        "suntech-cati-radari",
        "00400ed0f031f5bd71a44634a06bc65a52c914ca",
        ("backend/app", "backend/tests/domain"),
        "backend",
        "tests/domain",
        ".",
        "backend/app/domain",
        "hesap/skor.py",
        "uygunluk_skoru_hesapla",
    ),
    Case(
        "dijitalAsistan",
        "e7ceec0b803871e7670abf2f2d568c5a3acc1d76",
        (
            "packages/turkish_rag/src",
            "packages/turkish_rag/tests/test_segment.py",
            "packages/turkish_rag/tests/data",
        ),
        "packages/turkish_rag",
        "tests/test_segment.py",
        "src",
        "packages/turkish_rag/src/turkish_rag",
        "segment.py",
        "SentenceSplitter._boundaries",
    ),
)


def run(
    args: list[str | Path], cwd: Path = ROOT, pythonpath: Path | None = None
) -> str:
    env = dict(os.environ, PYTHONUTF8="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
    if pythonpath is not None:
        env["PYTHONPATH"] = str(pythonpath)
    process = subprocess.run(
        args,
        cwd=cwd,
        env=env,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    if process.returncode:
        raise RuntimeError(
            f"Komut başarısız ({process.returncode}): {args[0]}\n{process.stdout}"
        )
    return process.stdout


def replace_once(source: str, old: str, new: str) -> str:
    if source.count(old) != 1:
        raise ValueError("Beklenen başlangıç kodu tam olarak bir kez bulunmalı.")
    return source.replace(old, new, 1)


def refactor(case: Case, directory: Path, evidence: Path) -> None:
    path = directory / case.scan_root / case.module
    original = path.read_text(encoding="utf-8")
    if case.name == "suntech-cati-radari":
        result = replace_once(
            original,
            "    # 5. Mevcut GES durumu bileşeni (%10)\n"
            "    ges_norm = 0.0 if mevcut_ges else 1.0\n\n",
            "",
        )
        result = replace_once(
            result,
            "        + 10.0 * ges_norm",
            "        + 10.0  # Mevcut GES ilk kontrolde elenir.",
        )
    else:
        result = replace_once(
            original,
            "                run_end = index\n"
            "                while run_end < length and text[run_end] in _NEWLINES:\n"
            "                    run_end += 1",
            "                run_end = _skip_run(text, index, _NEWLINES)",
        )
        result = replace_once(
            result,
            "                run_end = index\n"
            "                while run_end < length and text[run_end] in _TERMINATORS:\n"
            "                    run_end += 1\n"
            "                closed = run_end\n"
            "                while closed < length and text[closed] in _CLOSERS:\n"
            "                    closed += 1",
            "                run_end = _skip_run(text, index, _TERMINATORS)\n"
            "                closed = _skip_run(text, run_end, _CLOSERS)",
        )
        result = replace_once(
            result,
            "\ndef _normalize_abbreviation(",
            "\ndef _skip_run(text: str, start: int, characters: str) -> int:\n"
            '    """Return the end of consecutive characters from the given group."""\n'
            "    while start < len(text) and text[start] in characters:\n"
            "        start += 1\n"
            "    return start\n\n\ndef _normalize_abbreviation(",
        )
    path.write_text(result, encoding="utf-8", newline="\n")
    relative = f"{case.scan_root}/{case.module}"
    patch = unified_diff(
        original.splitlines(keepends=True),
        result.splitlines(keepends=True),
        fromfile=f"a/{relative}",
        tofile=f"b/{relative}",
    )
    (evidence / "refactor.patch").write_text(
        "".join(patch), encoding="utf-8", newline="\n"
    )


def run_tests(
    case: Case, directory: Path, output: Path, report: Path
) -> dict[str, int]:
    test_root = directory / case.test_directory
    command = [
        sys.executable,
        "-B",
        "-m",
        "pytest",
        "-q",
        "--rootdir",
        ".",
        "-p",
        "no:cacheprovider",
        case.test_path,
        "--junitxml",
        report,
    ]
    log = run(command, test_root, pythonpath=test_root / case.test_pythonpath)
    suite = ElementTree.parse(report).getroot().find("testsuite")
    if suite is None:
        raise ValueError("Pytest test özeti bulunamadı.")
    counts = {
        key: int(suite.attrib[key])
        for key in ("tests", "failures", "errors", "skipped")
    }
    counts["passed"] = (
        counts["tests"] - counts["failures"] - counts["errors"] - counts["skipped"]
    )
    if counts["passed"] == 0:
        raise ValueError("En az bir test geçmelidir.")
    output.write_text(
        log.replace(str(report), "pytest.xml"), encoding="utf-8", newline="\n"
    )
    return counts


def execute_case(case: Case, repo: Path) -> dict:
    evidence = EVIDENCE / case.name
    evidence.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f"{case.name}-", dir=WORK) as temporary:
        workspace = Path(temporary)
        archive = workspace / "source.zip"
        run(
            [
                "git",
                "-C",
                repo,
                "archive",
                "--format=zip",
                "--output",
                archive,
                case.commit,
                *case.tracked_paths,
            ]
        )
        before_dir, after_dir = workspace / "once", workspace / "sonra"
        with ZipFile(archive) as source:
            source.extractall(before_dir)
            source.extractall(after_dir)
        if not (before_dir / case.scan_root / case.module).is_file():
            raise ValueError(
                f"Deney kaynağı arşivde bulunamadı: {case.scan_root}/{case.module}"
            )
        test_before = run_tests(
            case, before_dir, evidence / "test-once.txt", workspace / "once.xml"
        )
        analyzer = [sys.executable, "-B", "-m", "kodkalitesi"]
        run(
            [*analyzer, "scan", before_dir / case.scan_root, "--out", evidence / "once"]
        )
        refactor(case, after_dir, evidence)
        test_after = run_tests(
            case, after_dir, evidence / "test-sonra.txt", workspace / "sonra.xml"
        )
        run(
            [*analyzer, "scan", after_dir / case.scan_root, "--out", evidence / "sonra"]
        )
        run(
            [
                *analyzer,
                "compare",
                evidence / "once" / "scan.json",
                evidence / "sonra" / "scan.json",
                "--out",
                evidence / "fark",
            ]
        )

    before = json.loads((evidence / "once" / "scan.json").read_text(encoding="utf-8"))
    after = json.loads((evidence / "sonra" / "scan.json").read_text(encoding="utf-8"))
    comparison = json.loads(
        (evidence / "fark" / "comparison.json").read_text(encoding="utf-8")
    )
    module_before = [
        item for item in before["functions"] if item["path"] == case.module
    ]
    module_after = [item for item in after["functions"] if item["path"] == case.module]
    selected = next(
        item
        for item in comparison["changes"]
        if item["path"] == case.module
        and item["qualified_name"] == case.function
        and item["status"] == "matched"
    )
    return {
        "project": case.name,
        "commit": case.commit,
        "python_version": before["python_version"],
        "test_path": case.test_path,
        "scan_root": case.scan_root,
        "test_before": test_before,
        "test_after": test_after,
        "scan_before": before["summary"],
        "scan_after": after["summary"],
        "selected": selected,
        "module_max_before": max(item["branch_score"] for item in module_before),
        "module_max_after": max(item["branch_score"] for item in module_after),
        "module_sum_before": sum(item["branch_score"] for item in module_before),
        "module_sum_after": sum(item["branch_score"] for item in module_after),
        "added_in_module": [
            item["after"]
            for item in comparison["changes"]
            if item["path"] == case.module and item["status"] == "added"
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--suntech", type=Path, default=ROOT.parent / "projeler" / CASES[0].name
    )
    parser.add_argument(
        "--dijital-asistan", type=Path, default=ROOT.parent / "projeler" / CASES[1].name
    )
    args = parser.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    results = [
        execute_case(case, repo.resolve())
        for case, repo in zip(CASES, (args.suntech, args.dijital_asistan))
    ]
    (EVIDENCE / "results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    for result in results:
        row = result["selected"]
        print(
            f"{result['project']}: {row['before']['branch_score']} -> {row['after']['branch_score']}, "
            f"test {result['test_before']['passed']} -> {result['test_after']['passed']}"
        )


if __name__ == "__main__":
    main()
