from io import BytesIO
import streamlit as st
import pandas as pd

from src.load_data import load_data
from src.validation import standardize_columns, validate
from src.clean_data import clean_data
from src.analyze import create_report, numeric_summary
from src.visualization import main_overview_chart, quantity_distribution, category_donut, top_values_bar, quantity_vs_price
from src.export_excel import export_excel
from src.export_pdf import export_pdf

st.set_page_config(page_title="Smart Excel Reporter", page_icon="📊", layout="wide")
st.title("📊 Smart Excel Reporter")
st.caption("هوشمندسازی ورود داده، پاک‌سازی، تحلیل و تهیه گزارش اکسل")


@st.cache_data(show_spinner=False, max_entries=5)
def process_uploaded_file(file_bytes, filename, header_row):
    """Cache the expensive data pipeline so Streamlit reruns do not repeat it."""
    buffer = BytesIO(file_bytes)
    buffer.name = filename
    raw = load_data(buffer, header=header_row)
    raw = standardize_columns(raw)
    warnings = validate(raw)
    cleaned, log = clean_data(raw)
    report = create_report(cleaned)
    return raw, cleaned, warnings, log, report


uploaded_file = st.sidebar.file_uploader("بارگذاری فایل Excel یا CSV", type=["xlsx", "xls", "csv"])
header_row = st.sidebar.number_input("شماره ردیف عنوان ستون‌ها", min_value=1, value=1, step=1)

if uploaded_file is None:
    st.info("برای شروع، فایل Excel یا CSV را از نوار کناری بارگذاری کنید.")
    st.stop()

file_bytes = uploaded_file.getvalue()

try:
    with st.spinner("در حال پردازش و تحلیل فایل..."):
        raw_df, cleaned_df, warnings, cleaning_log, report = process_uploaded_file(
            file_bytes, uploaded_file.name, int(header_row) - 1
        )
except Exception as exc:
    st.error(f"پردازش فایل با خطا مواجه شد: {exc}")
    st.stop()

if cleaned_df.empty:
    st.error("پس از پاک‌سازی، داده قابل استفاده‌ای باقی نمانده است.")
    st.stop()

st.caption(f"{len(raw_df):,} ردیف ورودی | {len(cleaned_df):,} ردیف پس از پاک‌سازی")

with st.expander("پیش‌نمایش داده خام", expanded=False):
    st.dataframe(raw_df.head(100), use_container_width=True)

st.subheader("۱. اعتبارسنجی داده‌ها")
if warnings:
    for warning in warnings:
        st.warning(warning)
else:
    st.success("بررسی اولیه ستون‌ها و داده‌ها انجام شد.")

st.subheader("۲. پاک‌سازی داده‌ها")
for item in cleaning_log:
    st.write(f"✓ {item}")
with st.expander("مشاهده پیش‌نمایش داده پاک‌سازی‌شده"):
    st.dataframe(cleaned_df.head(100), use_container_width=True)

st.subheader("۳. داشبورد مدیریتی")
kpi_items = [
    ("تعداد رکوردها", f"{report.get('row_count', 0):,}"),
    ("تعداد ستون‌ها", f"{report.get('column_count', 0):,}"),
    ("مجموع فروش", f"{report['total']:,.0f} ریال" if "total" in report else "قابل محاسبه نیست"),
    ("میانگین مبلغ هر ردیف", f"{report['average']:,.0f} ریال" if "average" in report else "قابل محاسبه نیست"),
    ("مجموع تعداد کالا", f"{report['total_quantity']:,.0f}" if "total_quantity" in report else "ناموجود"),
    ("میانگین تعداد", f"{report['average_quantity']:,.1f}" if "average_quantity" in report else "ناموجود"),
    ("تعداد کالاهای متمایز", f"{report['unique_products']:,}" if "unique_products" in report else "ناموجود"),
    ("تعداد مشتریان متمایز", f"{report['unique_customers']:,}" if "unique_customers" in report else "ناموجود"),
    ("تعداد فاکتورهای متمایز", f"{report['unique_invoices']:,}" if "unique_invoices" in report else "ناموجود"),
    ("مقادیر خالی", f"{report.get('missing_values', 0):,}"),
    ("ردیف‌های تکراری باقی‌مانده", f"{report.get('duplicate_count', 0):,}"),
    ("ستون‌های عددی", f"{report.get('numeric_columns', 0):,}"),
]
for start in range(0, len(kpi_items), 4):
    cols = st.columns(4)
    for col, (label, value) in zip(cols, kpi_items[start:start + 4]):
        col.metric(label, value)

st.subheader("۴. تحلیل تصویری")
chart_col1, chart_col2 = st.columns(2)
with chart_col1:
    st.plotly_chart(main_overview_chart(cleaned_df), use_container_width=True)
with chart_col2:
    st.plotly_chart(quantity_distribution(cleaned_df), use_container_width=True)

categorical_columns = cleaned_df.select_dtypes(include=["object", "string", "category"]).columns.tolist()
if categorical_columns:
    chart_col3, chart_col4 = st.columns(2)
    with chart_col3:
        category_choice = st.selectbox("انتخاب ستون برای مشاهده سهم دسته‌ها", categorical_columns)
        st.plotly_chart(category_donut(cleaned_df, category_choice), use_container_width=True)
    with chart_col4:
        ranking_col = st.selectbox("انتخاب ستون برای رتبه‌بندی پرتکرارترین مقادیر", categorical_columns, key="ranking_col")
        st.plotly_chart(top_values_bar(cleaned_df, ranking_col), use_container_width=True)

if "price" in cleaned_df.columns and "تعداد" in cleaned_df.columns:
    with st.expander("تحلیل تکمیلی فروش"):
        st.plotly_chart(quantity_vs_price(cleaned_df), use_container_width=True)

with st.expander("جزئیات آماری"):
    st.json(report)
    st.dataframe(numeric_summary(cleaned_df), use_container_width=True)

st.subheader("۵. دریافت گزارش‌ها")
try:
    excel_bytes = export_excel(cleaned_df, report, cleaning_log)
    pdf_bytes = export_pdf(report, cleaning_log)
    download_col1, download_col2 = st.columns(2)
    with download_col1:
        st.download_button("📥 دریافت گزارش Excel", data=excel_bytes, file_name="Smart_Excel_Report.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)
    with download_col2:
        st.download_button("📥 دریافت گزارش PDF", data=pdf_bytes, file_name="Smart_Excel_Report.pdf",
                           mime="application/pdf", use_container_width=True)
    st.success("تحلیل با موفقیت انجام شد و گزارش‌ها آماده دریافت هستند.")
except Exception as exc:
    st.error(f"ساخت گزارش با خطا مواجه شد: {exc}")
