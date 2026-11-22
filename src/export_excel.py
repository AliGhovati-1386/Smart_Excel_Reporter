from io import BytesIO
import pandas as pd
from openpyxl.styles import Font, PatternFill, Alignment


def export_excel(cleaned_df, report, cleaning_log=None):
    """Build a formatted multi-sheet Excel workbook in memory."""
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        cleaned_df.to_excel(writer, sheet_name="Cleaned Data", index=False)
        pd.DataFrame(
            [{"Metric": key, "Value": value} for key, value in report.items()]
        ).to_excel(writer, sheet_name="Summary", index=False)
        pd.DataFrame({"Cleaning log": cleaning_log or []}).to_excel(
            writer, sheet_name="Cleaning Log", index=False
        )

        for worksheet in writer.book.worksheets:
            worksheet.freeze_panes = "A2"
            worksheet.auto_filter.ref = worksheet.dimensions
            for cell in worksheet[1]:
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", fgColor="245A78")
                cell.alignment = Alignment(horizontal="center")
            for column_cells in worksheet.columns:
                max_length = max(
                    (len(str(cell.value)) if cell.value is not None else 0)
                    for cell in column_cells
                )
                worksheet.column_dimensions[column_cells[0].column_letter].width = min(
                    max(max_length + 2, 12), 40
                )

    output.seek(0)
    return output.getvalue()
