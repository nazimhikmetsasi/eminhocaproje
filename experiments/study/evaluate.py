"""Evaluate fixed review budgets and the expected effect of tied scores."""

from math import ceil


def budget(rows: list[dict], metric: str, fraction: float) -> dict:
    if not rows or not 0 < fraction <= 1:
        raise ValueError(
            "En az bir uygun fonksiyon ve (0, 1] aralığında bütçe gerekir."
        )
    ordered = sorted(
        rows, key=lambda row: (-row[metric], row["path"], row["qualified_name"])
    )
    k = ceil(len(rows) * fraction)
    selected = ordered[:k]
    cutoff = selected[-1][metric]
    above = [row for row in ordered if row[metric] > cutoff]
    tied = [row for row in ordered if row[metric] == cutoff]
    total = sum(row["survived"] for row in rows)
    captured = sum(row["survived"] for row in selected)
    return {
        "metric": metric,
        "fraction": fraction,
        "k": k,
        "survived": captured,
        "valid": sum(row["survived"] + row["killed"] for row in selected),
        "recall": captured / total if total else None,
        "random_expected": k * total / len(rows),
        "tie_expected": sum(row["survived"] for row in above)
        + (k - len(above)) * sum(row["survived"] for row in tied) / len(tied),
        "selected": [f"{row['path']}::{row['qualified_name']}" for row in selected],
    }
