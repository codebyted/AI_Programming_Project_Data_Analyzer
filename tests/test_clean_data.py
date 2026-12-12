from pathlib import Path

import pandas as pd
import pytest

from app import clean_data

REPO = Path(__file__).resolve().parents[1]


def test_fills_missing_values_and_drops_duplicates():
    df = pd.DataFrame({"a": [1.0, None, 3.0, 3.0], "b": ["x", None, "y", "y"]})

    out = clean_data(df)

    assert out.isna().sum().sum() == 0
    assert len(out) == 3


def test_converts_text_numbers_and_dates_but_keeps_text():
    df = pd.DataFrame({
        "price": ["10", "20.5", "30"],
        "when": ["2024-01-05", "2024-02-10", "2024-03-15"],
        "name": ["Ann", "Ben", "Cy"],
    })

    out = clean_data(df)

    assert pd.api.types.is_numeric_dtype(out["price"])
    assert pd.api.types.is_datetime64_any_dtype(out["when"])
    assert not pd.api.types.is_numeric_dtype(out["name"])
    assert not pd.api.types.is_datetime64_any_dtype(out["name"])


def test_does_not_modify_the_input():
    df = pd.DataFrame({"a": [1.0, None]})
    clean_data(df)
    assert df["a"].isna().sum() == 1


@pytest.mark.parametrize("csv_name", sorted(p.name for p in REPO.glob("*.csv")))
def test_cleans_every_bundled_sample_dataset(csv_name):
    df = pd.read_csv(REPO / csv_name)

    out = clean_data(df)

    assert len(out) <= len(df)
    assert list(out.columns) == list(df.columns)
