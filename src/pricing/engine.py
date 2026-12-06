
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from src.bond.models import Bond, DayCountConvention
from src.bond.day_count import year_fraction
from src.bond.schedule import CashFlow


@dataclass(frozen=True, slots=True)
class PricingResult:
    dirty_price: Decimal
    accrued_interest: Decimal
    clean_price: Decimal
    price_per_100: Decimal


def calculate_accrued_interest(
    bond: Bond,
    cash_flows: list[CashFlow],
    valuation_date: date,
) -> Decimal:
    """Calculate coupon interest accumulated up to valuation date."""

    for flow in cash_flows:
        if flow.accrual_start <= valuation_date < flow.accrual_end:
            fraction = year_fraction(
                flow.accrual_start,
                valuation_date,
                bond.day_count,
            )

            return (
                bond.face_value
                * bond.coupon_rate
                * fraction
            )

    return Decimal("0")


def calculate_bond_price(
    bond: Bond,
    cash_flows: list[CashFlow],
    valuation_date: date,
    market_yield: Decimal,
    compounding_frequency: int = 2,
) -> PricingResult:
    """Calculate dirty price, clean price and price per 100."""

    market_yield = Decimal(str(market_yield))

    if not market_yield.is_finite():
        raise ValueError("Market yield must be finite")

    if compounding_frequency <= 0:
        raise ValueError("Compounding frequency must be positive")

    frequency = Decimal(compounding_frequency)
    base = Decimal("1") + market_yield / frequency

    if base <= 0:
        raise ValueError("Invalid market yield for selected frequency")

    dirty_price = Decimal("0")

    for flow in cash_flows:

        # Only include payments after the valuation date.
        if flow.payment_date <= valuation_date:
            continue

        time_to_payment = year_fraction(
            valuation_date,
            flow.payment_date,
            DayCountConvention.ACT_365F,
        )

        exponent = frequency * time_to_payment

        discount_factor = base ** exponent

        present_value = flow.total_amount / discount_factor

        dirty_price += present_value

    accrued_interest = calculate_accrued_interest(
        bond,
        cash_flows,
        valuation_date,
    )

    clean_price = dirty_price - accrued_interest

    price_per_100 = (
        clean_price / bond.face_value
    ) * Decimal("100")

    return PricingResult(
        dirty_price=dirty_price,
        accrued_interest=accrued_interest,
        clean_price=clean_price,
        price_per_100=price_per_100,
    )
