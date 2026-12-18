from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="World GDP | Economic Intelligence", page_icon="🌍", layout="wide")
st.markdown("""
<style>
:root{color-scheme:dark}
.stApp{background:linear-gradient(180deg,#101713 0%,#151c18 52%,#101713 100%);color:#edf1e9}
[data-testid="stHeader"]{background:rgba(16,23,19,.9)}
.block-container{max-width:1480px;padding-top:2rem;padding-bottom:3rem}
h1,h2,h3{color:#f0eee5!important;letter-spacing:-.025em}
[data-testid="stMetric"]{background:#1b251e;border:1px solid #3b4a3d;border-radius:14px;padding:16px 18px}
[data-testid="stMetricLabel"]{color:#b8c4b7}
[data-testid="stMetricValue"]{color:#e6cf98}
[data-testid="stDataFrame"],[data-testid="stTable"]{border:1px solid #3b4a3d;border-radius:12px;overflow:hidden}
.stDownloadButton>button{border:1px solid #b99b5b;background:#d8bd83;color:#172018;border-radius:9px;font-weight:700}
.stDownloadButton>button:hover{border-color:#f0dca7;background:#ead6a6;color:#101810}
[data-baseweb="slider"] [role="slider"]{background:#e1c88f}
hr{border-color:#39463b}
.stCaption{color:#aab7a8}
</style>
""",unsafe_allow_html=True)
st.title("World GDP Dashboard")

st.caption(
    "Explore the World Bank GDP (current US$) dataset bundled with this repository. "
    "The included CSV covers 1960–2022; missing observations are not estimated."
)

DATA_FILE = Path(__file__).parent / "data" / "gdp_data.csv"
YEARS = [str(year) for year in range(1960, 2023)]


def csv_safe_export(frame: pd.DataFrame) -> pd.DataFrame:
    """Neutralize spreadsheet formula prefixes in exported text cells."""
    safe = frame.copy()
    text_columns = safe.select_dtypes(include=["object", "string"]).columns
    for column in text_columns:
        safe[column] = safe[column].map(
            lambda value: "'" + value
            if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@"))
            else value
        )
    return safe


@st.cache_data
def get_gdp_data(file_path: str, modified_time: float) -> pd.DataFrame:
    """Load and reshape the bundled World Bank CSV."""
    raw = pd.read_csv(file_path)
    required = {"Country Name", "Country Code", *YEARS}
    missing = required.difference(raw.columns)
    if missing:
        raise ValueError("GDP dataset is missing required columns: " + ", ".join(sorted(missing)))
    data = raw.melt(
        id_vars=["Country Name", "Country Code"],
        value_vars=YEARS,
        var_name="Year",
        value_name="GDP",
    )
    data["Year"] = pd.to_numeric(data["Year"], errors="coerce").astype("Int64")
    data["GDP"] = pd.to_numeric(data["GDP"], errors="coerce")
    data = data.dropna(subset=["Country Name", "Country Code", "Year", "GDP"])
    return data[data["GDP"] >= 0].copy()


try:
    gdp_df = get_gdp_data(str(DATA_FILE), DATA_FILE.stat().st_mtime)
except (OSError, ValueError, pd.errors.ParserError) as exc:
    st.error("Could not load the GDP dataset: " + str(exc))
    st.stop()

if gdp_df.empty:
    st.warning("The bundled dataset contains no usable GDP observations.")
    st.stop()

min_year, max_year = int(gdp_df["Year"].min()), int(gdp_df["Year"].max())
from_year, to_year = st.slider("Select year range", min_value=min_year, max_value=max_year, value=(min_year, max_year))

country_options = gdp_df[["Country Code", "Country Name"]].drop_duplicates().sort_values("Country Name")
country_labels = dict(zip(country_options["Country Code"], country_options["Country Name"]))
defaults = [code for code in ["DEU", "FRA", "GBR", "BRA", "MEX", "JPN"] if code in country_labels]
selected_codes = st.multiselect(
    "Countries / economies", options=list(country_labels), default=defaults,
    format_func=lambda code: country_labels[code] + " (" + code + ")",
)
if not selected_codes:
    st.info("Select at least one country or economy to display the charts.")
    st.stop()

filtered = gdp_df[
    gdp_df["Country Code"].isin(selected_codes) & gdp_df["Year"].between(from_year, to_year)
].copy()

