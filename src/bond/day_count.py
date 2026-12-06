
from datetime import date
from decimal import Decimal

from src.bond.models import DayCountConvention


def actual_days(start_date: date, end_date: date) -> int:
    """Calculate actual calendar days between two dates."""
    return (end_date - start_date).days


def is_last_day_of_february(value: date) -> bool:
    """Check whether a date is the last day of February."""
    return value.month == 2 and (
        value.day == 29 if (
            value.year % 400 == 0 or
            (value.year % 4 == 0 and value.year % 100 != 0)
        ) else value.day == 28
    )


def act_act_isda(start_date: date, end_date: date) -> Decimal:
    """
    Actual/Actual ISDA convention.

    Splits the period across calendar years and
    divides each portion by 365 or 366.
    """
    if start_date == end_date:
        return Decimal("0")

    total = Decimal("0")
    current = start_date

    while current < end_date:
        next_year = (
            date(current.year + 1, 1, 1)
            if current.year < end_date.year
            else end_date
        )
        period_end = min(next_year, end_date)

        days = (period_end - current).days

        denominator = (
            366 if (
                current.year % 400 == 0 or
                (current.year % 4 == 0 and current.year % 100 != 0)
            ) else 365
        )

        total += Decimal(days) / Decimal(denominator)
        current = period_end

    return total


def thirty_360_us(start_date: date, end_date: date) -> Decimal:
    """US/NASD 30/360 convention."""

    d1 = start_date.day
    d2 = end_date.day

    start_feb_end = is_last_day_of_february(start_date)
    end_feb_end = is_last_day_of_february(end_date)

    if start_feb_end:
        d1 = 30

    if end_feb_end and start_feb_end:
        d2 = 30

    if d2 == 31 and d1 >= 30:
        d2 = 30

    if d1 == 31:
        d1 = 30

    days = (
        360 * (end_date.year - start_date.year)
        + 30 * (end_date.month - start_date.month)
        + (d2 - d1)
    )

    return Decimal(days) / Decimal(360)


def thirty_e_360(start_date: date, end_date: date) -> Decimal:
    """European 30E/360 convention."""

    d1 = min(start_date.day, 30)
    d2 = min(end_date.day, 30)

    days = (
        360 * (end_date.year - start_date.year)
        + 30 * (end_date.month - start_date.month)
        + (d2 - d1)
    )

    return Decimal(days) / Decimal(360)


def year_fraction(
    start_date: date,
    end_date: date,
    convention: DayCountConvention
) -> Decimal:
    """
    Calculate year fraction according to the selected
    financial day-count convention.
    """

    if end_date < start_date:
        return -year_fraction(
            end_date, start_date, convention
        )

    convention = DayCountConvention(convention)

    days = actual_days(start_date, end_date)

    if convention == DayCountConvention.ACT_365F:
        return Decimal(days) / Decimal(365)

    elif convention == DayCountConvention.ACT_360:
        return Decimal(days) / Decimal(360)

    elif convention == DayCountConvention.ACT_ACT:
        return act_act_isda(start_date, end_date)

    elif convention == DayCountConvention.THIRTY_360_US:
        return thirty_360_us(start_date, end_date)

    elif convention == DayCountConvention.THIRTY_E_360:
        return thirty_e_360(start_date, end_date)

    raise ValueError("Unsupported day-count convention")


def calculate_interest(
    face_value: Decimal,
    coupon_rate: Decimal,
    start_date: date,
    end_date: date,
    convention: DayCountConvention
) -> Decimal:
    """Calculate simple accrued interest for a period."""

    fraction = year_fraction(
        start_date,
        end_date,
        convention
    )

    return face_value * coupon_rate * fraction
