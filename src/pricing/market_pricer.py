
from datetime import date

from src.bond.models import Bond
from src.bond.schedule import CashFlow
from src.market_data.models import MarketQuote
from src.pricing.engine import (
    PricingResult,
    calculate_bond_price,
)


def price_bond_using_market_data(
    bond: Bond,
    cash_flows: list[CashFlow],
    valuation_date: date,
    quote: MarketQuote,
    compounding_frequency: int = 2,
) -> PricingResult:
    """Price a bond using a validated market quote."""

    if quote.bond_id != bond.bond_id:
        raise ValueError("Market quote belongs to a different bond")

    if quote.currency != bond.currency:
        raise ValueError("Bond and market quote currencies do not match")

    if quote.as_of_date > valuation_date:
        raise ValueError("Market quote cannot be from the future")

    return calculate_bond_price(
        bond=bond,
        cash_flows=cash_flows,
        valuation_date=valuation_date,
        market_yield=quote.market_yield,
        compounding_frequency=compounding_frequency,
    )
