
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from src.bond.models import Bond, DayCountConvention
from src.bond.day_count import year_fraction
from src.bond.schedule import CashFlow


@dataclass(frozen=True, slots=True)
class BondRisk:
    dirty_price: Decimal
    macaulay_duration: Decimal
    modified_duration: Decimal
    convexity: Decimal


def calculate_bond_risk(
    bond: Bond,
    cash_flows: list[CashFlow],
    valuation_date: date,
    market_yield: Decimal,
    compounding_frequency: int = 2,
) -> BondRisk:
    """Calculate Macaulay duration, modified duration and convexity."""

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
    weighted_time = Decimal("0")
    convexity_total = Decimal("0")

    for flow in cash_flows:

        if flow.payment_date <= valuation_date:
            continue

        time = year_fraction(
            valuation_date,
            flow.payment_date,
            DayCountConvention.ACT_365F,
        )

        exponent = frequency * time
        discount_factor = base ** exponent

        present_value = flow.total_amount / discount_factor

        dirty_price += present_value
        weighted_time += present_value * time

        convexity_total += (
            present_value
            * time
            * (time + Decimal("1") / frequency)
            / (base ** 2)
        )

    if dirty_price <= 0:
        raise ValueError("No future cash flows available for risk calculation")

    macaulay_duration = weighted_time / dirty_price

    modified_duration = macaulay_duration / base

    convexity = convexity_total / dirty_price

    return BondRisk(
        dirty_price=dirty_price,
        macaulay_duration=macaulay_duration,
        modified_duration=modified_duration,
        convexity=convexity,
    )


def estimate_price_change(
    modified_duration: Decimal,
    convexity: Decimal,
    yield_change: Decimal,
) -> Decimal:
    """Estimate percentage price change using duration and convexity."""

    modified_duration = Decimal(str(modified_duration))
    convexity = Decimal(str(convexity))
    yield_change = Decimal(str(yield_change))

    if not all(
        value.is_finite()
        for value in (
            modified_duration,
            convexity,
            yield_change,
        )
    ):
        raise ValueError("Risk inputs must be finite")

    if modified_duration < 0 or convexity < 0:
        raise ValueError("Duration and convexity cannot be negative")

    return (
        -modified_duration * yield_change
        + Decimal("0.5") * convexity * (yield_change ** 2)
    )
