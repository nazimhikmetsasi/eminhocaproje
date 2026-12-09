import subprocess
import sys


def cli(*args):
    return subprocess.run(
        [sys.executable, "-B", "-m", "kodkalitesi", *map(str, args)],
        capture_output=True,
        check=False,
    )


def test_cli_tarama_ve_karsilastirma(tmp_path):
    one, two, diff = (tmp_path / name for name in ("önce", "sonra", "fark"))
    source = tmp_path / "örnek dosya.py"
    source.write_text("def f():\n    if x:\n        return 1\n", encoding="utf-8")
    result = cli("scan", source, "--out", one)
    assert result.returncode == 0, result.stderr
    source.write_text("def f(): return 1\n", encoding="utf-8")
    assert cli("scan", source, "--out", two).returncode == 0
    assert (
        cli("compare", one / "scan.json", two / "scan.json", "--out", diff).returncode
        == 0
    )
    assert all(
        (folder / f"{stem}.{extension}").is_file()
        for folder, stem in ((one, "scan"), (two, "scan"), (diff, "comparison"))
        for extension in ("html", "json")
    )


def test_cli_cikis_kodlari(tmp_path):
    out = tmp_path / "out"
    assert cli("scan", tmp_path / "olmayan", "--out", out).returncode == 1
    assert cli("scan", tmp_path).returncode == 1
    source = tmp_path / "bozuk.py"
    source.write_text("def eksik(:\n", encoding="utf-8")
    assert cli("scan", source, "--out", out).returncode == 2
    assert (out / "scan.html").is_file()
