# World GDP Dashboard

An interactive Streamlit dashboard for exploring the World Bank GDP (current US$) dataset bundled in `data/gdp_data.csv`.

## Features
- Select a year range from the years available in the CSV (1960–2022).
- Select multiple countries/economies.
- Compare available GDP observations over time.
- Show each selected economy's latest available observation within the selected range.
- Export the selected countries and year range as CSV.
- Handle missing observations without inventing values.

## Data
The bundled CSV uses the World Bank indicator **GDP (current US$)**, code `NY.GDP.MKTP.CD`. It is a static repository dataset, not a live API feed. Its latest included year is 2022. Some observations are missing; the app omits missing values rather than estimating them.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

On Windows, activate the environment with `.venv\\Scripts\\activate`.

## Limitations
- No live refresh, forecasting, inflation adjustment, purchasing-power-parity conversion or per-capita calculation.
- Values are nominal current US dollars and should not be interpreted as real GDP growth without accounting for price and exchange-rate changes.
- The CSV includes regional aggregates as well as individual economies.

## Attribution
Review the dataset's source metadata and license before redistributing it.
