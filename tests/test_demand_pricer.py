
from datetime import date
from decimal import Decimal

import pytest

from src.bond.models import (
    Bond,
    DayCountConvention,
    BusinessDayConvention,
)
from src.bond.schedule import generate_cash_flows
from src.analytics.demand import DemandModel
from src.analytics.demand_pricer import estimate_bond_demand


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


def setup_demand_model():
    return DemandModel(
        reference_price=Decimal("100"),
        reference_quantity=Decimal("1000"),
        elasticity=Decimal("-2"),
    )


def test_demand_is_calculated_from_bond_price():
    bond, cash_flows = setup_bond()

    result = estimate_bond_demand(
        bond,
        cash_flows,
        date(2024, 4, 1),
        Decimal("0.08"),
        setup_demand_model(),
    )

    assert result.estimated_quantity > 0


def test_higher_yield_increases_estimated_demand():
    bond, cash_flows = setup_bond()
    model = setup_demand_model()

    low_yield_result = estimate_bond_demand(
        bond, cash_flows, date(2024, 4, 1),
        Decimal("0.04"), model
    )

    high_yield_result = estimate_bond_demand(
        bond, cash_flows, date(2024, 4, 1),
        Decimal("0.12"), model
    )

    # Higher yield means lower bond price and therefore higher
    # estimated demand under our downward-sloping demand model.
    assert high_yield_result.estimated_quantity > (
        low_yield_result.estimated_quantity
    )


def test_invalid_yield_is_rejected():
    bond, cash_flows = setup_bond()

    with pytest.raises(ValueError):
        estimate_bond_demand(
            bond,
            cash_flows,
            date(2024, 4, 1),
            Decimal("-2"),
            setup_demand_model(),
        )
