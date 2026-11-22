from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def export_pdf(report, cleaning_log=None):
    """
    Generate a concise PDF summary.
    Labels are English to ensure compatibility with ReportLab's built-in fonts.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=36, leftMargin=36, topMargin=40, bottomMargin=36
    )
    styles = getSampleStyleSheet()
    story = [
        Paragraph("Excel Reporter - Analysis Summary", styles["Title"]),
        Spacer(1, 16),
    ]

    rows = [["Metric", "Value"]]
    for key, value in report.items():
        if isinstance(value, float):
            value = f"{value:,.2f}"
        rows.append([str(key), str(value)])

    table = Table(rows, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#245A78")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#EEF3F6")]),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(table)

    if cleaning_log:
        story.extend([Spacer(1, 18), Paragraph("Cleaning Log", styles["Heading2"])])
        for item in cleaning_log:
            story.append(Paragraph(str(item), styles["BodyText"]))
            story.append(Spacer(1, 4))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
