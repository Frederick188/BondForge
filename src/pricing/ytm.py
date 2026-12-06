
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from src.bond.models import Bond
from src.bond.schedule import CashFlow
from src.pricing.engine import calculate_bond_price


@dataclass(frozen=True, slots=True)
class YTMResult:
    yield_to_maturity: Decimal
    calculated_clean_price: Decimal
    market_clean_price: Decimal
    iterations: int


def calculate_ytm(
    bond: Bond,
    cash_flows: list[CashFlow],
    valuation_date: date,
    market_clean_price: Decimal,
    compounding_frequency: int = 2,
    price_tolerance: Decimal = Decimal("0.000001"),
    yield_tolerance: Decimal = Decimal("0.000000001"),
    max_iterations: int = 200,
) -> YTMResult:
    """Calculate YTM using the bisection method."""

    market_clean_price = Decimal(str(market_clean_price))
    price_tolerance = Decimal(str(price_tolerance))
    yield_tolerance = Decimal(str(yield_tolerance))

    if not market_clean_price.is_finite() or market_clean_price <= 0:
        raise ValueError("Market clean price must be positive and finite")

    if price_tolerance <= 0 or yield_tolerance <= 0:
        raise ValueError("Tolerances must be positive")

    if max_iterations <= 0:
        raise ValueError("Maximum iterations must be positive")

    if compounding_frequency <= 0:
        raise ValueError("Compounding frequency must be positive")

    # Lower bound must keep 1 + yield/frequency positive.
    frequency = Decimal(compounding_frequency)
    low = Decimal("-0.99") * frequency
    high = Decimal("0.5")

    def price_at(yield_rate: Decimal) -> Decimal:
        result = calculate_bond_price(
            bond=bond,
            cash_flows=cash_flows,
            valuation_date=valuation_date,
            market_yield=yield_rate,
            compounding_frequency=compounding_frequency,
        )
        return result.clean_price

    low_price = price_at(low)
    high_price = price_at(high)

    # Expand the upper bound until its price is below the market price.
    while high_price > market_clean_price and high < Decimal("100"):
        high = high * 2 + Decimal("0.5")
        high_price = price_at(high)

    # Bond price should decrease as yield increases.
    if not (
        low_price >= market_clean_price >= high_price
    ):
        raise ValueError(
            "Could not bracket a YTM for the supplied market price"
        )

    for iteration in range(1, max_iterations + 1):
        mid = (low + high) / Decimal("2")
        mid_price = price_at(mid)

        price_difference = abs(mid_price - market_clean_price)

        if (
            price_difference <= price_tolerance
            or abs(high - low) <= yield_tolerance
        ):
            return YTMResult(
                yield_to_maturity=mid,
                calculated_clean_price=mid_price,
                market_clean_price=market_clean_price,
                iterations=iteration,
            )

        if mid_price > market_clean_price:
            # Price is too high: increase yield.
            low = mid
        else:
            # Price is too low: decrease yield.
            high = mid

    raise RuntimeError("YTM calculation did not converge")
