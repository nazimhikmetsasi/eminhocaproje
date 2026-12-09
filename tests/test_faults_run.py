from experiments.faults.features import FEATURES
from experiments.faults.run import unique_versions


def row(name, faulty, **over):
    base = {"project": "p", "path": "a.py", "qualified_name": name, "faulty": faulty}
    base.update({n: "1" for n in FEATURES})
    return base | over


def test_unique_versions_merges_identical_copies_and_keeps_order():
    rows = [row("f", "0"), row("g", "0"), row("f", "1"), row("f", "0", **{FEATURES[0]: "2"})]
    out = unique_versions(rows)
    assert [(r["qualified_name"], r["faulty"], r[FEATURES[0]]) for r in out] == [
        ("f", "1", "1"), ("g", "0", "1"), ("f", "0", "2")]
