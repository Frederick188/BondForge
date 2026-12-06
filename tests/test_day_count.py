
from datetime import date
from decimal import Decimal

import pytest

from src.bond.models import DayCountConvention
from src.bond.day_count import (
    year_fraction,
    calculate_interest
)


def test_act_365f():
    result = year_fraction(
        date(2024, 1, 1),
        date(2024, 3, 1),
        DayCountConvention.ACT_365F
    )

    assert result == Decimal(60) / Decimal(365)


def test_act_360():
    result = year_fraction(
        date(2024, 1, 1),
        date(2024, 3, 1),
        DayCountConvention.ACT_360
    )

    assert result == Decimal(60) / Decimal(360)


def test_act_act_leap_year():
    result = year_fraction(
        date(2024, 1, 1),
        date(2024, 3, 1),
        DayCountConvention.ACT_ACT
    )

    assert result == Decimal(60) / Decimal(366)


def test_act_act_across_years():
    result = year_fraction(
        date(2023, 12, 31),
        date(2024, 1, 2),
        DayCountConvention.ACT_ACT
    )

    expected = (
        Decimal(1) / Decimal(365)
        + Decimal(1) / Decimal(366)
    )

    assert result == expected


def test_thirty_360_us():
    result = year_fraction(
        date(2024, 1, 1),
        date(2024, 3, 1),
        DayCountConvention.THIRTY_360_US
    )

    assert result == Decimal(60) / Decimal(360)


def test_thirty_e_360():
    result = year_fraction(
        date(2024, 1, 1),
        date(2024, 3, 1),
        DayCountConvention.THIRTY_E_360
    )

    assert result == Decimal(60) / Decimal(360)


def test_same_dates():
    result = year_fraction(
        date(2024, 1, 1),
        date(2024, 1, 1),
        DayCountConvention.ACT_365F
    )

    assert result == Decimal(0)


def test_reverse_dates():
    result = year_fraction(
        date(2024, 3, 1),
        date(2024, 1, 1),
        DayCountConvention.ACT_365F
    )

    assert result == -(Decimal(60) / Decimal(365))


def test_interest_calculation():
    interest = calculate_interest(
        Decimal("1000"),
        Decimal("0.08"),
        date(2024, 1, 1),
        date(2024, 3, 1),
        DayCountConvention.ACT_360
    )

    assert abs(
        interest - Decimal("13.33333333333333333333333333")
    ) <= Decimal("0.00000000000000000000000001")


def test_invalid_convention():
    with pytest.raises(ValueError):
        year_fraction(
            date(2024, 1, 1),
            date(2024, 3, 1),
            "INVALID"
        )
def test_us_30_360_february_month_end():
    result = year_fraction(
        date(2024, 2, 29),
        date(2024, 3, 31),
        DayCountConvention.THIRTY_360_US
    )

    assert result == Decimal(30) / Decimal(360)


def test_european_30_360_month_end():
    result = year_fraction(
        date(2024, 1, 31),
        date(2024, 2, 29),
        DayCountConvention.THIRTY_E_360
    )

    assert result == Decimal(29) / Decimal(360)