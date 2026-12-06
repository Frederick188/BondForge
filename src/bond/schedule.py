
import calendar
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from typing import Optional, Set

from src.bond.models import Bond, BusinessDayConvention
from src.bond.day_count import year_fraction


@dataclass(frozen=True, slots=True)
class CashFlow:
    accrual_start: date
    accrual_end: date
    payment_date: date
    year_fraction: Decimal
    coupon_amount: Decimal
    principal_amount: Decimal

    @property
    def total_amount(self) -> Decimal:
        return self.coupon_amount + self.principal_amount


def add_months(value: date, months: int, end_of_month: bool = False) -> date:
    """Add or subtract months while handling month-end dates."""
    month_index = value.month - 1 + months
    year = value.year + month_index // 12
    month = month_index % 12 + 1

    last_day = calendar.monthrange(year, month)[1]

    if end_of_month and value.day == calendar.monthrange(
        value.year, value.month
    )[1]:
        day = last_day
    else:
        day = min(value.day, last_day)

    return date(year, month, day)


def adjust_business_day(
    value: date,
    convention: BusinessDayConvention,
    holidays: Optional[Set[date]] = None,
) -> date:
    """Adjust a date using weekends and an optional holiday set."""
    holidays = holidays or set()

    def is_business_day(day: date) -> bool:
        return day.weekday() < 5 and day not in holidays

    if convention == BusinessDayConvention.UNADJUSTED:
        return value

    if is_business_day(value):
        return value

    if convention == BusinessDayConvention.PRECEDING:
        adjusted = value
        while not is_business_day(adjusted):
            adjusted -= timedelta(days=1)
        return adjusted

    # Following and Modified Following
    adjusted = value
    while not is_business_day(adjusted):
        adjusted += timedelta(days=1)

    if convention == BusinessDayConvention.MODIFIED_FOLLOWING:
        if adjusted.month != value.month:
            adjusted = value
            while not is_business_day(adjusted):
                adjusted -= timedelta(days=1)

    return adjusted


def generate_cash_flows(
    bond: Bond,
    holidays: Optional[Set[date]] = None,
) -> list[CashFlow]:
    """Generate regular coupon cash flows for a bond."""

    months_per_period = 12 // bond.coupon_frequency

    # Generate coupon dates backwards from maturity.
    coupon_dates = [bond.maturity_date]
    current_date = bond.maturity_date

    while True:
        previous_date = add_months(
            current_date,
            -months_per_period,
            bond.end_of_month,
        )

        if previous_date <= bond.issue_date:
            break

        coupon_dates.append(previous_date)
        current_date = previous_date

    coupon_dates.reverse()

    # Include issue date as the start of the first accrual period.
    all_dates = [bond.issue_date] + coupon_dates

    cash_flows = []

    for i in range(1, len(all_dates)):
        start_date = all_dates[i - 1]
        end_date = all_dates[i]

        fraction = year_fraction(
            start_date,
            end_date,
            bond.day_count,
        )

        coupon = (
            bond.face_value
            * bond.coupon_rate
            * fraction
        )

        is_final_payment = end_date == bond.maturity_date

        principal = (
            bond.face_value
            if is_final_payment
            else Decimal("0")
        )

        payment_date = adjust_business_day(
            end_date,
            bond.business_day_convention,
            holidays,
        )

        cash_flows.append(
            CashFlow(
                accrual_start=start_date,
                accrual_end=end_date,
                payment_date=payment_date,
                year_fraction=fraction,
                coupon_amount=coupon,
                principal_amount=principal,
            )
        )

    return cash_flows
