
import csv
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from src.market_data.models import MarketQuote


REQUIRED_COLUMNS = {
    "bond_id",
    "as_of_date",
    "market_yield",
    "currency",
    "source",
}


def load_market_data(file_path: str | Path) -> list[MarketQuote]:
    """Load and validate market quotes from a CSV file."""

    quotes = []
    seen = set()

    with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError("CSV file is empty or missing headers")

        if set(reader.fieldnames) != REQUIRED_COLUMNS:
            raise ValueError(
                f"CSV must contain exactly these columns: "
                f"{sorted(REQUIRED_COLUMNS)}"
            )

        for row_number, row in enumerate(reader, start=2):
            try:
                bond_id = row["bond_id"].strip()

                if not bond_id:
                    raise ValueError("Bond ID cannot be empty")

                quote_date = date.fromisoformat(row["as_of_date"].strip())
                market_yield = Decimal(row["market_yield"].strip())

                quote = MarketQuote(
                    bond_id=bond_id,
                    as_of_date=quote_date,
                    market_yield=market_yield,
                    currency=row["currency"].strip().upper(),
                    source=row["source"].strip(),
                )

                key = (quote.bond_id, quote.as_of_date)

                if key in seen:
                    raise ValueError("Duplicate bond and quote date")

                seen.add(key)
                quotes.append(quote)

            except (ValueError, InvalidOperation, TypeError) as error:
                raise ValueError(
                    f"Invalid market data at CSV row {row_number}: {error}"
                ) from error

    return quotes


def get_market_quote(
    bond_id: str,
    valuation_date: date,
    quotes: list[MarketQuote],
    max_age_days: int | None = None,
) -> MarketQuote:
    """Return the latest quote on or before the valuation date."""

    if max_age_days is not None and max_age_days < 0:
        raise ValueError("Maximum quote age cannot be negative")

    eligible = [
        quote
        for quote in quotes
        if quote.bond_id == bond_id
        and quote.as_of_date <= valuation_date
    ]

    if not eligible:
        raise ValueError(
            f"No market quote available for {bond_id} "
            f"on or before {valuation_date}"
        )

    latest = max(eligible, key=lambda quote: quote.as_of_date)

    if max_age_days is not None:
        age = (valuation_date - latest.as_of_date).days

        if age > max_age_days:
            raise ValueError(
                f"Market quote is stale: {age} days old"
            )

    return latest
