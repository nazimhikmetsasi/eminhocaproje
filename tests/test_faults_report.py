from experiments.faults.report import markdown


def test_markdown_uses_turkish_decimals_and_lists_models():
    result = {
        "as1": {"n": 10, "spearman_rho": 0.912, "exact_match_share": 0.5, "explained_share": 0.8,
                "nonzero_differences": 5, "nonzero_explained": 4},
        "as2": {"functions": 10, "faulty": 2, "loc_baseline": {"auc": 0.61, "f1": 0.2, "mcc": 0.1},
                "auc": {"friedman": {"statistic": 3.0, "p": 0.04},
                        "vs_baseline": {"RF": {"median": 0.74, "p_holm": 0.0001, "cliffs_delta": 0.6}}},
                "summary": {"Rastgele": {"auc": 0.5, "f1": 0.1, "mcc": 0.0},
                            "RF": {"auc": 0.74, "f1": 0.3, "mcc": 0.2}}},
        "as3": {"selected_on_all_data": ["sloc", "volume"], "summary": {"RF": {"auc": 0.73, "f1": 0.3, "mcc": 0.2}}},
        "cm1": {"rows": 498, "faulty": 49, "summary": {"RF": {"auc": 0.7, "f1": 0.3, "mcc": 0.2}}},
    }
    summary = [{"project": "black", "bugs": "23", "bugs_with_faulty": "22", "files": "30",
                "functions": "900", "faulty": "40", "issues": "1"}]
    text = markdown(result, summary)
    assert "0,91" in text and "| RF | 0,74 |" in text and "black" in text and "sloc, volume" in text
    assert "0,912" in text and "5 farkın 4 tanesi (%80,00)" in text
    assert "| Rastgele | 0,50 | 0,10 | 0,00 | – | – |" in text and "Friedman p = 0,040" in text
    assert "< 0,001" in text and "0,040" in text
