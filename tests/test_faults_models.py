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


def test_select_sees_only_training_rows_and_groups_never_straddle():
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedGroupKFold
    from experiments.faults.models import SEED

    rng = np.random.default_rng(0)
    n = 60
    X = rng.normal(size=(n, 3))
    X[:, 0] = np.arange(n)  # column 0 doubles as a row id so select can tell which rows it got
    y = (np.arange(n) % 3 == 0).astype(int)  # 20 positives
    groups = np.arange(n) // 5  # 12 groups
    seen = []

    def select(X_train, y_train):
        seen.append(X_train[:, 0].astype(int))
        return [0, 1, 2]

    evaluate(X, y, groups, models={"LR": LogisticRegression()}, select=select)

    assert len(seen) == 10
    for train_ids in seen:
        test_ids = np.setdiff1d(np.arange(n), train_ids)
        assert len(train_ids) < n and len(test_ids) > 0
        assert not set(groups[train_ids]) & set(groups[test_ids])
    expected = [len(t) for t, _ in StratifiedGroupKFold(10, shuffle=True, random_state=SEED).split(X, y, groups)]
    assert [len(s) for s in seen] == expected
