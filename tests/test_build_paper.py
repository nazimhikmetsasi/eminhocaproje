from docx import Document

from experiments.build_paper import build

MD = """% Kapak
# 1. GİRİŞ
## 1.1 Alt
Bu **kalın** metindir.
| a | b |
|---|---|
| 1 | 2 |
Tablo 1.1. Başlık
"""


def test_build(tmp_path):
    src, out = tmp_path / "m.md", tmp_path / "o.docx"
    src.write_text(MD, encoding="utf-8")
    build(src, out)
    doc = Document(out)
    texts = [p.text for p in doc.paragraphs]
    assert "1. GİRİŞ" in texts and "1.1 Alt" in texts
    assert (len(doc.tables[0].rows), len(doc.tables[0].columns)) == (2, 2)
    para = next(p for p in doc.paragraphs if "metindir" in p.text)
    assert [r.bold for r in para.runs if r.text == "kalın"] == [True]
    font = doc.styles["Normal"].font
    assert font.name == "Times New Roman" and font.size.pt == 12


MD2 = """% Kapak
# ÖZET
a
# ABSTRACT
b
# 1. GİRİŞ
c `kod` d
# 2. GENEL BİLGİLER
e
# KAYNAKLAR
Ref, A. (2000). Başlık.
# EKLER
f
"""


def test_layout(tmp_path):
    src, out = tmp_path / "m.md", tmp_path / "o.docx"
    src.write_text(MD2, encoding="utf-8")
    build(src, out)
    paras = Document(out).paragraphs

    def broke(title):  # page-break paragraph right before the heading
        i = next(k for k, p in enumerate(paras) if p.text == title)
        return 'w:type="page"' in paras[i - 1]._p.xml

    assert broke("ÖZET") and broke("ABSTRACT") and broke("1. GİRİŞ") and broke("KAYNAKLAR")
    assert not broke("2. GENEL BİLGİLER") and not broke("EKLER")
    ref = next(p for p in paras if p.text.startswith("Ref,"))
    assert ref.paragraph_format.line_spacing == 1.0
    assert ref.paragraph_format.first_line_indent < 0
    assert any(p.text == "c kod d" for p in paras)
