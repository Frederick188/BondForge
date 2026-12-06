
import csv
from datetime import date
from decimal import Decimal

import pytest

from src.market_data.models import MarketQuote
from src.market_data.loader import (
    load_market_data,
    get_market_quote,
)


def create_csv(path, rows):
    headers = [
        "bond_id",
        "as_of_date",
        "market_yield",
        "currency",
        "source",
    ]

    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def test_load_market_data(tmp_path):
    path = tmp_path / "market.csv"

    create_csv(path, [{
        "bond_id": "BOND001",
        "as_of_date": "2026-12-04",
        "market_yield": "0.075",
        "currency": "INR",
        "source": "SAMPLE",
    }])

    quotes = load_market_data(path)

    assert len(quotes) == 1
    assert quotes[0].market_yield == Decimal("0.075")


def test_market_yield_is_decimal():
    quote = MarketQuote(
        "BOND001",
        date(2026, 12, 4),
        "0.075",
    )

    assert isinstance(quote.market_yield, Decimal)


def test_invalid_market_yield():
    with pytest.raises(Exception):
        MarketQuote(
            "BOND001",
            date(2026, 12, 4),
            "NaN",
        )


def test_empty_bond_id():
    with pytest.raises(ValueError):
        MarketQuote(
            "",
            date(2026, 12, 4),
            "0.075",
        )


def test_select_latest_quote():
    quotes = [
        MarketQuote("BOND001", date(2026, 12, 2), "0.07"),
        MarketQuote("BOND001", date(2026, 12, 4), "0.075"),
    ]

    result = get_market_quote(
        "BOND001",
        date(2026, 12, 4),
        quotes,
    )

    assert result.market_yield == Decimal("0.075")


def test_future_quote_is_not_selected():
    quotes = [
        MarketQuote("BOND001", date(2026, 12, 5), "0.08"),
    ]

    with pytest.raises(ValueError):
        get_market_quote(
            "BOND001",
            date(2026, 12, 4),
            quotes,
        )


def test_quote_for_another_bond_is_not_selected():
    quotes = [
        MarketQuote("BOND002", date(2026, 12, 4), "0.08"),
    ]

    with pytest.raises(ValueError):
        get_market_quote(
            "BOND001",
            date(2026, 12, 4),
            quotes,
        )


def test_stale_quote_is_rejected():
    quotes = [
        MarketQuote("BOND001", date(2026, 11, 1), "0.075"),
    ]

    with pytest.raises(ValueError):
        get_market_quote(
            "BOND001",
            date(2026, 12, 4),
            quotes,
            max_age_days=7,
        )


def test_duplicate_bond_date_is_rejected(tmp_path):
    path = tmp_path / "market.csv"

    row = {
        "bond_id": "BOND001",
        "as_of_date": "2026-12-04",
        "market_yield": "0.075",
        "currency": "INR",
        "source": "SAMPLE",
    }

    create_csv(path, [row, row])

    with pytest.raises(ValueError):
        load_market_data(path)


def test_invalid_csv_headers_are_rejected(tmp_path):
    path = tmp_path / "market.csv"
    path.write_text("bond_id,market_yield\nBOND001,0.075")

    with pytest.raises(ValueError):
        load_market_data(path)
