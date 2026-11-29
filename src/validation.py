import re
import unicodedata


def normalize_column_name(name):
    name = unicodedata.normalize("NFKC", str(name))
    name = name.replace("ي", "ی").replace("ك", "ک")
    name = name.replace("\u200c", " ").replace("\u200f", "").replace("\ufeff", "")
    name = re.sub(r"[\u200e\u202a-\u202e\u2066-\u2069]", "", name)
    name = re.sub(r"\s+", " ", name).strip().lower()
    return name


ALIASES = {
    "تعداد": {
        "تعداد", "مقدار", "quantity", "qty", "count", "units", "number of units", "unit count"
    },
    "مبلغ واحد": {
        "مبلغ واحد (ریال)", "مبلغ واحد(ریال)", "مبلغ واحد", "قیمت واحد", "قیمت", "مبلغ",
        "unit price", "unit_price", "price per unit", "price", "amount", "unit amount", "rate"
    },
    "تاریخ": {"تاریخ", "تاریخ فاکتور", "date", "invoice date", "order date", "created at"},
    "شماره فاکتور": {"شماره فاکتور", "شماره صورتحساب", "invoice", "invoice id", "invoice number", "order id", "order number"},
    "نام کالا": {"نام کالا", "محصول", "نام محصول", "product", "product name", "item", "item name"},
    "دسته‌بندی": {"دسته بندی", "دسته‌بندی", "گروه کالا", "category", "product category"},
    "نام مشتری": {"نام مشتری", "مشتری", "customer", "customer name", "client", "client name"},
    "استان": {"استان", "شهر", "منطقه", "province", "city", "region", "state"},
    "روش پرداخت": {"روش پرداخت", "پرداخت", "payment", "payment method", "payment type"},
}


def standardize_columns(df):
    """Rename common Persian/English headers to stable canonical names."""
    result = df.copy()
    normalized_aliases = {
        canonical: {normalize_column_name(x) for x in aliases}
        for canonical, aliases in ALIASES.items()
    }
    rename = {}
    for col in result.columns:
        normalized = normalize_column_name(col)
        for canonical, aliases in normalized_aliases.items():
            if normalized in aliases:
                rename[col] = canonical
                break
    result = result.rename(columns=rename)

    # Merge duplicate aliases without discarding populated values.
    if result.columns.duplicated().any():
        merged = {}
        for col in dict.fromkeys(result.columns):
            same = result.loc[:, result.columns == col]
            merged[col] = same.bfill(axis=1).iloc[:, 0] if same.shape[1] > 1 else same.iloc[:, 0]
        import pandas as pd
        result = pd.DataFrame(merged, index=result.index)
    return result


def validate(df, required_columns=None):
    """Return non-blocking warnings; missing sales inputs do not stop other analysis."""
    if df is None:
        return ["فایلی برای بررسی دریافت نشده است."]
    if df.empty:
        return ["فایل بارگذاری‌شده فاقد ردیف داده است."]

    warnings = []
    if "تعداد" not in df.columns:
        warnings.append("ستون «تعداد» پیدا نشد؛ تحلیل‌های وابسته به تعداد و محاسبه price در دسترس نخواهند بود.")
    if "مبلغ واحد" not in df.columns:
        warnings.append("ستون «مبلغ واحد» پیدا نشد؛ برای محاسبه price به ستونی مانند مبلغ واحد، قیمت یا Unit Price نیاز است.")
    if "تعداد" in df.columns:
        missing = df["تعداد"].isna() | df["تعداد"].astype("string").str.strip().eq("")
        if missing.any():
            warnings.append(f"در ستون تعداد {int(missing.sum()):,} مقدار خالی وجود دارد.")
    if "مبلغ واحد" in df.columns:
        missing = df["مبلغ واحد"].isna() | df["مبلغ واحد"].astype("string").str.strip().eq("")
        if missing.any():
            warnings.append(f"در ستون مبلغ واحد {int(missing.sum()):,} مقدار خالی وجود دارد.")
    return warnings
