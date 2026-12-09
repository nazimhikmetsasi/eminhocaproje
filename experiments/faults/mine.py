"""Build the function-level fault dataset from BugsInPy without running project code."""

import argparse
import csv
import io
import shutil
import subprocess
import sys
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
    scanned = {f.path for f in scan.functions} | {i.path for i in scan.issues}
    issues += [issue(bug, "path_not_scanned", p) for p in sorted(changed) if p not in scanned]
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
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.stderr.reconfigure(errors="backslashreplace")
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
        except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as error:
            bug_rows, bug_issues = [], [issue(bug, "git_error")]
            print(f"{bug.project} {bug.bug_id}: git_error: {error}", flush=True)
        rows += bug_rows
        issues += bug_issues
        faulty = sum(r["faulty"] for r in bug_rows)
        print(f"{bug.project} {bug.bug_id}: {len(bug_rows)} fonksiyon, {faulty} hatalı", flush=True)
    write_csv(args.out / "functions.csv", FIELDS, rows)
    write_csv(args.out / "issues.csv", ISSUE_FIELDS, issues)
    write_csv(args.out / "dataset-summary.csv", SUMMARY_FIELDS, summarize(bugs, rows, issues))


if __name__ == "__main__":
    main()
