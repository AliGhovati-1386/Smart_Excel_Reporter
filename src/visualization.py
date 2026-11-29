import pandas as pd
import plotly.express as px


def _empty_chart(message):
    import plotly.graph_objects as go
    fig = go.Figure()
    fig.add_annotation(text=message, x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False)
    fig.update_layout(title="نمودار در دسترس نیست", template="plotly_white", height=360)
    return fig


def main_overview_chart(df):
    """Choose a useful main chart that does not depend on the calculated price field."""
    if "تاریخ" in df.columns:
        dates = pd.to_datetime(df["تاریخ"], errors="coerce")
        valid = dates.notna()
        if valid.any():
            trend = dates[valid].dt.to_period("M").astype(str).value_counts().sort_index().rename_axis("ماه").reset_index(name="تعداد رکورد")
            return px.line(trend, x="ماه", y="تعداد رکورد", markers=True, title="روند تعداد فاکتورها در طول زمان")
    for col in ("دسته‌بندی", "نام کالا", "روش پرداخت", "استان"):
        if col in df.columns:
            counts = df[col].fillna("نامشخص").value_counts().head(12).rename_axis(col).reset_index(name="تعداد")
            return px.bar(counts, x=col, y="تعداد", title=f"توزیع رکوردها بر اساس {col}")
    return px.histogram(df, x=df.columns[0], title=f"توزیع داده‌ها بر اساس {df.columns[0]}")


def quantity_distribution(df):
    if "تعداد" not in df.columns:
        return _empty_chart("برای این نمودار به ستون تعداد نیاز است")
    return px.histogram(df, x="تعداد", nbins=25, title="توزیع تعداد اقلام در فاکتورها")


def category_donut(df, column):
    if column not in df.columns:
        return _empty_chart("ستون انتخاب‌شده وجود ندارد")
    counts = df[column].fillna("نامشخص").value_counts().head(10).rename_axis(column).reset_index(name="تعداد")
    return px.pie(counts, names=column, values="تعداد", hole=0.48, title=f"سهم گروه‌های {column}")


def top_values_bar(df, category_column, value_column=None, top_n=10):
    if category_column not in df.columns:
        return _empty_chart(f"ستون {category_column} وجود ندارد")
    if value_column and value_column in df.columns:
        grouped = df.groupby(category_column, dropna=False)[value_column].sum().nlargest(top_n).reset_index()
        return px.bar(grouped, x=category_column, y=value_column, title=f"۱۰ مورد برتر بر اساس {value_column}")
    counts = df[category_column].fillna("نامشخص").value_counts().head(top_n).rename_axis(category_column).reset_index(name="تعداد")
    return px.bar(counts, x=category_column, y="تعداد", title=f"۱۰ مقدار پرتکرار در {category_column}")


def quantity_vs_price(df):
    if "تعداد" not in df.columns or "price" not in df.columns:
        return _empty_chart("برای این نمودار به ستون‌های تعداد و مبلغ محاسبه‌شده نیاز است")
    plot_df = df[["تعداد", "price"]].dropna()
    if len(plot_df) > 5000:
        plot_df = plot_df.sample(5000, random_state=42)
    return px.scatter(plot_df, x="تعداد", y="price", title="رابطه تعداد اقلام و مبلغ کل (حداکثر ۵٬۰۰۰ نمونه)", opacity=0.65)
