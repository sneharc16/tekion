"""Render the repository PRD to a paginated PDF using installed ReportLab."""

import io
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

import reportlab
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    Table,
    TableStyle,
    Image,
    Preformatted,
)
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.graphics import renderSVG

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SOURCE = DOCS / "Battery-Timeline-PRD.md"
OUTPUT = DOCS / "Battery-Timeline-PRD.pdf"
ASSETS = DOCS / "prd-assets"
ASSETS.mkdir(exist_ok=True)
FONT_DIR = Path(reportlab.__file__).parent / "fonts"
for name, filename in [
    ("Vera", "Vera.ttf"),
    ("Vera-Bold", "VeraBd.ttf"),
    ("Vera-Italic", "VeraIt.ttf"),
]:
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / filename)))
pdfmetrics.registerFontFamily(
    "Vera", normal="Vera", bold="Vera-Bold", italic="Vera-Italic", boldItalic="Vera-Bold"
)
TEAL = colors.HexColor("#007E72")
DARK = colors.HexColor("#173C36")
INK = colors.HexColor("#28343C")
MUTED = colors.HexColor("#56666A")
PALE = colors.HexColor("#EEF5F2")
BORDER = colors.HexColor("#DEE8E3")
W, H = A4
WIDTH = W - 96
HEIGHT = H - 126
styles = {
    "body": ParagraphStyle(
        "body",
        fontName="Vera",
        fontSize=9.6,
        leading=14.2,
        textColor=INK,
        spaceAfter=10,
        splitLongWords=True,
    ),
    "h1": ParagraphStyle(
        "h1",
        fontName="Vera-Bold",
        fontSize=21,
        leading=26,
        textColor=DARK,
        spaceAfter=18,
        keepWithNext=True,
    ),
    "h2": ParagraphStyle(
        "h2",
        fontName="Vera-Bold",
        fontSize=13,
        leading=18,
        textColor=TEAL,
        spaceAfter=12,
        keepWithNext=True,
    ),
    "cell": ParagraphStyle(
        "cell",
        fontName="Vera",
        fontSize=8.3,
        leading=11.2,
        textColor=INK,
        spaceAfter=0,
        splitLongWords=True,
    ),
    "th": ParagraphStyle("th", fontName="Vera-Bold", fontSize=8.2, leading=11.2, textColor=DARK),
    "caption": ParagraphStyle(
        "caption", fontName="Vera", fontSize=8, leading=11, textColor=MUTED, spaceAfter=14
    ),
    "toc": ParagraphStyle(
        "toc", fontName="Vera", fontSize=8.3, leading=11.5, textColor=INK, spaceAfter=0
    ),
    "cover": ParagraphStyle(
        "cover", fontName="Vera-Bold", fontSize=40, leading=48, textColor=DARK, spaceAfter=16
    ),
    "code": ParagraphStyle(
        "code",
        fontName="Courier",
        fontSize=8.1,
        leading=12.2,
        textColor=INK,
        backColor=PALE,
        borderPadding=10,
        spaceAfter=15,
    ),
}


def inline(text):
    text = escape(text)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{m[2]}" color="#007468">{m[1]}</a>', text
    )
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r'<font name="Courier" size="8.5">\1</font>', text)
    return text


def architecture():
    d = Drawing(WIDTH, 210)
    boxes = [
        (0, 145, 145, 56, "React client", "Forms · Timeline · Reports"),
        (175, 145, 145, 56, "FastAPI", "Permissions · Validation"),
        (350, 145, 145, 56, "Python domain", "Health · Warranty · Policy"),
        (0, 30, 145, 65, "Local adapters", "DMS · Uploads · OCR"),
        (175, 30, 145, 65, "Persistent records", "SQLite / PostgreSQL"),
        (350, 30, 145, 65, "Public adapters", "vPIC · Recalls · EPA"),
    ]
    for x, y, w, h, title, detail in boxes:
        d.add(Rect(x, y, w, h, rx=10, ry=10, fillColor=PALE, strokeColor=BORDER))
        d.add(String(x + 12, y + h - 23, title, fontName="Vera-Bold", fontSize=10, fillColor=DARK))
        d.add(String(x + 12, y + 16, detail, fontName="Vera", fontSize=8, fillColor=MUTED))
    for x1, y1, x2, y2 in [
        (145, 173, 175, 173),
        (320, 173, 350, 173),
        (247, 145, 247, 95),
        (175, 155, 73, 95),
        (320, 155, 423, 95),
    ]:
        d.add(Line(x1, y1, x2, y2, strokeColor=TEAL, strokeWidth=1.3))
    d.add(
        String(
            WIDTH / 2,
            3,
            "Published web + PDF use the same sanitized snapshot",
            textAnchor="middle",
            fontName="Vera",
            fontSize=8.5,
            fillColor=MUTED,
        )
    )
    renderSVG.drawToFile(d, str(ASSETS / "architecture.svg"))
    return d


