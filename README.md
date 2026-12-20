# World GDP Dashboard

An interactive Streamlit dashboard for exploring the World Bank GDP (current US$) dataset bundled in `data/gdp_data.csv`.

## Features
- Select a year range from the years available in the CSV (1960–2022).
- Select multiple countries/economies.
- Compare available GDP observations over time.
- Show each selected economy's latest available observation within the selected range.
- Export the selected countries and year range as CSV.
- Rank the selected economies by latest available GDP in the chosen period.
- Compare latest observed year-over-year nominal change and period CAGR where valid.
- Export the GDP comparison table as CSV.
- Neutralize spreadsheet formula-like prefixes in text cells of both CSV exports without altering the displayed analysis data.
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
- Growth rates are nominal current-US-dollar comparisons; they are not inflation-adjusted real growth rates. Missing years are not interpolated.
- Values are nominal current US dollars and should not be interpreted as real GDP growth without accounting for price and exchange-rate changes.
- The CSV includes regional aggregates as well as individual economies. Avoid selecting an aggregate together with its member economies when interpreting totals, because those series overlap.

## Attribution
Review the dataset's source metadata and license before redistributing it.

## Growth methodology

The latest year-over-year change is reported only when the two latest available observations are consecutive calendar years and the earlier GDP value is positive. A multi-year gap caused by missing data is not presented as annual growth. Period CAGR uses the actual elapsed year span between the first and latest observations.

## Commercial handover

For technical due diligence, delivery boundaries, configuration requirements, and open production-readiness items, see the [Commercial technical handover](docs/COMMERCIAL_HANDOVER.md).

## Security reporting

For responsible vulnerability disclosure and secret-handling guidance, see [SECURITY.md](SECURITY.md).
