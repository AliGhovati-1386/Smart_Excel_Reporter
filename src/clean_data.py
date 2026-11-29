import pandas as pd
from src.validation import standardize_columns

PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"
ENGLISH_DIGITS = "0123456789"
DIGIT_TRANSLATION = str.maketrans(PERSIAN_DIGITS + ARABIC_DIGITS, ENGLISH_DIGITS + ENGLISH_DIGITS)


def to_numeric_series(series):
    values = series.astype("string").str.translate(DIGIT_TRANSLATION)
    values = (values.str.replace(",", "", regex=False)
              .str.replace("٬", "", regex=False)
              .str.replace("٫", ".", regex=False)
              .str.replace("ریال", "", regex=False)
              .str.replace("تومان", "", regex=False)
              .str.strip())
    return pd.to_numeric(values, errors="coerce")


def clean_data(df):
    """Clean data while allowing non-sales spreadsheets to continue through analysis."""
    if df is None:
        raise ValueError("Input DataFrame is None.")

    original_shape = df.shape
    log = []
    data = standardize_columns(df)

    before = len(data)
    data = data.dropna(axis=0, how="all")
    log.append(f"ردیف‌های کاملاً خالی حذف‌شده: {before - len(data):,}")

    before = len(data.columns)
    data = data.dropna(axis=1, how="all")
    log.append(f"ستون‌های کاملاً خالی حذف‌شده: {before - len(data.columns):,}")

    before = len(data.columns)
    data = data.loc[:, ~data.columns.duplicated()]
    log.append(f"ستون‌های تکراری حذف‌شده: {before - len(data.columns):,}")

    before = len(data)
    data = data.drop_duplicates()
    log.append(f"ردیف‌های تکراری حذف‌شده: {before - len(data):,}")

    for numeric_col in ("تعداد", "مبلغ واحد"):
        if numeric_col in data.columns:
            data[numeric_col] = to_numeric_series(data[numeric_col])

    if "تعداد" in data.columns and "مبلغ واحد" in data.columns:
        valid = data["تعداد"].notna() & data["مبلغ واحد"].notna()
        data["price"] = (data["تعداد"] * data["مبلغ واحد"]).where(valid)
        log.append(f"ستون price برای {int(valid.sum()):,} ردیف محاسبه شد؛ {int((~valid).sum()):,} ردیف ورودی ناقص دارد.")
    else:
        missing = [x for x in ("تعداد", "مبلغ واحد") if x not in data.columns]
        log.append("ستون price محاسبه نشد؛ ستون موردنیاز موجود نیست: " + "، ".join(missing))

    data = data.reset_index(drop=True)
    log.append(f"ابعاد اولیه: {original_shape[0]:,} × {original_shape[1]} | ابعاد نهایی: {data.shape[0]:,} × {data.shape[1]}")
    return data, log
