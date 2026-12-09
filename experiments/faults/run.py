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


def unique_versions(rows: list[dict]) -> list[dict]:
    """One row per function version: identical code copied into several bugs'
    snapshots counts once, and is faulty if it was faulty in any of them."""
    merged: dict[tuple, dict] = {}
    for row in rows:
        key = (row["project"], row["path"], row["qualified_name"], *(row[n] for n in FEATURES))
        if key in merged:
            merged[key]["faulty"] = str(max(int(merged[key]["faulty"]), int(row["faulty"])))
        else:
            merged[key] = dict(row)
    return list(merged.values())


def main() -> None:
    filtered = [r for r in read_csv(DESTINATION / "features.csv") if not r["feature_error"] and r["radon_cc"]]
    rows = unique_versions(filtered)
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
            "rows_before_dedup": len(filtered), "unique_versions": len(rows),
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
    atomically_write(DESTINATION / "results.json", json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    print(json.dumps(result["as2"]["summary"], indent=1))


if __name__ == "__main__":
    main()
