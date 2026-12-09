"""Build the current editable Word PRD; requires python-docx==1.2.0 and Pillow.

Install document-only dependencies outside the application environment, then run:
PYTHONPATH=/private/tmp/voltvault-docx-tools .venv/bin/python scripts/build_voltvault_prd.py
The historical Battery Timeline PRD and generator are intentionally untouched.
"""

from __future__ import annotations

import hashlib
import json
import re
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from lxml import etree
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SOURCE = DOCS / "VoltVault-PRD.md"
OUTPUT = DOCS / "VoltVault-PRD.docx"
GREEN = "155E47"
DARK = "0C1F1A"
MUTED = "52635E"
PALE = "EFF5F1"
BORDER = "DCE6DF"
WIDTH = 6.77


def element(name, **attrs):
    e = OxmlElement(name)
    for key, value in attrs.items():
        e.set(qn(key), str(value))
    return e


def shade(cell, color):
    cell._tc.get_or_add_tcPr().append(element("w:shd", **{"w:fill": color}))


def hyperlink(paragraph, label, target):
    h = OxmlElement("w:hyperlink")
    if target.startswith("#section-"):
        h.set(qn("w:anchor"), target[1:].replace("-", "_"))
    else:
        rid = paragraph.part.relate_to(target, RT.HYPERLINK, is_external=True)
        h.set(qn("r:id"), rid)
    run = OxmlElement("w:r")
    props = OxmlElement("w:rPr")
    props.append(element("w:color", **{"w:val": GREEN}))
    props.append(element("w:u", **{"w:val": "single"}))
    run.append(props)
    text = OxmlElement("w:t")
    text.text = label
    run.append(text)
    h.append(run)
    paragraph._p.append(h)


