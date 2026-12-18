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
    data=filtered.to_csv(index=False).encode("utf-8-sig"),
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

st.caption(
    "Source: World Bank GDP (current US$), indicator NY.GDP.MKTP.CD, as distributed in the "
    "repository CSV. Values may be missing for some economies or years. This dashboard does "
    "not fetch live data or forecast GDP."
)
