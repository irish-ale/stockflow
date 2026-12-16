import os
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import LongTable, Paragraph, SimpleDocTemplate, Spacer, TableStyle


def save_report(path: str, title: str, details: str, headers: list, rows: list, summary: str) -> None:
    fonts = Path(os.environ["WINDIR"]) / "Fonts"
    pdfmetrics.registerFont(TTFont("Arial", str(fonts / "arial.ttf")))
    pdfmetrics.registerFont(TTFont("ArialBold", str(fonts / "arialbd.ttf")))

    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=A4, title=title, leftMargin=28, rightMargin=28,
                                 topMargin=36, bottomMargin=36)
    heading = ParagraphStyle("title", fontName="ArialBold", fontSize=15, leading=18, spaceAfter=10)
    text = ParagraphStyle("text", fontName="Arial", fontSize=10, leading=13)
    header = ParagraphStyle("header", fontName="ArialBold", fontSize=8, leading=10)
    cell = ParagraphStyle("cell", fontName="Arial", fontSize=8, leading=10)

    columns = []
    widths = []
    for name in headers:
        columns.append(Paragraph(escape(name), header))
        if name in ("Наименование", "Покупатель"):
            widths.append(145)
        elif name == "Ед.":
            widths.append(34)
        else:
            widths.append(67)

    scale = (document.width - 12) / sum(widths)
    for index in range(len(widths)):
        widths[index] *= scale

    data = [columns]
    for row in rows:
        cells = []
        for value in row:
            cells.append(Paragraph(escape(value), cell))
        data.append(cells)

    table = LongTable(data, colWidths=widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#cdcdcd")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#595959")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4)
    ]))

    content = [Paragraph(escape(title), heading), Paragraph(escape(details).replace("    ", "  |  "), text), Spacer(1, 12),
               table, Spacer(1, 12), Paragraph(escape(summary).replace("    ", "  |  "), text)]

    document.build(content)
    Path(path).write_bytes(buffer.getvalue())
