import pytest


def test_kararli_utf8_ve_html_kacisi(tmp_path):
    from kodkalitesi.report import load_scan, write_scan
    from kodkalitesi.scan import scan_path

    source = tmp_path / "çatı & balkon.py"
    source.write_text("def ölç(): pass\n", encoding="utf-8")
    result = scan_path(source)
    one = tmp_path / "one"
    two = tmp_path / "two"
    write_scan(result, one)
    write_scan(scan_path(source), two)
    assert (one / "scan.json").read_bytes() == (two / "scan.json").read_bytes()
    assert "çatı &amp; balkon.py" in (one / "scan.html").read_text(encoding="utf-8")
    assert load_scan(one / "scan.json") == result


@pytest.mark.parametrize("document", ["{", "{}", "[]", '{"schema_version": 999}'])
def test_bozuk_ve_uyumsuz_json(tmp_path, document):
    from kodkalitesi.report import load_scan

    path = tmp_path / "bad.json"
    path.write_text(document, encoding="utf-8")
    with pytest.raises(ValueError):
        load_scan(path)
