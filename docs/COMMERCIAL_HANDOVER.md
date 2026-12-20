# Commercial Technical Handover — World GDP Dashboard

## Product summary
A Streamlit analytics dashboard for comparing GDP (current US$) series from the bundled World Bank dataset. It supports country selection, year ranges, rankings, nominal growth calculations, and CSV exports.

## Delivery and runtime
- Runtime: Python 3.10+ and Streamlit.
- Start: install `requirements.txt`, then run `streamlit run streamlit_app.py`.
- Main files: `streamlit_app.py`, `gdp_core.py`, `data/gdp_data.csv`, and `tests/`.
- The bundled dataset is static and currently ends in 2022. The app does not provide a live World Bank feed, forecasting, PPP, per-capita, or inflation-adjusted real GDP analysis.
- YoY change is shown only for consecutive calendar-year observations; gaps are not mislabelled as annual growth.

## Data and analytical boundary
GDP (current US$) is nominal and can change due to prices and exchange rates. Regional aggregates overlap with their member economies. Users should not interpret nominal dollar changes as real economic growth.

## Verification and licensing
Automated Python tests, compile checks, and dependency auditing are configured in GitHub Actions. The repository is currently public and the code is under Apache License 2.0. This is not an exclusive proprietary codebase; do not promise exclusive rights in a sale. Confirm the World Bank dataset's applicable attribution and data-use terms separately before redistributing the bundled dataset.

## Commercial handover checklist
- Agree on a data-refresh owner and update cadence.
- Add source metadata, data versioning, and reproducible refresh instructions before live analytics use.
- Validate country/aggregate selection rules and missing-data behavior.
- Confirm the intended analytical definitions with the buyer.
- Review third-party package and dataset terms.

**Maturity:** reproducible analytics prototype using a bundled historical dataset; not a live economic data service.
