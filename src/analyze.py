import pandas as pd


def create_report(df):
    """Calculate general KPIs and sales KPIs when their source columns exist."""
    if df is None or df.empty:
        raise ValueError("There is no data to analyze.")

    report = {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_count": int(df.duplicated().sum()),
        "numeric_columns": int(len(df.select_dtypes(include="number").columns)),
        "categorical_columns": int(len(df.select_dtypes(include=["object", "string", "category"]).columns)),
    }

    if "price" in df.columns:
        prices = pd.to_numeric(df["price"], errors="coerce").dropna()
        if not prices.empty:
            report.update({
                "total": float(prices.sum()),
                "average": float(prices.mean()),
                "median_price": float(prices.median()),
                "max_price": float(prices.max()),
                "min_price": float(prices.min()),
                "std_price": float(prices.std(ddof=1)) if len(prices) > 1 else 0.0,
            })

    if "تعداد" in df.columns:
        qty = pd.to_numeric(df["تعداد"], errors="coerce").dropna()
        if not qty.empty:
            report["total_quantity"] = float(qty.sum())
            report["average_quantity"] = float(qty.mean())

    if "نام کالا" in df.columns:
        report["unique_products"] = int(df["نام کالا"].nunique(dropna=True))
    elif "دسته‌بندی" in df.columns:
        report["unique_products"] = int(df["دسته‌بندی"].nunique(dropna=True))

    if "نام مشتری" in df.columns:
        report["unique_customers"] = int(df["نام مشتری"].nunique(dropna=True))

    if "شماره فاکتور" in df.columns:
        report["unique_invoices"] = int(df["شماره فاکتور"].nunique(dropna=True))

    if "تاریخ" in df.columns:
        dates = pd.to_datetime(df["تاریخ"], errors="coerce")
        report["valid_dates"] = int(dates.notna().sum())
        if dates.notna().any():
            report["date_range"] = f"{dates.min().date()} تا {dates.max().date()}"

    return report


def numeric_summary(df):
    numeric = df.select_dtypes(include="number")
    if numeric.empty:
        return pd.DataFrame()
    return numeric.describe().T.reset_index(names="column")
