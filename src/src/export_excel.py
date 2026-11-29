from io import BytesIO
import pandas as pd


def export_excel(cleaned_df, report, cleaning_log=None):
    """Create a formatted workbook efficiently with XlsxWriter."""
    output = BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        cleaned_df.to_excel(writer, sheet_name="Cleaned Data", index=False)
        pd.DataFrame([{"Metric": key, "Value": value} for key, value in report.items()]).to_excel(
            writer, sheet_name="Summary", index=False
        )
        pd.DataFrame({"Cleaning log": cleaning_log or []}).to_excel(
            writer, sheet_name="Cleaning Log", index=False
        )

        workbook = writer.book
        header_format = workbook.add_format({"bold": True, "font_color": "white", "bg_color": "#245A78", "align": "center"})
        summary_frame = pd.DataFrame([{"Metric": key, "Value": value} for key, value in report.items()])
        log_frame = pd.DataFrame({"Cleaning log": cleaning_log or []})
        for sheet_name, frame in (("Cleaned Data", cleaned_df), ("Summary", summary_frame), ("Cleaning Log", log_frame)):
            worksheet = writer.sheets[sheet_name]
            worksheet.freeze_panes(1, 0)
            worksheet.autofilter(0, 0, max(len(frame), 1), max(len(frame.columns) - 1, 0))
            for col_num, column_name in enumerate(frame.columns):
                worksheet.write(0, col_num, column_name, header_format)
                # Estimate widths from headers and a small sample, avoiding a full 50k-row scan.
                sample = frame[column_name].head(300).astype(str) if len(frame) else pd.Series([], dtype=str)
                sample_width = int(sample.str.len().max()) if not sample.empty else 0
                width = min(max(len(str(column_name)) + 3, sample_width + 2, 12), 32)
                worksheet.set_column(col_num, col_num, width)

    output.seek(0)
    return output.getvalue()
