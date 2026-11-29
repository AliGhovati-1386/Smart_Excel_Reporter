# Smart Excel Reporter

A Streamlit app for uploading Excel/CSV files, validating and cleaning data, exploring KPIs and charts, and exporting Excel/PDF summaries.

## Features
- Excel (`.xlsx`, `.xls`) and CSV upload
- Automatic Persian/English column-name recognition (for example `تعداد` / `Quantity` and `مبلغ واحد` / `Price`)
- Non-blocking warnings when sales columns are missing; general analysis remains available
- Duplicate and empty row/column cleanup
- Automatic `price = quantity × unit price` calculation when both inputs exist
- KPI dashboard, categorical analysis, date trend, quantity distribution and optional sales charts
- Excel and PDF report export
- Cached processing to avoid repeating the full pipeline on normal Streamlit reruns

## Run locally
```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

## Deploy
Deploy `app.py` from the `main` branch using Streamlit Community Cloud. Every commit pushed to the connected branch triggers an app update.

## Expected optional sales headers
- Quantity: `تعداد`, `Quantity`, `Qty`, `Count`
- Unit price: `مبلغ واحد`, `مبلغ واحد (ریال)`, `قیمت`, `مبلغ`, `Unit Price`, `Price`, `Amount`

If either input is missing, the app displays a warning and continues with analyses that do not depend on sales totals.
