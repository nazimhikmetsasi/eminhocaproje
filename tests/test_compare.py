def test_karsilastirma_eslesme_ve_kismi_tarama(tmp_path):
    from kodkalitesi.compare import compare_scans
    from kodkalitesi.scan import scan_path

    before = tmp_path / "once"
    after = tmp_path / "sonra"
    before.mkdir()
    after.mkdir()
    (before / "a.py").write_text(
        "def f():\n    if a and b and c and d and e and g:\n        pass\n"
        "def silinen(): pass\ndef cift(): pass\ndef cift(): pass\n",
        encoding="utf-8",
    )
    (after / "a.py").write_text(
        "\ndef f():\n    if a and b and c:\n        pass\ndef yeni(): pass\n",
        encoding="utf-8",
    )
    (before / "b.py").write_text("def bozulur(): pass\n", encoding="utf-8")
    (after / "b.py").write_text("def bozuk(:\n", encoding="utf-8")
    items = {
        item.qualified_name: item
        for item in compare_scans(scan_path(before), scan_path(after)).changes
    }
    assert (items["f"].status, items["f"].branch_delta) == ("matched", -3)
    assert items["f"].before.start_line != items["f"].after.start_line
    assert items["silinen"].status == "removed"
    assert items["yeni"].status == "added"
    assert items["cift"].status == "ambiguous"
    assert items["bozulur"].status == "unmeasured"
