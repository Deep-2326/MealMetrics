from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS = [
    ROOT / "README.md",
    *sorted((ROOT / "docs").glob("*.md")),
    *sorted((ROOT / "reports").glob("*.md")),
    *sorted((ROOT / "interview").glob("*.md")),
]


def paragraph_style(name: str, parent: ParagraphStyle, **kwargs: object) -> ParagraphStyle:
    return ParagraphStyle(name=name, parent=parent, **kwargs)


def build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "title": paragraph_style("MMTitle", base["Title"], fontSize=24, leading=30, textColor=colors.HexColor("#121926")),
        "h1": paragraph_style("MMH1", base["Heading1"], fontSize=18, leading=23, textColor=colors.HexColor("#121926")),
        "h2": paragraph_style("MMH2", base["Heading2"], fontSize=14, leading=19, textColor=colors.HexColor("#364152")),
        "body": paragraph_style("MMBody", base["BodyText"], fontSize=9.5, leading=14, textColor=colors.HexColor("#364152")),
        "bullet": paragraph_style("MMBullet", base["BodyText"], fontSize=9.5, leading=14, leftIndent=16, firstLineIndent=-9, textColor=colors.HexColor("#364152")),
        "code": paragraph_style("MMCode", base["Code"], fontName="Courier", fontSize=8, leading=10, textColor=colors.HexColor("#121926")),
    }


def escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def inline_markdown(text: str) -> str:
    text = escape(text)
    parts = text.split("**")
    rebuilt = []
    for index, part in enumerate(parts):
        rebuilt.append(f"<b>{part}</b>" if index % 2 else part)
    text = "".join(rebuilt)
    return text.replace("`", "")


def table_from_rows(rows: list[str]) -> Table:
    parsed = []
    for row in rows:
        cells = [inline_markdown(cell.strip()) for cell in row.strip().strip("|").split("|")]
        parsed.append(cells)
    if len(parsed) > 1 and all(set(cell) <= {"-", " "} for cell in parsed[1]):
        parsed.pop(1)
    table = Table(parsed, hAlign="LEFT", repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef2f6")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#121926")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cdd5df")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                ("LEADING", (0, 0), (-1, -1), 9),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ]
        )
    )
    return table


def markdown_to_flowables(markdown: str) -> list[object]:
    styles = build_styles()
    flowables: list[object] = []
    in_code = False
    code_lines: list[str] = []
    table_rows: list[str] = []

    def flush_code() -> None:
        nonlocal code_lines
        if code_lines:
            flowables.append(Preformatted("\n".join(code_lines), styles["code"]))
            flowables.append(Spacer(1, 8))
            code_lines = []

    def flush_table() -> None:
        nonlocal table_rows
        if table_rows:
            flowables.append(table_from_rows(table_rows))
            flowables.append(Spacer(1, 8))
            table_rows = []

    for line in markdown.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            if in_code:
                flush_code()
                in_code = False
            else:
                flush_table()
                in_code = True
            continue
        if in_code:
            code_lines.append(line)
            continue
        if stripped.startswith("|") and stripped.endswith("|"):
            table_rows.append(stripped)
            continue
        flush_table()
        if not stripped:
            flowables.append(Spacer(1, 6))
        elif stripped.startswith("# "):
            flowables.append(Paragraph(inline_markdown(stripped[2:]), styles["title"]))
            flowables.append(Spacer(1, 10))
        elif stripped.startswith("## "):
            flowables.append(Paragraph(inline_markdown(stripped[3:]), styles["h1"]))
            flowables.append(Spacer(1, 6))
        elif stripped.startswith("### "):
            flowables.append(Paragraph(inline_markdown(stripped[4:]), styles["h2"]))
            flowables.append(Spacer(1, 4))
        elif stripped.startswith("- "):
            flowables.append(Paragraph(f"- {inline_markdown(stripped[2:])}", styles["bullet"]))
        elif stripped[0:3].replace(".", "").isdigit() and ". " in stripped[:5]:
            flowables.append(Paragraph(inline_markdown(stripped), styles["bullet"]))
        elif stripped.startswith("!["):
            flowables.append(Paragraph(f"[Image reference: {inline_markdown(stripped)}]", styles["body"]))
        else:
            flowables.append(Paragraph(inline_markdown(stripped), styles["body"]))
    flush_code()
    flush_table()
    return flowables


def add_footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#697586"))
    canvas.drawString(0.75 * inch, 0.45 * inch, "MealMetrics")
    canvas.drawRightString(7.75 * inch, 0.45 * inch, f"Page {doc.page}")
    canvas.restoreState()


def write_pdf(markdown_path: Path) -> Path:
    pdf_path = markdown_path.with_suffix(".pdf")
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
        title=markdown_path.stem.replace("_", " "),
    )
    flowables = markdown_to_flowables(markdown_path.read_text(encoding="utf-8"))
    doc.build(flowables, onFirstPage=add_footer, onLaterPages=add_footer)
    return pdf_path


def main() -> None:
    for document in DOCUMENTS:
        if document.exists():
            output = write_pdf(document)
            print(output.relative_to(ROOT))


if __name__ == "__main__":
    main()
