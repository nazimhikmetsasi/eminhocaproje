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
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.boxplot(data, tick_labels=models)
    ax.axhline(result["as2"]["loc_baseline"]["auc"], linestyle="--", color="gray",
               label="Yalnızca LOC (medyan)")
    ax.set_ylabel("AUC")
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(DESTINATION / "auc.png", dpi=200)
    plt.close(fig)


def main() -> None:
    result = json.loads((DESTINATION / "results.json").read_text(encoding="utf-8"))
    figures(result, read_csv(DESTINATION / "folds.csv"))
    atomically_write(OUTPUT, markdown(result, read_csv(DESTINATION / "dataset-summary.csv")))


if __name__ == "__main__":
    main()
