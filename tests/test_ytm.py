
from datetime import date
from decimal import Decimal

import pytest

from src.bond.models import (
    Bond,
    DayCountConvention,
    BusinessDayConvention,
)
from src.bond.schedule import generate_cash_flows
from src.pricing.engine import calculate_bond_price
from src.pricing.ytm import calculate_ytm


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

    cash_flows = generate_cash_flows(bond)

    return bond, cash_flows


def test_ytm_recovers_known_yield():
    bond, cash_flows = setup_bond()
    valuation_date = date(2024, 4, 1)
    known_yield = Decimal("0.08")

    market_price = calculate_bond_price(
        bond, cash_flows, valuation_date, known_yield
    ).clean_price

    result = calculate_ytm(
        bond, cash_flows, valuation_date, market_price
    )

    assert abs(result.yield_to_maturity - known_yield) < Decimal("0.000001")


def test_discount_bond_has_yield_above_coupon():
    bond, cash_flows = setup_bond()

    result = calculate_ytm(
        bond,
        cash_flows,
        date(2024, 4, 1),
        Decimal("900"),
    )

    assert result.yield_to_maturity > bond.coupon_rate


def test_premium_bond_has_yield_below_coupon():
    bond, cash_flows = setup_bond()

    result = calculate_ytm(
        bond,
        cash_flows,
        date(2024, 4, 1),
        Decimal("1100"),
    )

    assert result.yield_to_maturity < bond.coupon_rate


def test_calculated_price_matches_market_price():
    bond, cash_flows = setup_bond()
    valuation_date = date(2024, 4, 1)

    market_price = Decimal("950")

    result = calculate_ytm(
        bond, cash_flows, valuation_date, market_price
    )

    difference = abs(
        result.calculated_clean_price - market_price
    )

    assert difference <= Decimal("0.000001")


def test_ytm_returns_iteration_count():
    bond, cash_flows = setup_bond()

    result = calculate_ytm(
        bond, cash_flows, date(2024, 4, 1), Decimal("950")
    )

    assert result.iterations > 0
    assert result.iterations <= 200


def test_invalid_market_price():
    bond, cash_flows = setup_bond()

    with pytest.raises(ValueError):
        calculate_ytm(
            bond, cash_flows, date(2024, 4, 1), Decimal("0")
        )


def test_invalid_tolerance():
    bond, cash_flows = setup_bond()

    with pytest.raises(ValueError):
        calculate_ytm(
            bond,
            cash_flows,
            date(2024, 4, 1),
            Decimal("950"),
            price_tolerance=Decimal("0"),
        )


def test_no_future_cash_flows():
    bond, cash_flows = setup_bond()

    with pytest.raises(ValueError):
        calculate_ytm(
            bond,
            cash_flows,
            date(2026, 1, 2),
            Decimal("950"),
        )
