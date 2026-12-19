from __future__ import annotations

from pathlib import Path

import pandas as pd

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


