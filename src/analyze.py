import pandas as pd


def create_report(df):
    """Calculate core KPIs and descriptive statistics from cleaned data."""
    if df is None or df.empty:
        raise ValueError("There is no cleaned data to analyze.")
    if "price" not in df.columns:
        raise ValueError("Column 'price' is missing. Run clean_data first.")

    prices = pd.to_numeric(df["price"], errors="coerce").dropna()
    if prices.empty:
        raise ValueError("No valid numeric values were found in 'price'.")

    report = {
        "total": float(prices.sum()),
        "average": float(prices.mean()),
        "max_price": float(prices.max()),
        "min_price": float(prices.min()),
        "median_price": float(prices.median()),
        "std_price": float(prices.std(ddof=1)) if len(prices) > 1 else 0.0,
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_count": int(df.duplicated().sum()),
    }

    if "تعداد" in df.columns:
        report["total_quantity"] = float(
            pd.to_numeric(df["تعداد"], errors="coerce").sum()
        )

    return report


def numeric_summary(df):
    """Return descriptive statistics for every numeric column."""
    numeric = df.select_dtypes(include="number")
    if numeric.empty:
        return pd.DataFrame()
    return numeric.describe().T.reset_index(names="column")