def image_flow(path, layout):
    im = PILImage.open(DOCS / path)
    if layout.startswith("crop:"):
        box = tuple(int(n) for n in layout[5:].split(","))
        im = im.crop(box)
        maxw, maxh = WIDTH, 385
    elif layout.startswith("fit:"):
        maxw, maxh = (float(n) for n in layout[4:].split(","))
    else:
        maxw, maxh = WIDTH, 350
    scale = min(maxw / im.width, maxh / im.height)
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    buf.seek(0)
    return Image(buf, width=im.width * scale, height=im.height * scale, hAlign="CENTER")


def parse(block):
    lines = block.strip().splitlines()
    out = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith("<!--"):
            i += 1
            continue
        if line.startswith("# "):
            out.append(Paragraph(inline(line[2:]), styles["h1"]))
            i += 1
        elif line.startswith("## "):
            out.append(Paragraph(inline(line[3:]), styles["h2"]))
            i += 1
        elif line.startswith("```"):
            code = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            out.append(Preformatted("\n".join(code), styles["code"]))
            i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                parts = [s.strip() for s in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", p) for p in parts):
                    rows.append(parts)
                i += 1
            n = len(rows[0])
            proportions = [0.34, 0.66] if n == 2 else [0.31, 0.37, 0.32]
            if n == 2 and rows[0][0].startswith("Method"):
                proportions = [0.62, 0.38]
            tab = Table(
                [
                    [Paragraph(inline(v), styles["th" if ri == 0 else "cell"]) for v in row]
                    for ri, row in enumerate(rows)
                ],
                colWidths=[WIDTH * x for x in proportions],
                hAlign="LEFT",
            )
            tab.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), PALE),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("LEFTPADDING", (0, 0), (-1, -1), 9),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                        ("TOPPADDING", (0, 0), (-1, -1), 4),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                        ("LINEBELOW", (0, 0), (-1, -1), 0.4, BORDER),
                    ]
                )
            )
            out.extend([tab, Spacer(1, 14)])
        elif line.startswith("!["):
            m = re.fullmatch(r"!\[([^]]+)\]\(([^)]+)\)", line)
            if not m:
                raise ValueError(line)
            if m[2].endswith("architecture.svg"):
                out.extend([architecture(), Spacer(1, 16)])
                i += 1
                continue
            layout = "fit:499,350"
            if i + 1 < len(lines) and lines[i + 1].startswith("<!-- image-layout: "):
                layout = lines[i + 1][19:-4].strip()
                i += 1
            out.extend(
                [
                    image_flow(m[2], layout),
                    Spacer(1, 10),
                    Paragraph(inline(m[1]), styles["caption"]),
                ]
            )
            i += 1
        else:
            chunk = [line]
            i += 1
            while (
                i < len(lines)
                and lines[i].strip()
                and not lines[i].startswith(("#", "|", "```", "![", "<!--"))
            ):
                chunk.append(lines[i].strip())
                i += 1
            out.append(Paragraph(inline(" ".join(chunk)), styles["body"]))
    return out


raw = SOURCE.read_text()
# Normalize authoring markers to portable Markdown for the editable source.
raw = re.sub(
    r"\[\[IMAGE ([^|]+)\|([^|]+)\|([^]]+)\]\]",
    lambda m: f"![{m[2]}]({m[1]})\n<!-- image-layout: {m[3]} -->",
    raw,
)
raw = raw.replace("[[ARCHITECTURE]]", "![Application architecture](prd-assets/architecture.svg)")
pages = raw.split("<!-- pagebreak -->")
titles = [re.search(r"^# (.+)$", p, re.M)[1] for p in pages]
toc_lines = []
for number, title in enumerate(titles, 1):
    if number <= 3:
        continue
    anchor = re.sub(r"[^a-z0-9 -]", "", title.lower()).replace(" ", "-")
    toc_lines.append(f"- [{title}](#{anchor}) — page {number}")
raw = raw.replace("[[CONTENTS]]", "\n".join(toc_lines))
SOURCE.write_text(raw)
pages = raw.split("<!-- pagebreak -->")


