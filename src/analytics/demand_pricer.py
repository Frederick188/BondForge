
from datetime import date
from decimal import Decimal

from src.analytics.demand import DemandModel, DemandResult, estimate_demand
from src.bond.models import Bond
from src.bond.schedule import CashFlow
from src.pricing.engine import calculate_bond_price


def estimate_bond_demand(
    bond: Bond,
    cash_flows: list[CashFlow],
    valuation_date: date,
    market_yield: Decimal,
    demand_model: DemandModel,
) -> DemandResult:
    """Estimate demand using the bond's calculated clean price per 100."""

    pricing_result = calculate_bond_price(
        bond=bond,
        cash_flows=cash_flows,
        valuation_date=valuation_date,
        market_yield=market_yield,
    )

    return estimate_demand(
        model=demand_model,
        current_price=pricing_result.price_per_100,
    )
