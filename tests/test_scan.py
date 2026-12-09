import sys
from pathlib import Path

import pytest


def test_turkce_yol_bom_ve_kismi_tarama(tmp_path):
    from kodkalitesi.scan import scan_path

    (tmp_path / "çatı örneği.py").write_text("def ölç(): pass\n", encoding="utf-8-sig")
    (tmp_path / "bozuk.py").write_text("def eksik(:\n", encoding="utf-8")
    (tmp_path / "venv").mkdir()
    (tmp_path / "venv" / "ignored.py").write_text(
        "def ignored(): pass\n", encoding="utf-8"
    )
    result = scan_path(tmp_path)
    assert [item.path for item in result.functions] == ["çatı örneği.py"]
    assert [(issue.path, issue.kind, issue.line) for issue in result.issues] == [
        ("bozuk.py", "SyntaxError", 1)
    ]
    assert (result.scanned_files, result.failed_files, result.excluded_files) == (
        1,
        1,
        1,
    )


def test_kodlama_bildirimi_ve_tek_dosya(tmp_path):
    from kodkalitesi.scan import scan_path

    source = tmp_path / "yerel.py"
    source.write_bytes("# coding: cp1254\ndef ölç(): pass\n".encode("cp1254"))
    assert scan_path(source).functions[0].qualified_name == "ölç"


def test_ast_uretebilen_gecersiz_python_kismi_tarama_verir(tmp_path):
    from kodkalitesi.scan import scan_path

    (tmp_path / "gecersiz.py").write_text("def f():\n    break\n", encoding="utf-8")
    (tmp_path / "gecerli.py").write_text("def g(): pass\n", encoding="utf-8")
    result = scan_path(tmp_path)
    assert [(item.path, item.qualified_name) for item in result.functions] == [
        ("gecerli.py", "g")
    ]
    assert [(issue.path, issue.kind) for issue in result.issues] == [
        ("gecersiz.py", "SyntaxError")
    ]


def test_dosya_bilgisi_okunamazsa_kismi_rapor(tmp_path, monkeypatch):
    from kodkalitesi.scan import scan_path

    denied = tmp_path / "denied.py"
    denied.touch()
    (tmp_path / "valid.py").write_text("def g(): pass\n", encoding="utf-8")
    original = Path.is_symlink

    def check_link(path):
        if path == denied:
            raise PermissionError("denied")
        return original(path)

    monkeypatch.setattr(Path, "is_symlink", check_link)
    result = scan_path(tmp_path)
    assert result.failed_files == 1
    assert [item.path for item in result.functions] == ["valid.py"]
    assert result.issues[0].path == "denied.py"


def test_bos_klasor(tmp_path):
    from kodkalitesi.scan import scan_path

    result = scan_path(tmp_path)
    assert result.functions == result.issues == []
    assert result.scanned_files == 0


def test_gecersiz_tek_girdi(tmp_path):
    from kodkalitesi.scan import scan_path

    source = tmp_path / "ornek.txt"
    source.touch()
    with pytest.raises(ValueError, match=r"\.py"):
        scan_path(source)


def test_dizin_baglantisi_izlenmez(tmp_path):
    from kodkalitesi.scan import scan_path

    root = tmp_path / "source"
    root.mkdir()
    target = tmp_path / "outside"
    target.mkdir()
    (target / "outside.py").write_text("def disari(): pass", encoding="utf-8")
    link = root / "external"
    if sys.platform == "win32":
        from _winapi import CreateJunction

        try:
            CreateJunction(str(target), str(link))
        except PermissionError:
            pytest.skip("Bu Windows oturumu junction oluşturma izni vermiyor.")
    else:
        link.symlink_to(target, target_is_directory=True)
    assert scan_path(root).scanned_files == 0
