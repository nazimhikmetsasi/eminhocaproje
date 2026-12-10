"""Tables and figures for the paper and the slides."""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from experiments.faults.mine import DESTINATION, read_csv
from experiments.run import ROOT
from kodkalitesi.report import atomically_write

OUTPUT = ROOT / "experiments" / "results-faults.md"


def num(value: float) -> str:
    return f"{value:.2f}".replace(".", ",")


def pval(value: float) -> str:
    return "< 0,001" if value < 0.001 else f"{value:.3f}".replace(".", ",")


def eq(value: float) -> str:
    text = pval(value)
    return f"< {text[2:]}" if text.startswith("<") else f"= {text}"


def nonzero_clause(as1: dict) -> str:
    nz, ex = as1.get("nonzero_differences"), as1.get("nonzero_explained")
    if nz is None or ex is None:
        return "."
    share = num(100 * ex / nz) if nz else num(0)
    return (f"; sıfırdan farklı {nz} farkın {ex} tanesi (%{share}) bu yapılarla açıklanıyor.")


def markdown(result: dict, summary: list[dict]) -> str:
    as1, as2, as3, cm1 = result["as1"], result["as2"], result["as3"], result["cm1"]
    lines = ["# Hata tahmini sonuçları", "", "## Veri seti", "",
             "| Proje | Hata | Hatalı fonksiyonu olan hata | Dosya | Fonksiyon | Hatalı | Sorun |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    lines += [f"| {r['project']} | {r['bugs']} | {r['bugs_with_faulty']} | {r['files']} | "
              f"{r['functions']} | {r['faulty']} | {r['issues']} |" for r in summary]
    meta = result.get("meta", {})
    if "rows_before_dedup" in meta and "unique_versions" in meta:
        lines += ["", f"Aynı fonksiyon sürümü birden fazla hatanın kopyasında yer aldığı için "
                      f"{meta['rows_before_dedup']} satır, {meta['unique_versions']} benzersiz fonksiyon "
                      f"sürümüne indirildi; bir sürüm herhangi bir hatada hatalıysa hatalı sayıldı."]
    lines += ["", "## AS1 · Ölçüm uyumu", "",
              f"{as1['n']} fonksiyonda Spearman ρ = {as1['spearman_rho']:.3f}".replace(".", ",") +
              f". Puanların %{num(100 * as1['exact_match_share'])} kadarı birebir aynı. "
              f"Fonksiyonların %{num(100 * as1['explained_share'])} kadarında fark `with`, `assert` ve "
              f"`else` dallarının toplamına eşit" + nonzero_clause(as1),
              "", "## AS2 · Sınıflandırıcılar (10 katlı gruplu çapraz doğrulama, medyan)", "",
              f"{as2['functions']} fonksiyon, {as2['faulty']} hatalı. Yalnızca LOC tabanı AUC = "
              f"{num(as2['loc_baseline']['auc'])}. Friedman p {eq(as2['auc']['friedman']['p'])}.", "",
              "| Model | AUC | F1 | MCC | Holm p (AUC, LOC'a karşı) | Cliff's δ |",
              "| --- | ---: | ---: | ---: | ---: | ---: |"]
    r = as2["summary"]["Rastgele"]
    lines.append(f"| Rastgele | {num(r['auc'])} | {num(r['f1'])} | {num(r['mcc'])} | – | – |")
    for name, test in as2["auc"]["vs_baseline"].items():
        s = as2["summary"][name]
        lines.append(f"| {name} | {num(s['auc'])} | {num(s['f1'])} | {num(s['mcc'])} | "
                     f"{pval(test['p_holm'])} | {num(test['cliffs_delta'])} |")
    lines += ["", "## AS3 · Çoğunluk oylaması", "",
              f"Tüm veride seçilen metrikler: {', '.join(as3['selected_on_all_data'])}.", "",
              "| Model | AUC (seçimli) | AUC (tüm metrikler) |", "| --- | ---: | ---: |"]
    lines += [f"| {n} | {num(s['auc'])} | {num(as2['summary'][n]['auc'])} |"
              for n, s in as3["summary"].items() if n in as2["summary"]]
    lines += ["", "## NASA CM1", "", f"{cm1['rows']} modül, {cm1['faulty']} hatalı.", "",
              "| Model | AUC | MCC |", "| --- | ---: | ---: |"]
    lines += [f"| {n} | {num(s['auc'])} | {num(s['mcc'])} |" for n, s in cm1["summary"].items()]
    return "\n".join(lines) + "\n"


def figures(result: dict, folds: list[dict]) -> None:
    models = list(result["as2"]["auc"]["vs_baseline"])
    data = [[float(r["auc"]) for r in folds if r["setting"] == "tum" and r["model"] == m] for m in models]
    from matplotlib.ticker import FuncFormatter, MultipleLocator

    fig, ax = plt.subplots(figsize=(8, 3.5), layout="constrained")
    ax.boxplot(
        data[::-1], tick_labels=models[::-1], vert=False, patch_artist=True, widths=0.56,
        boxprops={"facecolor": "#DBEFEA", "edgecolor": "#137C73", "linewidth": 1.25},
        medianprops={"color": "#12263A", "linewidth": 1.8},
        whiskerprops={"color": "#52667A"},
        capprops={"color": "#52667A"},
        flierprops={"marker": "o", "markersize": 3, "markeredgecolor": "#52667A"},
    )
    baseline = result["as2"]["loc_baseline"]["auc"]
    ax.axvline(baseline, linestyle="--", color="#A04821", linewidth=1.6, zorder=1)
    ax.set_title(f"Kesikli çizgi: yalnızca LOC · medyan {num(baseline)}",
                 loc="left", color="#8B3C1A", fontsize=12, pad=8)
    ax.set_xlabel("ROC AUC", color="#12263A", fontsize=12)
    ax.xaxis.set_major_locator(MultipleLocator(0.05))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: num(value)))
    ax.tick_params(axis="both", labelsize=11, colors="#263E54", length=0, pad=5)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#DBE3EC", linewidth=0.8)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.savefig(DESTINATION / "auc.png", dpi=300, facecolor="white")
    plt.close(fig)


def main() -> None:
    result = json.loads((DESTINATION / "results.json").read_text(encoding="utf-8"))
    figures(result, read_csv(DESTINATION / "folds.csv"))
    atomically_write(OUTPUT, markdown(result, read_csv(DESTINATION / "dataset-summary.csv")))


if __name__ == "__main__":
    main()