def inline(paragraph, text):
    pattern = r"(\[[^\]]+\]\([^)]+\)|\*\*[^*]+\*\*|`[^`]+`)"
    for part in re.split(pattern, text):
        if not part:
            continue
        m = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", part)
        if m:
            hyperlink(paragraph, m[1], m[2])
        elif part.startswith("**") and part.endswith("**"):
            paragraph.add_run(part[2:-2]).bold = True
        elif part.startswith("`") and part.endswith("`"):
            r = paragraph.add_run(part[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(8.5)
        else:
            paragraph.add_run(part)


def format_table(table, header=True):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(element(f"w:{side}", **{"w:val": "single", "w:sz": 4, "w:color": BORDER}))
    pr.append(borders)
    margins = OxmlElement("w:tblCellMar")
    for side in ("top", "left", "bottom", "right"):
        margins.append(element(f"w:{side}", **{"w:w": 70, "w:type": "dxa"}))
    pr.append(margins)
    for i, row in enumerate(table.rows):
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        if i == 0 and header:
            row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            if i == 0 and header:
                shade(cell, GREEN)
            elif i % 2 == 0:
                shade(cell, "F4F7F4")
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.line_spacing = 1.08
                for r in p.runs:
                    r.font.size = Pt(8.5)
                    if i == 0 and header:
                        r.bold = True
                        r.font.color.rgb = RGBColor.from_string("FFFFFF")


def picture(container, path, caption, layout="", max_width=WIDTH, max_height=3.7):
    source = DOCS / path
    with Image.open(source) as im:
        ow, oh = im.size
    w, h = ow, oh
    crop = None
    if layout.startswith("crop:"):
        x1, y1, x2, y2 = [int(v) for v in layout[5:].split(",")]
        assert 0 <= x1 < x2 <= ow and 0 <= y1 < y2 <= oh, (path, layout, (ow, oh))
        w, h = x2 - x1, y2 - y1
        crop = {"l": x1 / ow, "t": y1 / oh, "r": (ow - x2) / ow, "b": (oh - y2) / oh}
    scale = min(max_width / w, max_height / h)
    p = container.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    shape = p.add_run().add_picture(str(source), width=Inches(w * scale), height=Inches(h * scale))
    shape._inline.docPr.set("descr", caption)
    if crop:
        fill = shape._inline.xpath(".//pic:blipFill")[0]
        rect = OxmlElement("a:srcRect")
        for side, value in crop.items():
            rect.set(side, str(round(value * 100000)))
        fill.insert(1, rect)
    p = container.add_paragraph(caption, style="Caption")
    p.paragraph_format.keep_with_next = False


def parse(container, text):
    lines = text.strip().splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line or line.startswith("<!--"):
            i += 1
            continue
        if line.startswith("```"):
            code = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            p = container.add_paragraph("\n".join(code), style="Code")
            p._p.get_or_add_pPr().append(element("w:shd", **{"w:fill": PALE}))
            i += 1
            continue
        match = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", line)
        if match:
            layout = ""
            if i + 1 < len(lines) and "image-layout:" in lines[i + 1]:
                layout = lines[i + 1].split("image-layout:", 1)[1].split("-->")[0].strip()
                i += 1
            picture(container, match[2], match[1], layout)
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row = [v.strip() for v in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", v) for v in row):
                    rows.append(row)
                i += 1
            table = container.add_table(rows=len(rows), cols=len(rows[0]))
            for row, values in zip(table.rows, rows):
                for cell, value in zip(row.cells, values):
                    cell.width = Inches(WIDTH / len(values))
                    inline(cell.paragraphs[0], value)
            format_table(table)
            container.add_paragraph().paragraph_format.space_after = Pt(1)
            continue
        if line.startswith("## "):
            inline(container.add_paragraph(style="Heading 2"), line[3:])
            i += 1
            continue
        if line.startswith("- "):
            inline(container.add_paragraph(style="List Bullet"), line[2:])
            i += 1
            continue
        chunk = [line]
        i += 1
        while (
            i < len(lines)
            and lines[i].strip()
            and not lines[i].startswith(("#", "|", "![", "<!--", "```", "- "))
        ):
            chunk.append(lines[i].strip())
            i += 1
        inline(container.add_paragraph(), " ".join(chunk))


def bookmark(p, number):
    p._p.insert(0, element("w:bookmarkStart", **{"w:id": number, "w:name": f"section_{number}"}))
    p._p.append(element("w:bookmarkEnd", **{"w:id": number}))


def configure(doc):
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.72)
    section.left_margin = section.right_margin = Inches(0.75)
    section.header_distance = section.footer_distance = Inches(0.32)
    section.different_first_page_header_footer = True
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10)
    normal.font.color.rgb = RGBColor.from_string(DARK)
    normal.paragraph_format.line_spacing = 1.12
    normal.paragraph_format.space_after = Pt(7)
    normal.paragraph_format.widow_control = True
    for name, size, color in (
        ("Title", 44, DARK),
        ("Heading 1", 21, DARK),
        ("Heading 2", 13, GREEN),
    ):
        style = doc.styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_after = Pt(14)
        style.paragraph_format.keep_with_next = True
    cap = doc.styles["Caption"]
    cap.font.size = Pt(8)
    cap.font.color.rgb = RGBColor.from_string(MUTED)
    cap.font.italic = False
    cap.paragraph_format.space_after = Pt(10)
    code = doc.styles.add_style("Code", 1)
    code.font.name = "Consolas"
    code.font.size = Pt(8.5)
    code.paragraph_format.space_after = Pt(10)
    code.paragraph_format.keep_together = True
    hp = section.header.paragraphs[0]
    hp.paragraph_format.tab_stops.add_tab_stop(Inches(WIDTH - 2.15))
    r = hp.add_run("VOLTVAULT")
    r.bold = True
    r.font.color.rgb = RGBColor.from_string(GREEN)
    hp.add_run("\tPRODUCT REQUIREMENTS  ·  V2.0")
    for r in hp.runs:
        r.font.size = Pt(8)
    hp._p.get_or_add_pPr().append(element("w:pBdr"))
    hp._p.pPr[-1].append(
        element("w:bottom", **{"w:val": "single", "w:sz": 6, "w:color": BORDER, "w:space": 8})
    )
    footer = section.footer.paragraphs[0]
    footer.paragraph_format.tab_stops.add_tab_stop(Inches(WIDTH - 0.8))
    footer.add_run("Tek-Qubit concept  ·  Nov 28, 2026\t")
    for field in ("PAGE", "NUMPAGES"):
        if field == "NUMPAGES":
            footer.add_run(" / ")
        f = element("w:fldSimple", **{"w:instr": field})
        footer._p.append(f)
    for r in footer.runs:
        r.font.size = Pt(8)
        r.font.color.rgb = RGBColor.from_string(MUTED)
    doc.core_properties.title = "VoltVault — Product Requirements Document"
    doc.core_properties.subject = (
        "As-built EV battery evidence, appraisal and buyer-report application"
    )
    doc.core_properties.author = "VoltVault project"
    doc.core_properties.version = "2.0"
    doc.core_properties.created = datetime(2026, 11, 28, tzinfo=timezone.utc)
    doc.core_properties.modified = datetime(2026, 11, 28, tzinfo=timezone.utc)
    doc.core_properties.keywords = "VoltVault, Battery Timeline, Tek-Qubit, PRD, as-built"
    doc.settings.element.append(element("w:updateFields", **{"w:val": "true"}))
    lang = doc.styles["Normal"].element.get_or_add_rPr()
    lang.append(element("w:lang", **{"w:val": "en-US"}))


def build():
    raw = SOURCE.read_text()
    blocks = raw.split("<!-- pagebreak -->")
    assert len(blocks) == 50
    doc = Document()
    configure(doc)
    for number, block in enumerate(blocks, 1):
        title, body = block.strip().split("\n", 1)
        if number > 1:
            doc.add_page_break()
        p = doc.add_paragraph(title[2:], style="Title" if number == 1 else "Heading 1")
        bookmark(p, number)
        if number == 1:
            p.paragraph_format.space_before = Pt(45)
            p.paragraph_format.space_after = Pt(24)
            parse(doc, body)
        elif number == 3:
            doc.add_paragraph(
                "Select a title to navigate. Numbers refer to sections, not fixed page numbers."
            )
            links = re.findall(r"\[([^\]]+)\]\((#section-\d+)\)", body)
            half = (len(links) + 1) // 2
            table = doc.add_table(rows=half, cols=2)
            table.autofit = False
            for i in range(half):
                for col in range(2):
                    index = i + col * half
                    if index < len(links):
                        cell = table.cell(i, col)
                        cell.width = Inches(WIDTH / 2)
                        cp = cell.paragraphs[0]
                        cp.paragraph_format.space_after = Pt(6)
                        cp.paragraph_format.line_spacing = 1
                        hyperlink(cp, links[index][0], links[index][1])
                        # Size applies also to hyperlink runs, which paragraph.runs omits.
                        for rpr in cp._p.xpath(".//w:rPr"):
                            rpr.append(element("w:sz", **{"w:val": 17}))
        elif number in (16, 29):
            m = re.search(r"!\[([^]]+)\]\(([^)]+)\)\n<!-- image-layout: (.+?) -->", body)
            assert m
            table = doc.add_table(rows=1, cols=2)
            table.autofit = False
            table.columns[0].width = Inches(2.3)
            table.columns[1].width = Inches(WIDTH - 2.3)
            left, right = table.rows[0].cells
            left.width = Inches(2.3)
            right.width = Inches(WIDTH - 2.3)
            left.vertical_alignment = right.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            picture(left, m[2], m[1], m[3], max_width=2.1, max_height=5.5)
            parse(right, body.replace(m[0], ""))
            for cell in (left, right):
                if not cell.paragraphs[0].text:
                    first = cell.paragraphs[0]._p
                    first.getparent().remove(first)
        else:
            parse(doc, body)
    doc.save(OUTPUT)
    return verify(raw)


def verify(raw):
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with zipfile.ZipFile(OUTPUT) as z:
        assert z.testzip() is None
        xml = etree.fromstring(z.read("word/document.xml"))
        texts = xml.xpath("//w:t/text()", namespaces=ns)
        text = "\n".join(texts)
        bookmarks = xml.xpath("//w:bookmarkStart/@w:name", namespaces=ns)
        anchors = xml.xpath("//w:hyperlink/@w:anchor", namespaces=ns)
        assert len(bookmarks) == 50 and set(anchors) <= set(bookmarks)
        assert len(anchors) == 47
        for value in (
            "VoltVault",
            "Problem statement",
            "57 tests",
            "11 browser",
            "Acquisition intake",
            "SameSite Lax",
            "75ef2d140d42151a84a256ded357cbf21ed8485c",
        ):
            assert value in text, value
        images = [n for n in z.namelist() if n.startswith("word/media/")]
        assert len(images) == 4
        assert "<!--" not in text and "[[CONTENTS]]" not in text
    reopened = Document(OUTPUT)
    assert len(reopened.inline_shapes) == 4
    report = {
        "file": str(OUTPUT.relative_to(ROOT)),
        "sha256": hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),
        "source_words": len(raw.split()),
        "sections": len(bookmarks),
        "contents_links": len(anchors),
        "embedded_screenshots": len(images),
        "tables_including_layout": len(reopened.tables),
        "checks": [
            "ZIP integrity",
            "reopen with python-docx",
            "50 section bookmarks",
            "47 contents targets",
            "four embedded screenshot relationships",
            "current-baseline text assertions",
            "no unexpanded source markers",
        ],
        "word_rendered": False,
        "limitation": "No Microsoft Word or LibreOffice renderer is installed. Word pagination and visual print layout have not been verified; page fields update in Word.",
        "application_tests": "Recorded Nov 28 integration results documented; not rerun for this documentation-only change.",
    }
    (DOCS / "voltvault-prd-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    build()