class PRDDoc(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name in ("h1", "cover"):
            key = f"page{self.page}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(flowable.getPlainText(), key, level=0, closed=False)


def chrome(c, doc):
    c.saveState()
    c.setFillColor(TEAL)
    c.rect(48, H - 42, 23, 3, fill=1, stroke=0)
    c.setFont("Vera-Bold", 8)
    c.drawString(79, H - 43, "BATTERY TIMELINE")
    c.setFillColor(MUTED)
    c.setFont("Vera", 8)
    c.drawRightString(W - 48, H - 43, "PRODUCT REQUIREMENTS · V1.0")
    c.setStrokeColor(BORDER)
    c.line(48, 44, W - 48, 44)
    c.setFont("Vera", 7.3)
    c.drawString(48, 29, "Tek-Qubit concept · Independent demo · Nov 17, 2026")
    c.drawRightString(W - 48, 29, f"{doc.page:02d} / 50")
    c.restoreState()


def contents():
    entries = []
    for n, title in enumerate(titles, 1):
        if n <= 3:
            continue
        short = re.sub(r"^\d+ ", "", title)
        entries.append(
            Paragraph(
                f'<a href="#page{n}" color="#173C36"><b>{n:02d}</b>  {escape(short)}</a>',
                styles["toc"],
            )
        )
    half = (len(entries) + 1) // 2
    rows = []
    for i in range(half):
        rows.append([entries[i], entries[i + half] if i + half < len(entries) else ""])
    t = Table(rows, colWidths=[WIDTH / 2, WIDTH / 2])
    t.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 16),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return [
        Paragraph("Contents", styles["h1"]),
        Paragraph(
            "Select a section to navigate. Page numbers match this PDF edition.", styles["body"]
        ),
        Spacer(1, 12),
        t,
    ]


def phone_page(page):
    lines = page.strip().splitlines()
    title = lines[0][2:]
    m = re.search(r"!\[([^]]+)\]\(([^)]+)\)\n<!-- image-layout: (.+?) -->", page)
    image = image_flow(m[2], m[3])
    # Keep a phone screenshot at a readable width beside supporting requirements.
    maxh = 520
    maxw = 205
    factor = min(maxw / image.drawWidth, maxh / image.drawHeight)
    image.drawWidth *= factor
    image.drawHeight *= factor
    body = page.replace(lines[0], "", 1).replace(m[0], "", 1)
    content = parse(body)
    tab = Table([[image, content]], colWidths=[220, WIDTH - 220])
    tab.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return [
        Paragraph(inline(title), styles["h1"]),
        tab,
        Spacer(1, 14),
        Paragraph(inline(m[1]), styles["caption"]),
    ]


def measured_height(flowables):
    total = 0
    for f in flowables:
        _, height = f.wrap(WIDTH, HEIGHT)
        total += height + f.getSpaceBefore() + f.getSpaceAfter()
    return total


story = []
layout = []
for n, page in enumerate(pages, 1):
    if n == 3:
        flows = contents()
    elif n in (16, 29):
        flows = phone_page(page)
    elif n == 1:
        flows = parse(page)
        flows[0] = Paragraph("Battery<br/>Timeline", styles["cover"])
        flows.insert(0, Spacer(1, 36))
    else:
        flows = parse(page)
    height = measured_height(flows)
    layout.append(
        {
            "page": n,
            "title": titles[n - 1],
            "measured_height": round(height, 1),
            "available_height": round(HEIGHT, 1),
            "words": len(page.split()),
        }
    )
    if height > HEIGHT - 5:
        print(f"OVERFLOW page {n}: {height:.1f} > {HEIGHT - 5:.1f}")
    story.extend(flows)
    if n < len(pages):
        story.append(PageBreak())
assert all(x["measured_height"] < HEIGHT - 5 for x in layout), (
    "Resolve page overflow before rendering"
)
doc = PRDDoc(
    str(OUTPUT),
    pagesize=A4,
    leftMargin=48,
    rightMargin=48,
    topMargin=74,
    bottomMargin=52,
    title="Battery Timeline Product Requirements Document",
    author="Battery Timeline project",
    subject="Tek-Qubit concept: product requirements and implementation record",
    allowSplitting=1,
)
frame = Frame(48, 52, WIDTH, HEIGHT, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate(id="prd", frames=frame, onPage=chrome)])
doc.build(story)
assert doc.page == 50, f"Expected 50 pages, got {doc.page}"
(DOCS / "prd-layout-check.json").write_text(
    json.dumps({"pages": doc.page, "source_words": len(raw.split()), "layout": layout}, indent=2)
)
print(
    json.dumps(
        {
            "pdf": str(OUTPUT),
            "pages": doc.page,
            "source_words": len(raw.split()),
            "bytes": OUTPUT.stat().st_size,
        }
    )
)
