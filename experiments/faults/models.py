"""Classifiers, grouped cross-validation and the statistical comparison (AS2)."""

import csv
from pathlib import Path

import numpy as np
from scipy.stats import friedmanchisquare, wilcoxon
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import (
    AdaBoostClassifier, BaggingClassifier, GradientBoostingClassifier,
    RandomForestClassifier, VotingClassifier,
)
from sklearn.feature_selection import f_classif, mutual_info_classif
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, matthews_corrcoef, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

SEED = 0
METRICS = ("auc", "f1", "mcc")


def logistic():
    return make_pipeline(
        StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced")
    )


def classifiers() -> dict:
    rf = RandomForestClassifier(
        n_estimators=300, class_weight="balanced", random_state=SEED, n_jobs=-1
    )
    return {
        "Rastgele": DummyClassifier(strategy="stratified", random_state=SEED),
        "LR": logistic(),
        "NB": GaussianNB(),
        "DT": DecisionTreeClassifier(class_weight="balanced", min_samples_leaf=5, random_state=SEED),
        "kNN": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=15)),
        "RF": rf,
        "Voting": VotingClassifier(
            [("lr", logistic()), ("nb", GaussianNB()), ("rf", rf)], voting="soft"
        ),
        "Bagging": BaggingClassifier(
            DecisionTreeClassifier(min_samples_leaf=5, random_state=SEED),
            n_estimators=100, random_state=SEED, n_jobs=-1,
        ),
        "AdaBoost": AdaBoostClassifier(n_estimators=200, random_state=SEED),
        "GBM": GradientBoostingClassifier(random_state=SEED),
    }


def evaluate(X, y, groups=None, models=None, select=None, folds: int = 10) -> list[dict]:
    if groups is None:
        splitter = StratifiedKFold(folds, shuffle=True, random_state=SEED)
    else:
        splitter = StratifiedGroupKFold(folds, shuffle=True, random_state=SEED)
    models = models or classifiers()
    results = []
    for fold, (train, test) in enumerate(splitter.split(X, y, groups)):
        if len(set(y[test])) < 2:
            raise ValueError(f"Katman {fold} tek sınıf içeriyor; katman sayısını düşür.")
        columns = select(X[train], y[train]) if select else list(range(X.shape[1]))
        for name, model in models.items():
            fitted = clone(model).fit(X[train][:, columns], y[train])
            proba = fitted.predict_proba(X[test][:, columns])[:, 1]
            predicted = fitted.predict(X[test][:, columns])
            results.append({
                "fold": fold, "model": name,
                "auc": float(roc_auc_score(y[test], proba)),
                "f1": float(f1_score(y[test], predicted, zero_division=0)),
                "mcc": float(matthews_corrcoef(y[test], predicted)),
            })
    return results


def scores(results: list[dict], metric: str) -> dict[str, list[float]]:
    by_model: dict[str, list[float]] = {}
    for row in sorted(results, key=lambda r: r["fold"]):
        by_model.setdefault(row["model"], []).append(row[metric])
    return by_model


def summarize(results: list[dict]) -> dict[str, dict[str, float]]:
    return {
        model: {m: float(np.median(scores(results, m)[model])) for m in METRICS}
        for model in scores(results, "auc")
    }


def holm(p_values: dict[str, float]) -> dict[str, float]:
    ordered = sorted(p_values.items(), key=lambda item: item[1])
    adjusted, running = {}, 0.0
    for rank, (name, p) in enumerate(ordered):
        running = max(running, min(1.0, (len(ordered) - rank) * p))
        adjusted[name] = running
    return adjusted


def cliffs_delta(a, b) -> float:
    greater = sum(x > y for x in a for y in b)
    less = sum(x < y for x in a for y in b)
    return (greater - less) / (len(a) * len(b))


def compare(results: list[dict], baseline: list[float], metric: str) -> dict:
    tested = {n: s for n, s in scores(results, metric).items() if n != "Rastgele"}
    statistic, p_value = friedmanchisquare(*tested.values())
    raw = {n: float(wilcoxon(s, baseline).pvalue) for n, s in tested.items()}
    adjusted = holm(raw)
    return {
        "friedman": {"statistic": float(statistic), "p": float(p_value)},
        "baseline_median": float(np.median(baseline)),
        "vs_baseline": {
            n: {"median": float(np.median(s)), "p_holm": adjusted[n],
                "cliffs_delta": cliffs_delta(s, baseline)}
            for n, s in tested.items()
        },
    }


def majority_vote(X, y, keep: int | None = None) -> list[int]:
    """Borandağ et al. (2019): keep columns chosen by at least two of three filters."""
    keep = keep or (X.shape[1] + 1) // 2
    forest = RandomForestClassifier(n_estimators=200, random_state=SEED, n_jobs=-1).fit(X, y)
    rankings = (
        np.nan_to_num(f_classif(X, y)[0]),
        mutual_info_classif(X, y, random_state=SEED),
        forest.feature_importances_,
    )
    votes = np.zeros(X.shape[1], dtype=int)
    for ranking in rankings:
        votes[np.argsort(-ranking, kind="stable")[:keep]] += 1
    return [i for i in range(X.shape[1]) if votes[i] >= 2]


def load_cm1(path: Path) -> tuple[np.ndarray, np.ndarray, list[str]]:
    with Path(path).open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    names = [name for name in rows[0] if name != "defects"]
    X = np.array([[float(row[name]) for name in names] for row in rows])
    y = np.array([row["defects"].strip().lower() in ("true", "yes", "1") for row in rows], dtype=int)
    return X, y, names
