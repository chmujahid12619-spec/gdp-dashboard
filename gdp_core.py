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



def latest_yoy_change(group: pd.DataFrame) -> float | None:
    """Return a true one-year change only when the two latest observations are consecutive."""
    observed = group.dropna(subset=["GDP", "Year"]).sort_values("Year")
    if len(observed) < 2:
        return None
    previous = observed.iloc[-2]
    latest = observed.iloc[-1]
    previous_year = int(previous["Year"])
    latest_year = int(latest["Year"])
    previous_gdp = float(previous["GDP"])
    latest_gdp = float(latest["GDP"])
    if latest_year - previous_year != 1 or previous_gdp <= 0:
        return None
    return (latest_gdp / previous_gdp - 1) * 100

def get_gdp_data(file_path: str, modified_time: float) -> pd.DataFrame:
    """Load and reshape the bundled World Bank CSV."""
    raw = pd.read_csv(file_path)
    required = {"Country Name", "Country Code"}
    missing = required.difference(raw.columns)
    if missing:
        raise ValueError("GDP dataset is missing required columns: " + ", ".join(sorted(missing)))
    year_columns = [
        str(column) for column in raw.columns
        if str(column).isdigit() and len(str(column)) == 4 and 1800 <= int(str(column)) <= 2200
    ]
    if not year_columns:
        raise ValueError("GDP dataset does not contain any four-digit year columns.")
    data = raw.melt(
        id_vars=["Country Name", "Country Code"],
        value_vars=year_columns,
        var_name="Year",
        value_name="GDP",
    )
    data["Year"] = pd.to_numeric(data["Year"], errors="coerce").astype("Int64")
    data["GDP"] = pd.to_numeric(data["GDP"], errors="coerce")
    data = data.dropna(subset=["Country Name", "Country Code", "Year", "GDP"])
    return data[data["GDP"] >= 0].copy()


