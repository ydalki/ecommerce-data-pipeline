import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from clean_data import transform  # noqa: E402


@pytest.fixture
def raw_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "InvoiceNo": ["536365", "536366", "536367", "536368"],
            "StockCode": ["85123A", "71053", "84406B", "22423"],
            "Description": ["HEART HOLDER", "METAL LANTERN", None, "CAKE STAND"],
            "Quantity": [6, -2, 3, 4],
            "InvoiceDate": [
                "12/1/2010 8:26", "12/1/2010 8:28", "12/1/2010 8:34", "not-a-date",
            ],
            "UnitPrice": [2.55, 3.39, 4.10, 0],
            "CustomerID": [17850, 17850, None, 13047],
            "Country": ["United Kingdom", "United Kingdom", "France", "United Kingdom"],
        }
    )


def test_drops_rows_missing_customer_id(raw_df):
    result = transform(raw_df)
    assert result["customer_id"].notnull().all()


def test_drops_rows_missing_description(raw_df):
    result = transform(raw_df)
    assert not result["description"].isnull().any()
    assert "84406B" not in result["stock_code"].values


def test_drops_negative_or_zero_quantity(raw_df):
    result = transform(raw_df)
    assert (result["quantity"] > 0).all()


def test_drops_zero_or_negative_unit_price(raw_df):
    result = transform(raw_df)
    assert (result["unit_price"] > 0).all()


def test_drops_unparseable_dates(raw_df):
    result = transform(raw_df)
    assert result["invoice_date"].notnull().all()


def test_computes_total_amount(raw_df):
    result = transform(raw_df)
    row = result[result["stock_code"] == "85123A"].iloc[0]
    assert row["total_amount"] == pytest.approx(6 * 2.55)


def test_renames_columns_to_snake_case(raw_df):
    result = transform(raw_df)
    expected_columns = {
        "invoice_no", "stock_code", "description", "quantity",
        "invoice_date", "unit_price", "customer_id", "country", "total_amount",
    }
    assert expected_columns.issubset(set(result.columns))


def test_only_valid_row_survives(raw_df):
    # Bu fixture'da tum kurallari gecen tek satir 536365
    result = transform(raw_df)
    assert list(result["invoice_no"]) == ["536365"]
