import pytest

from experiments.faults.agreement import agreement


def row(ours, radon, **constructs):
    values = {"with": 0, "assert": 0, "loop_else": 0, "try_else": 0, **constructs}
    return {"branch_score": str(ours), "radon_cc": str(radon), **{k: str(v) for k, v in values.items()}}


def test_agreement_explains_differences_by_constructs():
    rows = [
        row(1, 2, **{"with": 1}),  # `with` Python anahtar kelimesi olduğu için sözlükle verilir
        row(3, 3),
        row(2, 4, **{"assert": 1}),
        {"branch_score": "5", "radon_cc": ""},
    ]
    result = agreement(rows)
    assert result["n"] == 3
    assert result["spearman_rho"] == pytest.approx(0.5)
    assert result["exact_match_share"] == pytest.approx(1 / 3)
    assert result["explained_share"] == pytest.approx(2 / 3)
    assert result["nonzero_differences"] == 2
    assert result["nonzero_explained"] == 1
    assert result["differences"] == {"0": 1, "1": 1, "2": 1}