st.subheader("GDP over time (" + str(from_year) + "–" + str(to_year) + ")")
st.download_button(
    "Export selected GDP observations (CSV)",
    data=csv_safe_export(filtered).to_csv(index=False).encode("utf-8-sig"),
    file_name="gdp-selected-observations.csv",
    mime="text/csv",
    disabled=filtered.empty,
    help="Downloads only the selected countries and year range.",
)
if filtered.empty:
    st.warning("No GDP observations are available for the selected countries and years.")
else:
    st.line_chart(filtered, x="Year", y="GDP", color="Country Name", y_label="GDP (current US$)")

st.subheader("Latest available GDP within the selected range")
latest_rows = (
    filtered.sort_values("Year").groupby("Country Code", as_index=False).tail(1).sort_values("GDP", ascending=False)
)
if latest_rows.empty:
    st.info("No values are available for the current selection.")
else:
    cols = st.columns(3)
    for index, row in enumerate(latest_rows.itertuples(index=False)):
        with cols[index % len(cols)]:
            st.metric(
                label=str(row[0]) + " — " + str(row[1]),
                value="$" + format(row.GDP, ",.0f"),
                delta="Latest year: " + str(int(row.Year)),
                delta_color="off",
            )
    st.dataframe(
        latest_rows[["Country Name", "Country Code", "Year", "GDP"]].rename(
            columns={"Year": "Latest year", "GDP": "GDP (current US$)"}
        ),
        use_container_width=True, hide_index=True,
    )

st.subheader("Nominal GDP growth and comparison")
growth_rows = []
for code, group in filtered.sort_values("Year").groupby("Country Code"):
    group = group.dropna(subset=["GDP", "Year"]).sort_values("Year")
    if group.empty:
        continue
    first = group.iloc[0]
    last = group.iloc[-1]
    span = int(last["Year"] - first["Year"])
    cagr = ((float(last["GDP"]) / float(first["GDP"])) ** (1 / span) - 1) * 100 if span > 0 and float(first["GDP"]) > 0 and float(last["GDP"]) >= 0 else None
    annual = group["GDP"].pct_change(fill_method=None) * 100
    last_yoy = annual.iloc[-1] if len(annual) > 1 else None
    growth_rows.append({
        "Country / economy": str(last["Country Name"]),
        "Code": str(code),
        "First year": int(first["Year"]),
        "First GDP (US$)": float(first["GDP"]),
        "Latest year": int(last["Year"]),
        "Latest GDP (US$)": float(last["GDP"]),
        "Latest YoY change (%)": None if pd.isna(last_yoy) else float(last_yoy),
        "Nominal CAGR (%)": cagr,
        "Observed years": int(len(group)),
    })

growth_df = pd.DataFrame(growth_rows)
if growth_df.empty:
    st.info("No comparable GDP observations are available for the selected range.")
else:
    growth_df = growth_df.sort_values("Latest GDP (US$)", ascending=False)
    top_ten = growth_df.head(10)
    left, right = st.columns(2)
    with left:
        st.markdown("**Largest economies by latest available observation**")
        st.bar_chart(top_ten, x="Country / economy", y="Latest GDP (US$)")
    with right:
        st.markdown("**Nominal compound annual growth rate**")
        cagr_view = growth_df.dropna(subset=["Nominal CAGR (%)"]).sort_values("Nominal CAGR (%)", ascending=False).head(10)
        if cagr_view.empty:
            st.info("At least two positive-start observations are required for CAGR.")
        else:
            st.bar_chart(cagr_view, x="Country / economy", y="Nominal CAGR (%)")
    st.dataframe(
        growth_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "First GDP (US$)": st.column_config.NumberColumn(format="$%.0f"),
            "Latest GDP (US$)": st.column_config.NumberColumn(format="$%.0f"),
            "Latest YoY change (%)": st.column_config.NumberColumn(format="%.2f%%"),
            "Nominal CAGR (%)": st.column_config.NumberColumn(format="%.2f%%"),
        },
    )
    st.download_button(
        "Export GDP comparison and growth table (CSV)",
        data=csv_safe_export(growth_df).to_csv(index=False).encode("utf-8-sig"),
        file_name="gdp-growth-comparison.csv",
        mime="text/csv",
    )
    st.caption("YoY change compares adjacent observed years in the filtered series. CAGR uses the first and latest available observations in the selected range; gaps are not interpolated.")

st.caption(
    "Source: World Bank GDP (current US$), indicator NY.GDP.MKTP.CD, as distributed in the "
    "repository CSV. Values may be missing for some economies or years. This dashboard does "
    "not fetch live data or forecast GDP."
)
