import pandas as pd
import re
import unicodedata

REQUIRED_COLUMNS =["مبلغ واحد (ريال)","تعداد"]


def normalize_column_name(name):
    """Normalize whitespace and common Arabic/Persian letter variants and whitespace."""
    name = unicodedata.normalize("NFKC",str(name))
    #"normalize Arabic and Persian"
    name = name.replace("ي", "ی")
    name = name.replace("ك", "ک")
 #normalize invisible characters
    name = name.replace("\u200c", " ")
    name = name.replace("\u200f", "")
    name = name.replace("\ufeff", "")
    name = re.sub(r"[\u200e\u200f\u202a-\u202e\u2066-\u2069]","", name)

#normalize whitespace and line breaks
    name = re.sub(r"\s+"," ",name).strip()
    return name

def validate(df, required_columns=None):
    """Return a list of human-readable validation errors."""
    required_columns = required_columns or REQUIRED_COLUMNS
    errors = []

    if df is None:
        return ["No DataFrame was supplied."]
    if df.empty:
        return ["The uploaded file contains no data rows."]

    normalized = [normalize_column_name(c) for c in df.columns]
    if len(normalized) != len(set(normalized)):
        errors.append("Some column names become duplicated after normalization.")

    available = set(normalized)
    for column in required_columns:
        normalized_required = normalize_column_name(column)
        if normalized_required not in available:
            errors.append(f"Required column is missing: {column}")

    if errors:
        return errors

    work = df.copy()
    work.columns = normalized

    for column in required_columns:
        col = normalize_column_name(column)
        missing = work[col].isna() | work[col].astype("string").str.strip().eq("")

    return errors
