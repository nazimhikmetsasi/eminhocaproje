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


def test_changed_file_in_ignored_dir_is_reported(tmp_path):
    repo = tmp_path / "repo"
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    old = "def f(x):\n    return x\n"
    buggy = commit(repo, {"pkg/mod.py": old, "build/gen.py": old})
    fixed = commit(repo, {"pkg/mod.py": old.replace("x\n", "x + 1\n"), "build/gen.py": old.replace("x\n", "x + 1\n")})
    rows, issues = mine_bug(Bug("demo", 1, "", buggy, fixed), repo, tmp_path / "snap")
    assert [(i["kind"], i["path"]) for i in issues] == [("path_not_scanned", "build/gen.py")]
    assert {r["path"] for r in rows} == {"pkg/mod.py"}
