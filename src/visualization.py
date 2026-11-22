import pandas as pd
import plotly.express as px


def price_distribution(df):
    return px.histogram(
        df, x="price", nbins=20,
        title="Price distribution",
        labels={"price": "Price"}
    )


def top_values_bar(df, category_column, value_column="price", top_n=10):
    if category_column not in df.columns:
        raise ValueError(f"Column '{category_column}' does not exist.")
    grouped = (
        df.groupby(category_column, dropna=False)[value_column]
        .sum().sort_values(ascending=False).head(top_n)
        .reset_index()
    )
    return px.bar(
        grouped, x=category_column, y=value_column,
        title=f"Top {top_n} by {value_column}",
        labels={category_column: category_column, value_column: value_column}
    )


def quantity_vs_price(df):
    if "تعداد" not in df.columns or "price" not in df.columns:
        raise ValueError("Required columns 'تعداد' and 'price' are missing.")
    return px.scatter(
        df, x="تعداد", y="price",
        title="Quantity vs. total price",
        labels={"تعداد": "Quantity", "price": "Total price"}
    )
