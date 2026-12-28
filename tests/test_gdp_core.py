from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from gdp_core import YEARS, csv_safe_export, get_gdp_data, latest_yoy_change


class GdpCoreTests(unittest.TestCase):
    def test_csv_export_neutralizes_formula_prefixes_without_mutating_source(self):
        source = pd.DataFrame({"Country": ["=1+1", "  @SUM(A1:A2)", "-3", "normal"]})
        exported = csv_safe_export(source)
        self.assertEqual(exported["Country"].tolist(), ["'=1+1", "'  @SUM(A1:A2)", "'-3", "normal"])
        self.assertEqual(source.loc[1, "Country"], "  @SUM(A1:A2)")

    def test_loads_and_normalizes_valid_world_bank_shape(self):
        row = {"Country Name": "Exampleland", "Country Code": "EXM"}
        row.update({year: None for year in YEARS})
        row["1960"] = "1000"
        row["1961"] = "-10"
        row["1962"] = "not available"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "gdp.csv"
            pd.DataFrame([row]).to_csv(path, index=False)
            result = get_gdp_data(str(path), path.stat().st_mtime)
        self.assertEqual(len(result), 1)
        self.assertEqual(int(result.iloc[0]["Year"]), 1960)
        self.assertEqual(float(result.iloc[0]["GDP"]), 1000.0)

    def test_yoy_requires_consecutive_observations_and_positive_base(self):
        consecutive = pd.DataFrame({"Year": [2020, 2021], "GDP": [100.0, 110.0]})
        self.assertAlmostEqual(latest_yoy_change(consecutive), 10.0)
        gap = pd.DataFrame({"Year": [2019, 2021], "GDP": [100.0, 120.0]})
        self.assertIsNone(latest_yoy_change(gap))
        zero_base = pd.DataFrame({"Year": [2020, 2021], "GDP": [0.0, 120.0]})
        self.assertIsNone(latest_yoy_change(zero_base))

    def test_missing_required_columns_raise_clear_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.csv"
            pd.DataFrame([{"Country Name": "Exampleland"}]).to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "missing required columns"):
                get_gdp_data(str(path), path.stat().st_mtime)

    def test_loads_new_year_columns_without_code_changes(self):
        row = {"Country Name": "Exampleland", "Country Code": "EXM", "1960": "1000", "2023": "2500"}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "gdp.csv"
            pd.DataFrame([row]).to_csv(path, index=False)
            result = get_gdp_data(str(path), path.stat().st_mtime)
        self.assertEqual(sorted(result["Year"].astype(int).tolist()), [1960, 2023])
        self.assertEqual(result.loc[result["Year"] == 2023, "GDP"].iloc[0], 2500.0)


if __name__ == "__main__":
    unittest.main()
