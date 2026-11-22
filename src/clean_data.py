import pandas as pd
from src.validation import normalize_column_name

PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"
ENGLISH_DIGITS = "0123456789"
DIGIT_TRANSLATION = str.maketrans(
    PERSIAN_DIGITS + ARABIC_DIGITS,
    ENGLISH_DIGITS + ENGLISH_DIGITS
)


def to_numeric_series(series):
    """Convert Persian/Arabic digit strings and common separators to numbers."""
    values = series.astype("string").str.translate(DIGIT_TRANSLATION)
    values = (
        values.str.replace(",", "", regex=False)
        .str.replace("٬", "", regex=False)
        .str.replace("٫", ".", regex=False)
        .str.replace("ریال", "", regex=False)
        .str.strip()
    )
    return pd.to_numeric(values, errors="coerce")


def clean_data(df, quantity_column="تعداد",
               unit_price_column="مبلغ واحد (ريال)"):
    """
    Clean a copy of the raw data.
    Removes fully empty rows/columns and duplicate rows/columns.
    Rows missing required numeric inputs are excluded from the analysis dataset.
    Returns (cleaned_dataframe, cleaning_log).
    """
    if df is None:
        raise ValueError("Input DataFrame is None.")

    original_shape = df.shape
    log = []

    data = df.copy()
    # Normalize Excel Columns Name
    data.columns = [normalize_column_name(c) for c in data.columns]
    # Normalize Reqiured Column names Too
    quantity_column = normalize_column_name(quantity_column)
    unit_price_column = normalize_column_name(unit_price_column)
    

    before = len(data)
    data = data.dropna(axis=0, how="all")
    log.append(f"Removed {before - len(data)} completely empty row(s).")

    before = len(data.columns)
    data = data.dropna(axis=1, how="all")
    log.append(f"Removed {before - len(data.columns)} completely empty column(s).")

    before = len(data.columns)
    data = data.loc[:, ~data.columns.duplicated()]
    log.append(f"Removed {before - len(data.columns)} duplicate column(s).")

    before = len(data)
    data = data.drop_duplicates()
    log.append(f"Removed {before - len(data)} duplicate row(s).")

    required = [quantity_column, unit_price_column]
    missing_columns = [c for c in required if c not in data.columns]
    if missing_columns:
        raise ValueError(
            "Missing required column(s): " + ", ".join(missing_columns) +
            ". Check the exact Excel header names."
        )

    data[quantity_column] = to_numeric_series(data[quantity_column])
    data[unit_price_column] = to_numeric_series(data[unit_price_column])

    invalid_mask = data[required].isna().any(axis=1)
    invalid_count = int(invalid_mask.sum())
    data = data.loc[~invalid_mask].copy()
    log.append(
        f"Excluded {invalid_count} row(s) with empty or non-numeric "
        "quantity/unit-price values."
    )

    data["price"] = data[quantity_column] * data[unit_price_column]
    data = data.reset_index(drop=True)

    log.append(f"Original shape: {original_shape}; cleaned shape: {data.shape}.")
    return data, log
