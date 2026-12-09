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
