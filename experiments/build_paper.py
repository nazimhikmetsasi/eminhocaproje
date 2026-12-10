"""Turn teslim/makale.md into the Word article in the department layout."""

import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "teslim" / "makale.md"
OUTPUT = ROOT / "teslim" / "Bildiri.docx"
IMAGE = re.compile(r"^!\[(.*)\]\((.+)\)$")
CENTER, JUSTIFY = WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.JUSTIFY


def set_font(style, size: int = 12, bold: bool | None = None) -> None:
    style.font.name = "Times New Roman"
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor(0, 0, 0)
    if bold is not None:
        style.font.bold = bold
    style.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Times New Roman")


def configure(document) -> None:
    set_font(document.styles["Normal"])
    normal = document.styles["Normal"].paragraph_format
    normal.line_spacing, normal.space_after = 1.5, Pt(6)
    for name in ("Heading 1", "Heading 2"):
        set_font(document.styles[name], bold=True)
    for section in document.sections:
        section.left_margin = section.right_margin = Cm(2.5)
        section.top_margin = section.bottom_margin = Cm(2.5)


def inline(paragraph, text: str) -> None:
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text):
        if part.startswith("**") and part.endswith("**"):
            paragraph.add_run(part[2:-2]).bold = True
        elif part.startswith("`") and part.endswith("`") and len(part) > 1:
            paragraph.add_run(part[1:-1])
        elif part:
            paragraph.add_run(part)


def table(document, block: list[str]) -> None:
    rows = [[c.strip() for c in line.strip().strip("|").split("|")]
            for line in block if not set(line.strip()) <= set("|-: ")]
    grid = document.add_table(rows=len(rows), cols=len(rows[0]))
    grid.style = "Table Grid"
    for r, values in enumerate(rows):
        for c, value in enumerate(values):
            paragraph = grid.cell(r, c).paragraphs[0]
            paragraph.alignment = CENTER
            paragraph.paragraph_format.line_spacing = 1.0
            inline(paragraph, f"**{value}**" if r == 0 and value else value)


def build(source: Path = SOURCE, output: Path = OUTPUT) -> None:
    document = Document()
    configure(document)
    lines = source.read_text(encoding="utf-8").splitlines()
    index, first_section, cover, refs = 0, True, False, False
    while index < len(lines):
        line = lines[index].rstrip()
        index += 1
        if not line:
            continue
        if line.startswith("|"):
            block = [line]
            while index < len(lines) and lines[index].startswith("|"):
                block.append(lines[index])
                index += 1
            table(document, block)
        elif line.startswith("% "):
            paragraph = document.add_paragraph()
            paragraph.alignment = CENTER
            inline(paragraph, f"**{line[2:]}**")
            cover = True
        elif line.startswith("# "):
            title = line[2:]
            refs = title.startswith("KAYNAKLAR")
            if (first_section and cover) or (
                    not first_section and title.startswith(("ABSTRACT", "1.", "KAYNAKLAR"))):
                document.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            first_section = False
            document.add_heading(line[2:], level=1)
        elif line.startswith("## "):
            document.add_heading(line[3:], level=2)
        elif match := IMAGE.match(line):
            document.add_picture(str(ROOT / match[2]), width=Cm(15))
            figure = document.paragraphs[-1]
            figure.alignment = CENTER
            figure.paragraph_format.keep_with_next = True
            figure.paragraph_format.space_after = Pt(3)
            caption = document.add_paragraph()
            caption.alignment = CENTER
            caption.paragraph_format.keep_together = True
            caption.paragraph_format.line_spacing = 1.0
            inline(caption, match[1])
        elif line.startswith(("Tablo ", "Şekil ")):
            caption = document.add_paragraph()
            caption.alignment = CENTER
            inline(caption, line)
        else:
            paragraph = document.add_paragraph()
            paragraph.alignment = JUSTIFY
            fmt = paragraph.paragraph_format
            if refs:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
                fmt.line_spacing, fmt.space_after = 1.0, Pt(3)
                fmt.left_indent, fmt.first_line_indent = Cm(1.25), Cm(-1.25)
            else:
                fmt.first_line_indent = Cm(1.25)
            inline(paragraph, line)
    document.save(output)


if __name__ == "__main__":
    build()
