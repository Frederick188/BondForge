
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class MarketQuote:
    bond_id: str
    as_of_date: date
    market_yield: Decimal
    currency: str = "INR"
    source: str = "CSV"

    def __post_init__(self):
        object.__setattr__(
            self, "market_yield", Decimal(str(self.market_yield))
        )

        if not self.bond_id.strip():
            raise ValueError("Bond ID cannot be empty")

        if not self.market_yield.is_finite():
            raise ValueError("Market yield must be finite")

        if len(self.currency) != 3 or not self.currency.isalpha():
            raise ValueError("Currency must be a 3-letter code")

        if not self.source.strip():
            raise ValueError("Source cannot be empty")
