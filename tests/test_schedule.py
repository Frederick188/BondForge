
from datetime import date
from decimal import Decimal

from src.bond.models import (
    Bond,
    DayCountConvention,
    BusinessDayConvention,
)
from src.bond.schedule import (
    add_months,
    adjust_business_day,
    generate_cash_flows,
)


def create_test_bond(**kwargs):
    defaults = {
        "bond_id": "BOND001",
        "face_value": Decimal("1000"),
        "coupon_rate": Decimal("0.08"),
        "issue_date": date(2024, 1, 1),
        "maturity_date": date(2026, 1, 1),
        "coupon_frequency": 2,
        "day_count": DayCountConvention.ACT_365F,
        "business_day_convention": BusinessDayConvention.UNADJUSTED,
    }
    defaults.update(kwargs)
    return Bond(**defaults)


def test_semiannual_schedule_has_four_payments():
    bond = create_test_bond()

    cash_flows = generate_cash_flows(bond)

    assert len(cash_flows) == 4


def test_coupon_dates_are_correct():
    bond = create_test_bond()

    cash_flows = generate_cash_flows(bond)

    assert cash_flows[0].accrual_end == date(2024, 7, 1)
    assert cash_flows[1].accrual_end == date(2025, 1, 1)
    assert cash_flows[2].accrual_end == date(2025, 7, 1)
    assert cash_flows[3].accrual_end == date(2026, 1, 1)


def test_final_payment_includes_principal():
    bond = create_test_bond()

    cash_flows = generate_cash_flows(bond)

    assert cash_flows[-1].principal_amount == Decimal("1000")


def test_non_final_payments_have_no_principal():
    bond = create_test_bond()

    cash_flows = generate_cash_flows(bond)

    for flow in cash_flows[:-1]:
        assert flow.principal_amount == Decimal("0")


def test_coupon_amount_is_positive():
    bond = create_test_bond()

    cash_flows = generate_cash_flows(bond)

    for flow in cash_flows:
        assert flow.coupon_amount > Decimal("0")


def test_add_months_handles_short_months():
    result = add_months(date(2024, 1, 31), 1)

    assert result == date(2024, 2, 29)


def test_end_of_month_schedule():
    result = add_months(date(2024, 1, 31), 1, True)

    assert result == date(2024, 2, 29)


def test_following_business_day_adjustment():
    result = adjust_business_day(
        date(2026, 1, 3),
        BusinessDayConvention.FOLLOWING,
    )

    assert result == date(2026, 1, 5)


def test_modified_following_adjustment():
    result = adjust_business_day(
        date(2026, 1, 31),
        BusinessDayConvention.MODIFIED_FOLLOWING,
    )

    assert result == date(2026, 1, 30)


def test_holiday_is_adjusted():
    holiday = {date(2026, 1, 5)}

    result = adjust_business_day(
        date(2026, 1, 5),
        BusinessDayConvention.FOLLOWING,
        holiday,
    )

    assert result == date(2026, 1, 6)
