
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


def test_bond_price_is_positive():
    bond, cash_flows = setup_bond()

    result = calculate_bond_price(
        bond, cash_flows, date(2024, 4, 1), Decimal("0.08")
    )

    assert result.dirty_price > 0
    assert result.clean_price > 0


def test_dirty_price_equals_clean_plus_accrued():
    bond, cash_flows = setup_bond()

    result = calculate_bond_price(
        bond, cash_flows, date(2024, 4, 1), Decimal("0.08")
    )

    assert result.dirty_price == (
        result.clean_price + result.accrued_interest
    )


def test_accrued_interest_is_positive():
    bond, cash_flows = setup_bond()

    result = calculate_bond_price(
        bond, cash_flows, date(2024, 4, 1), Decimal("0.08")
    )

    assert result.accrued_interest > 0


def test_higher_yield_means_lower_price():
    bond, cash_flows = setup_bond()

    low_yield = calculate_bond_price(
        bond, cash_flows, date(2024, 4, 1), Decimal("0.04")
    )

    high_yield = calculate_bond_price(
        bond, cash_flows, date(2024, 4, 1), Decimal("0.12")
    )

    assert high_yield.dirty_price < low_yield.dirty_price


def test_price_per_100_is_calculated():
    bond, cash_flows = setup_bond()

    result = calculate_bond_price(
        bond, cash_flows, date(2024, 4, 1), Decimal("0.08")
    )

    expected = (
        result.clean_price / bond.face_value
    ) * Decimal("100")

    assert result.price_per_100 == expected


def test_no_future_cash_flows_after_maturity():
    bond, cash_flows = setup_bond()

    result = calculate_bond_price(
        bond, cash_flows, date(2026, 1, 2), Decimal("0.08")
    )

    assert result.dirty_price == Decimal("0")
    assert result.clean_price == Decimal("0")


def test_invalid_compounding_frequency():
    bond, cash_flows = setup_bond()

    with pytest.raises(ValueError):
        calculate_bond_price(
            bond,
            cash_flows,
            date(2024, 4, 1),
            Decimal("0.08"),
            compounding_frequency=0,
        )


def test_invalid_market_yield():
    bond, cash_flows = setup_bond()

    with pytest.raises(ValueError):
        calculate_bond_price(
            bond,
            cash_flows,
            date(2024, 4, 1),
            Decimal("-2"),
        )
