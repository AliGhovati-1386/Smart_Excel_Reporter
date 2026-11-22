# Smart Excel Reporter

A modular Python project for uploading Excel/CSV files, validating and cleaning data,
calculating KPIs, showing an interactive Streamlit dashboard, and exporting Excel/PDF reports.

## Setup

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

Run the web app:
```bash
streamlit run app.py
```

## Expected input columns

By default, the input file must contain these exact columns:

- `تعداد`
- `مبلغ واحد (ریال)`

If your Excel headers differ, update `REQUIRED_COLUMNS` in `src/validation.py`
and the default arguments in `src/clean_data.py`.

## Header row

The sidebar lets you select which row contains the column names. The default is row 1.
If your workbook has two title rows before the real headers, choose row 3.

## Cleaning behavior

- Completely empty rows and columns are removed.
- Duplicate column names and duplicate rows are removed.
- Persian and Arabic digits are converted to numeric values.
- Rows with missing or non-numeric quantity or unit price are excluded from the
  analysis dataset and recorded in the cleaning log.
- `price` is calculated as quantity × unit price.

The original uploaded file is not modified.


## Deploy on Streamlit Community Cloud

1. Upload the contents of this project folder to a GitHub repository.
2. Open https://share.streamlit.io/ and sign in with GitHub.
3. Choose the repository and its default branch.
4. Set the main file path to `app.py`.
5. Deploy the app.

The app reads uploaded files in memory and does not modify the original workbook.
Do not commit private spreadsheets, credentials, `.env` files, or Streamlit secrets.
