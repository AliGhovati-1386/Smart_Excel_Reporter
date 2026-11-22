from pathlib import Path
import pandas as pd


def load_data(file, sheet_name=0, header=0):
    """Load an uploaded or local Excel/CSV file into a DataFrame."""
    filename = getattr(file, "name", str(file))
    suffix = Path(filename).suffix.lower()

    if suffix == ".csv":
        # Try common encodings; Excel CSV files may be UTF-8-SIG or Windows Persian.
        last_error = None
        for encoding in ("utf-8-sig", "utf-8", "cp1256"):
            try:
                if hasattr(file, "seek"):
                    file.seek(0)
                return pd.read_csv(file, encoding=encoding, header=header)
            except UnicodeDecodeError as exc:
                last_error = exc
        raise ValueError(f"Could not decode CSV file: {last_error}")

    if suffix in (".xlsx", ".xls"):
        if hasattr(file, "seek"):
            file.seek(0)
        return pd.read_excel(file, sheet_name=sheet_name, header=header)

    raise ValueError("Unsupported file type. Please upload .xlsx, .xls, or .csv.")
