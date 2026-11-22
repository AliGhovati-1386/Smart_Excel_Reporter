import streamlit as st
import pandas as pd
import re
import unicodedata

def normalize_columns_name(name):
    name = unicodedata.normalize("NFKC",str(name))
    name = name.replace("ي", "ی")
    name = name.replace("ك", "ک")
    name = name.replace("\u200c", " ")
    name = name.replace("\u200f", "")
    name = name.replace("\ufeff", "")

    name = re.sub(r"\s+"," ",name).strip()
    return name

from src.load_data import load_data
from src.validation import validate, normalize_column_name
from src.clean_data import clean_data
from src.analyze import create_report, numeric_summary
from src.visualization import (price_distribution, quantity_vs_price, top_values_bar)
from src.export_excel import export_excel
from src.export_pdf import export_pdf


# page configuration  

st.set_page_config(
    page_title="Smart Excel Reporter",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Smart Excel Reporter")
st.caption("Upload, validate, clean, analyze and export your spreadsheet.")


#sidebar  -  file upload



uploaded_file = st.sidebar.file_uploader(
    "Upload Excel or CSV",
    type=["xlsx", "xls", "csv"]
)

header_row = st.sidebar.number_input(
    "Header row (1-based)", min_value=1, value=1, step=1
)


# stop if no file uploaded


if uploaded_file is None:
    st.info("Upload an Excel or CSV file from the sidebar to begin.")
    st.stop()


# 1-load data

try:
    raw_df = load_data(uploaded_file, header=int(header_row) - 1)
    
except Exception as exc:
    st.error(f"Could not read the file: {exc}")
    st.stop()

if raw_df is None or raw_df.empty:
    st.error("the uploaded file is empty")
    st.stop()

raw_df.columns = [normalize_column_name(col) for col in raw_df.columns]

st.subheader("1. Raw data preview")
st.write(f"Rows: {raw_df.shape[0]} | Columns: {raw_df.shape[1]}")
st.dataframe(raw_df.head(100), use_container_width=True)


# 2-data validation

st.subheader("2. Data Validation")

try:
    errors = validate(raw_df)
    if errors:
        st.warning("Validation found issues. Review them before using the cleaned data.")
        for error in errors:
            st.write(f"- {error}")
        st.stop()
    else:
        st.success("Required columns and basic validation checks passed.")

except Exception as exc:
    st.error(f"Data validation failed: {exc}")
    st.write("Check the header row and exact names of the required columns.")
    st.stop()


# 3-data cleaning 

st.subheader("3. Data Cleaning")

try:
    cleaned_df , cleaning_log = clean_data(raw_df)
                                           
except Exception as exc:
    st.error(f"Data cleaning failed:{exc}")
    st.stop()

if cleaned_df is None or cleaned_df.empty:
    st.error("no valid data remains after cleaning")
    st.stop()

for item in cleaning_log:
    st.write(f"✔️{item}")

st.dataframe(
    cleaned_df.head(100),
    use_container_width=True
)

# 4_ data analysis

st.subheader("4. Data Analysis")

try:
    report = create_report(cleaned_df)

except Exception as exc:
    st.error(f"Analysis failed: {exc}")
    st.stop()

# 5_KPI Dashboard 

st.subheader("5. Interactive Dashboard")

col1,col2,col3,col4 = st.columns(4)

col1.metric( "Total Sales", f"{report.get('total' ,0):,.0f}")

col2.metric("Average Sales", f"{report.get('average', 0):,.2f}")

col3.metric("Rows Analyzed", f"{report.get('row_count',0):,}")

col4.metric("Total Quantity", f"{report.get('total_quantity',0):,.0f}")


# 6_Data Visualization

st.subheader("6. Data Visualization")

chart_col1,chart_col2 = st.columns(2)

with chart_col1:
    st.plotly_chart( price_distribution(cleaned_df),use_container_width=True)

with chart_col2:
    st.plotly_chart( quantity_vs_price(cleaned_df),use_container_width=True)


# 7-Categorical Analysis 

categorical_column = cleaned_df.select_dtypes(
    include=["object","string","category"]).columns.tolist()

if categorical_column:
    selected_category = st.selectbox("choose a category for analysi", categorical_column)

    try:
        st.plotly_chart(
            top_values_bar(
                cleaned_df,
                selected_category
            ),
            use_container_width=True
        )

    except Exception as exc:
        st.warning(f"could not build category chart: {exc}")


# 8_detailed analysis

with st.expander("Detailed Analysis Metric"):
    st.json(report)

    st.dataframe(
        numeric_summary(cleaned_df),use_container_width=True
    )


# 9_export reports

st.subheader("7. Download Reports")

try:
    excel_bytes = export_excel(
        cleaned_df,
        report,
        cleaning_log
    )

    pdf_bytes = export_pdf(
        report,
        cleaning_log
    )

    download_col1, download_col2 = st.columns(2)
    with download_col1:
        st.download_button("📥 Download Excel Report",data = excel_bytes,
                           file_name="Excel_report.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                           use_container_width=True)

    with download_col2:
        st.download_button("📥 Download PDF Report", data = pdf_bytes,
                           file_name="Excel Report.pdf",
                           mime="application/pdf",
                           use_container_width=True)
except Exception as exc:
    st.error(f"Report export failed: {exc}")
else:
    st.success("Analysis completed. Your reports are ready to download.")
    