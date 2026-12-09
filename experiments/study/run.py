"""Measure three review strategies against the same single-change test runs."""

import argparse
import json
import os
import platform
import subprocess
import sys
import tempfile
from collections import Counter
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from experiments.run import CASES, ROOT, WORK, Case, run
from experiments.study.evaluate import budget
from experiments.study.mutations import sites
from kodkalitesi.priority import priorities, write_priority
from kodkalitesi.report import atomically_write, write_scan
from kodkalitesi.scan import scan_path

METRICS = ("line_span", "branch_score", "missing_branches")
DESTINATION = ROOT / "experiments" / "evidence" / "study"


def record(path: Path, data: object) -> None:
    atomically_write(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def test_run(
    case: Case, test_root: Path, env: dict, xml: Path, prefix: tuple[str, ...] = ()
) -> dict:
    xml.unlink(missing_ok=True)
    args = [
        sys.executable,
        "-B",
        "-m",
        *prefix,
        "pytest",
        "-q",
        "--rootdir",
        ".",
        "-p",
        "no:cacheprovider",
        case.test_path,
        "--junitxml",
        str(xml),
    ]
    try:
        result = subprocess.run(
            args,
            cwd=test_root,
            env=env,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            timeout=30,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {"status": "timeout"}
    if result.returncode not in (0, 1) or not xml.is_file():
        return {
            "status": "invalid",
            "exit_code": result.returncode,
            "detail": (result.stdout + result.stderr)[-1200:],
        }
    cases = ElementTree.parse(xml).findall(".//testcase")
    ids = sorted(f"{item.get('classname')}::{item.get('name')}" for item in cases)
    failures = [
        f"{item.get('classname')}::{item.get('name')}"
        for item in cases
        if item.find("failure") is not None or item.find("error") is not None
    ]
    skipped = [item for item in cases if item.find("skipped") is not None]
    if not ids or skipped or bool(failures) != bool(result.returncode):
        return {"status": "invalid", "exit_code": result.returncode}
    return {
        "status": "killed" if failures else "survived",
        "ids": ids,
        "failing_tests": failures,
    }


def analyze_case(case: Case, repo: Path, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as directory:
        temp = Path(directory)
        archive = temp / "source.zip"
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
        with ZipFile(archive) as zipped:
            zipped.extractall(temp / "source")
        test_root = temp / "source" / case.test_directory
        source = temp / "source" / case.scan_root
        scope = source / ("hesap" if case == CASES[0] else "segment.py")
        base = scope if scope.is_dir() else scope.parent
        files = sorted(scope.rglob("*.py")) if scope.is_dir() else [scope]
        env = dict(
            os.environ,
            PYTHONPATH=str(test_root / case.test_pythonpath),
            PYTHONDONTWRITEBYTECODE="1",
            PYTHONUTF8="1",
            PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
            COVERAGE_FILE=str(temp / ".coverage"),
        )
        measurement_root = base.relative_to(test_root).as_posix()
        baseline = test_run(
            case,
            test_root,
            env,
            temp / "tests.xml",
            ("coverage", "run", "--branch", f"--source={measurement_root}", "-m"),
        )
        if baseline["status"] != "survived":
            raise ValueError(f"Başlangıç testleri başarısız: {baseline}")
        coverage_file = out / "coverage.json"
        run(
            [
                sys.executable,
                "-m",
                "coverage",
                "json",
                "--data-file",
                temp / ".coverage",
                "-o",
                coverage_file,
                *[p.relative_to(test_root) for p in files],
            ],
            test_root,
        )
        scan = scan_path(scope)
        if scan.issues:
            raise ValueError(f"Başlangıç taraması eksik: {scan.issues}")
        write_scan(scan, out)
        inputs = priorities(
            scan.functions,
            json.loads(coverage_file.read_text(encoding="utf-8")),
            measurement_root,
        )
        write_priority(inputs, out)
        trials = []
        for path in files:
            original = path.read_bytes()
            source_text = original.decode("utf-8")
            selected = sites(
                source_text, path.relative_to(base).as_posix(), scan.functions
            )
            for site in selected:
                try:
                    path.write_bytes(site.mutate(source_text).encode("utf-8"))
                    outcome = test_run(case, test_root, env, temp / "tests.xml")
                finally:
                    path.write_bytes(original)
                ids = outcome.pop("ids", None)
                if ids is not None and ids != baseline["ids"]:
                    outcome["status"] = "invalid"
                trials.append(dict(asdict(site), **outcome))
            if selected:
                print(f"{case.name} {path.name}: {len(selected)}", flush=True)
        control = test_run(case, test_root, env, temp / "tests.xml")
        if control != baseline:
            raise ValueError("Son kontrol ve ilk temiz test koşumu farklı.")
    functions = []
    for row in inputs:
        counts = Counter(
            t["status"]
            for t in trials
            if t["path"] == row["path"] and t["qualified_name"] == row["qualified_name"]
        )
        functions.append(
            dict(
                row,
                selected_sites=counts.total(),
                killed=counts["killed"],
                survived=counts["survived"],
                timeout=counts["timeout"],
                invalid=counts["invalid"],
            )
        )
    eligible = [
        row
        for row in functions
        if row["missing_branches"] is not None and row["killed"] + row["survived"]
    ]
    evaluation = [
        budget(eligible, metric, fraction)
        for fraction in (0.1, 0.2, 0.3)
        for metric in METRICS
    ]
    data = {
        "project": case.name,
        "commit": case.commit,
        "scan_root": scope.relative_to(temp / "source").as_posix(),
        "coverage_prefix": measurement_root,
        "python": platform.python_version(),
        "pytest": version("pytest"),
        "coverage": version("coverage"),
        "control_tests": baseline["ids"],
        "final_control_passed": True,
        "functions": functions,
        "trials": trials,
        "evaluation": evaluation,
        "eligible_functions": len(eligible),
    }
    record(out / "study.json", data)
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--suntech", type=Path, default=ROOT.parent / "projeler" / CASES[0].name
    )
    parser.add_argument(
        "--dijital-asistan", type=Path, default=ROOT.parent / "projeler" / CASES[1].name
    )
    parser.add_argument("--out", type=Path, default=DESTINATION)
    args = parser.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    for case, repo in zip(CASES, (args.suntech, args.dijital_asistan)):
        analyze_case(case, repo.resolve(), args.out.resolve() / case.name)


if __name__ == "__main__":
    main()
