
from datetime import date
from decimal import Decimal

import pytest

from src.bond.models import (
    Bond,
    DayCountConvention,
    BusinessDayConvention,
)
from src.bond.schedule import generate_cash_flows
from src.market_data.models import MarketQuote
from src.pricing.market_pricer import price_bond_using_market_data


def setup_bond():
    bond = Bond(
        bond_id="BOND001",
        face_value=Decimal("1000"),
        coupon_rate=Decimal("0.08"),
        issue_date=date(2024, 1, 1),
        maturity_date=date(2026, 1, 1),
        coupon_frequency=2,
        day_count=DayCountConvention.ACT_365F,
        business_day_convention=BusinessDayConvention.UNADJUSTED,
    )

    return bond, generate_cash_flows(bond)


def test_price_using_market_quote():
    bond, cash_flows = setup_bond()

    quote = MarketQuote(
        "BOND001",
        date(2024, 4, 1),
        Decimal("0.075"),
        "INR",
        "SAMPLE",
    )

    result = price_bond_using_market_data(
        bond,
        cash_flows,
        date(2024, 4, 1),
        quote,
    )

    assert result.dirty_price > 0
    assert result.clean_price > 0


def test_reject_quote_for_different_bond():
    bond, cash_flows = setup_bond()

    quote = MarketQuote(
        "BOND002",
        date(2024, 4, 1),
        Decimal("0.075"),
    )

    with pytest.raises(ValueError):
        price_bond_using_market_data(
            bond, cash_flows, date(2024, 4, 1), quote
        )


def test_reject_future_market_quote():
    bond, cash_flows = setup_bond()

    quote = MarketQuote(
        "BOND001",
        date(2024, 4, 2),
        Decimal("0.075"),
    )

    with pytest.raises(ValueError):
        price_bond_using_market_data(
            bond, cash_flows, date(2024, 4, 1), quote
        )
