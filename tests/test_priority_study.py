import json

import pytest

from kodkalitesi.metrics import analyze_source


def test_priority_zero_unknown_and_exact_paths():
    from kodkalitesi.priority import priorities

    f = analyze_source("def karar(): return 1", "a.py")[0]
    coverage = {
        "meta": {"branch_coverage": True},
        "files": {
            "src/a.py": {
                "functions": {
                    "karar": {
                        "start_line": 1,
                        "summary": {"num_branches": 0, "missing_branches": 0},
                    },
                }
            }
        },
    }
    assert priorities([f], coverage, "src")[0]["missing_branches"] == 0
    assert priorities([f], coverage, "wrong")[0]["missing_branches"] is None
    coverage["meta"]["branch_coverage"] = False
    with pytest.raises(ValueError):
        priorities([f], coverage, "src")


def test_sites_preserve_unicode_and_choose_only_single_operators():
    from experiments.study.mutations import sites

    source = "def ölç(x):\n    return 'ş' == x or 0 < x < 3\n"
    found = sites(source, "a.py", analyze_source(source, "a.py"))
    assert len(found) == 1
    assert found[0].mutate(source) == source.replace("==", "!=")


def test_budget_ties_and_random_baseline():
    from experiments.study.evaluate import budget

    rows = [
        {
            "path": "a.py",
            "qualified_name": name,
            "branch_score": score,
            "survived": s,
            "killed": 1,
        }
        for name, score, s in [("a", 5, 2), ("b", 5, 0), ("c", 2, 1), ("d", 1, 0)]
    ]
    result = budget(rows, "branch_score", 0.2)
    assert (result["k"], result["survived"], result["valid"]) == (1, 2, 3)
    assert result["tie_expected"] == 1
    assert result["random_expected"] == 0.75


def test_prioritize_cli_keeps_unmatched_separate(tmp_path):
    from kodkalitesi.__main__ import main

    source = tmp_path / "source.py"
    source.write_text("def empty(): pass\ndef missing(): pass\n", encoding="utf-8")
    output = tmp_path / "reports"
    assert main(["scan", str(source), "--out", str(output)]) == 0
    coverage = tmp_path / "coverage.json"
    coverage.write_text(
        json.dumps(
            {
                "meta": {"branch_coverage": True},
                "files": {
                    "source.py": {
                        "functions": {
                            "empty": {
                                "start_line": 1,
                                "summary": {"num_branches": 0, "missing_branches": 0},
                            }
                        }
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    args = [
        "prioritize",
        str(output / "scan.json"),
        str(coverage),
        "--out",
        str(output),
    ]
    assert main(args) == 2
    rows = json.loads((output / "priority.json").read_bytes())
    assert [(r["qualified_name"], r["missing_branches"]) for r in rows] == [
        ("empty", 0),
        ("missing", None),
    ]
    assert "Ölçülemedi" in (output / "priority.html").read_text(encoding="utf-8")
    coverage.write_text("[]", encoding="utf-8")
    assert main(args) == 1


def test_budget_without_survivors_is_undefined_recall():
    from experiments.study.evaluate import budget

    r = budget(
        [
            {
                "path": "f.py",
                "qualified_name": "f",
                "line_span": 4,
                "survived": 0,
                "killed": 2,
            }
        ],
        "line_span",
        0.1,
    )
    assert r["recall"] is None and r["survived"] == r["random_expected"] == 0
