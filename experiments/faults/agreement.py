"""AS1: how closely this tool's branch score follows radon's cyclomatic complexity."""

from collections import Counter

from scipy.stats import spearmanr

from experiments.faults.features import CONSTRUCTS


def agreement(rows: list[dict]) -> dict:
    usable = [r for r in rows if r.get("radon_cc") not in ("", None)]
    ours = [int(r["branch_score"]) for r in usable]
    theirs = [int(float(r["radon_cc"])) for r in usable]
    rho, p_value = spearmanr(ours, theirs)
    differences = [t - o for o, t in zip(ours, theirs)]
    explained = [
        d == sum(int(r[name]) for name in CONSTRUCTS) for d, r in zip(differences, usable)
    ]
    return {
        "n": len(usable),
        "spearman_rho": float(rho),
        "p_value": float(p_value),
        "exact_match_share": sum(d == 0 for d in differences) / len(differences),
        "explained_share": sum(explained) / len(explained),
        "nonzero_differences": sum(d != 0 for d in differences),
        "nonzero_explained": sum(e and d != 0 for e, d in zip(explained, differences)),
        "differences": {str(k): v for k, v in sorted(Counter(differences).items())},
    }
