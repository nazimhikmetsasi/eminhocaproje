"""Follow up surviving mutations and refactor the high-scoring battery simulation."""

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from difflib import unified_diff
from pathlib import Path
from zipfile import ZipFile

from experiments.run import CASES, ROOT, WORK, run
from experiments.study.mutations import Site
from experiments.study.run import DESTINATION, record, test_run
from kodkalitesi.metrics import analyze_source
from kodkalitesi.report import atomically_write

HERE = Path(__file__).resolve().parent
HELPER = '''def _pilsiz_tasarruf(uretim, tuketim, v, sebeke_limit_kw):
    """Pil olmadan doğrudan kullanılan ve şebekeye verilen enerjinin değeri."""
    dogrudan = sum(min(max(0.0, u), max(0.0, t)) for u, t in zip(uretim, tuketim))
    fazla = (
        max(0.0, u) - min(max(0.0, u), max(0.0, t))
        for u, t in zip(uretim, tuketim)
    )
    if sebeke_limit_kw is not None:
        limit = max(0.0, sebeke_limit_kw)
        fazla = (min(kwh, limit) for kwh in fazla)
    return dogrudan * v.tarife_tl_kwh + sum(fazla) * v.fazla_fiyat_tl_kwh


'''


def simplify(source: str) -> str:
    start = source.index("    if pilsiz_tasarruf_tl is None:")
    end = source.index("    kapasite =", start)
    replacement = (
        "    temel_tasarruf_tl = pilsiz_tasarruf_tl\n"
        "    if temel_tasarruf_tl is None:\n"
        "        temel_tasarruf_tl = _pilsiz_tasarruf(\n"
        "            saatlik_uretim_kwh, saatlik_tuketim_kwh, v, sebeke_limit_kw\n"
        "        )\n\n"
    )
    return (source[:start] + replacement + source[end:]).replace(
        "def pil_simule_et(", HELPER + "def pil_simule_et(", 1
    )


def perform(repo: Path, evidence: Path) -> None:
    case = CASES[0]
    main = json.loads((evidence / case.name / "study.json").read_text(encoding="utf-8"))
    battery_trials = [
        t
        for t in main["trials"]
        if t["qualified_name"] == "pil_simule_et" and t["path"] == "pil.py"
    ]
    if not battery_trials or main["commit"] != case.commit:
        raise ValueError("Ana deney kaydı eksik veya sürümü farklı.")
    results = []
    WORK.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as directory:
        temp = Path(directory)
        archive = temp / "source.zip"
        run(
            [
                "git",
                "-C",
                repo,
                "archive",
                "--format=zip",
                "--output",
                archive,
                case.commit,
                *case.tracked_paths,
            ]
        )
        with ZipFile(archive) as zipped:
            zipped.extractall(temp)
        backend = temp / case.test_directory
        module = backend / "app/domain/hesap/pil.py"
        original = module.read_bytes()
        source = original.decode("utf-8").replace("\r\n", "\n")
        shutil.copyfile(
            HERE / "battery_cases.py", backend / "tests/domain/test_pil_sinirlari.py"
        )
        env = dict(
            os.environ,
            PYTHONPATH=str(backend),
            PYTHONUTF8="1",
            PYTHONDONTWRITEBYTECODE="1",
            PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        )
        control = test_run(case, backend, env, temp / "tests.xml")
        if control["status"] != "survived":
            raise ValueError(f"Ek testlerin referans sürümü başarısız: {control}")
        for trial in battery_trials:
            site = Site(
                **{
                    key: trial[key]
                    for key in (
                        "path",
                        "qualified_name",
                        "line",
                        "column",
                        "old",
                        "new",
                    )
                }
            )
            try:
                module.write_bytes(site.mutate(source).encode("utf-8"))
                outcome = test_run(case, backend, env, temp / "tests.xml")
            finally:
                module.write_bytes(original)
            if outcome.pop("ids", None) != control["ids"]:
                raise ValueError("Pil deneyi test listesi tutarsız.")
            results.append(
                dict(
                    line=site.line,
                    old=site.old,
                    new=site.new,
                    before=trial["status"],
                    **outcome,
                )
            )
        probe = [sys.executable, "-B", HERE / "battery_probe.py"]
        reference = json.loads(run(probe, backend, pythonpath=backend))
        simplified = simplify(source)
        module.write_bytes(simplified.encode("utf-8"))
        second = json.loads(run(probe, backend, pythonpath=backend))
        check = test_run(case, backend, env, temp / "tests.xml")
        if check != control or second != reference:
            raise ValueError("Sadeleştirme sonrası davranış kontrolü başarısız.")
        patch = unified_diff(
            source.splitlines(True),
            simplified.splitlines(True),
            fromfile="a/backend/app/domain/hesap/pil.py",
            tofile="b/backend/app/domain/hesap/pil.py",
        )
        atomically_write(evidence / "battery-refactor.patch", "".join(patch))
        metrics = {}
        for label, code in (("before", source), ("after", simplified)):
            metrics[label] = {
                f.qualified_name: [f.branch_score, f.line_span]
                for f in analyze_source(code, "pil.py")
            }
        digest = hashlib.sha256(
            json.dumps(reference, sort_keys=True).encode()
        ).hexdigest()
        record(
            evidence / "battery-followup.json",
            {
                "commit": case.commit,
                "baseline_tests": len(main["control_tests"]),
                "augmented_tests": len(control["ids"]),
                "mutations": results,
                "differential_cases": len(reference),
                "equal_outputs": reference == second,
                "reference_output_sha256": digest,
                "refactor_metrics_score_and_span": metrics,
            },
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--suntech", type=Path, default=ROOT.parent / "projeler" / CASES[0].name
    )
    parser.add_argument("--evidence", type=Path, default=DESTINATION)
    args = parser.parse_args()
    perform(args.suntech.resolve(), args.evidence.resolve())
