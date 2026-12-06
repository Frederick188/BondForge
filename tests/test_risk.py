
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
from src.analytics.risk import (
    calculate_bond_risk,
    estimate_price_change,
)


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


def test_dirty_price_is_positive():
    bond, cash_flows = setup_bond()

    result = calculate_bond_risk(
        bond, cash_flows, date(2024, 4, 1), Decimal("0.08")
    )

    assert result.dirty_price > 0


def test_macaulay_duration_is_positive():
    bond, cash_flows = setup_bond()

    result = calculate_bond_risk(
        bond, cash_flows, date(2024, 4, 1), Decimal("0.08")
    )

    assert result.macaulay_duration > 0


def test_modified_duration_is_positive():
    bond, cash_flows = setup_bond()

    result = calculate_bond_risk(
        bond, cash_flows, date(2024, 4, 1), Decimal("0.08")
    )

    assert result.modified_duration > 0


def test_convexity_is_positive():
    bond, cash_flows = setup_bond()

    result = calculate_bond_risk(
        bond, cash_flows, date(2024, 4, 1), Decimal("0.08")
    )

    assert result.convexity > 0


def test_modified_duration_below_macaulay_for_positive_yield():
    bond, cash_flows = setup_bond()

    result = calculate_bond_risk(
        bond, cash_flows, date(2024, 4, 1), Decimal("0.08")
    )

    assert result.modified_duration < result.macaulay_duration


def test_risk_price_matches_pricing_engine():
    bond, cash_flows = setup_bond()
    valuation_date = date(2024, 4, 1)
    market_yield = Decimal("0.08")

    risk = calculate_bond_risk(
        bond, cash_flows, valuation_date, market_yield
    )

    pricing = calculate_bond_price(
        bond, cash_flows, valuation_date, market_yield
    )

    assert abs(risk.dirty_price - pricing.dirty_price) < Decimal("0.000001")


def test_positive_yield_change_estimates_price_decrease():
    result = estimate_price_change(
        Decimal("4.5"),
        Decimal("25"),
        Decimal("0.01"),
    )

    assert result < 0


def test_negative_yield_change_estimates_price_increase():
    result = estimate_price_change(
        Decimal("4.5"),
        Decimal("25"),
        Decimal("-0.01"),
    )

    assert result > 0


def test_invalid_compounding_frequency():
    bond, cash_flows = setup_bond()

    with pytest.raises(ValueError):
        calculate_bond_risk(
            bond,
            cash_flows,
            date(2024, 4, 1),
            Decimal("0.08"),
            compounding_frequency=0,
        )


def test_no_future_cash_flows():
    bond, cash_flows = setup_bond()

    with pytest.raises(ValueError):
        calculate_bond_risk(
            bond,
            cash_flows,
            date(2026, 1, 2),
            Decimal("0.08"),
        )
