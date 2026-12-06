
from datetime import date
from decimal import Decimal

from fastapi import FastAPI
from pydantic import BaseModel, Field

from src.bond.models import (
    Bond,
    DayCountConvention,
    BusinessDayConvention
)
from src.bond.schedule import generate_cash_flows
from src.pricing.engine import calculate_bond_price


app = FastAPI(
    title="BondForge API",
    description="High-Precision Bond Pricing Engine",
    version="1.0.0"
)


# Request model for bond details
class BondInput(BaseModel):
    bond_id: str
    face_value: Decimal
    coupon_rate: Decimal

    issue_date: date
    maturity_date: date

    coupon_frequency: int
    day_count: DayCountConvention

    currency: str = "INR"
    settlement_days: int = 0

    business_day_convention: BusinessDayConvention = (
        BusinessDayConvention.MODIFIED_FOLLOWING
    )

    first_coupon_date: date | None = None
    penultimate_coupon_date: date | None = None
    end_of_month: bool = False


# Complete pricing request
class PricingRequest(BaseModel):
    bond: BondInput
    valuation_date: date
    market_yield: Decimal
    compounding_frequency: int = Field(default=2, ge=1)


# API endpoint
@app.post("/price")
def price_bond(request: PricingRequest):

    # Convert input into our Bond object
    bond = Bond(**request.bond.model_dump())

    # Generate cash flows
    cash_flows = generate_cash_flows(bond)

    # Calculate bond price
    result = calculate_bond_price(
        bond=bond,
        cash_flows=cash_flows,
        valuation_date=request.valuation_date,
        market_yield=request.market_yield,
        compounding_frequency=request.compounding_frequency
    )

    return {
        "bond_id": bond.bond_id,
        "dirty_price": str(result.dirty_price),
        "accrued_interest": str(result.accrued_interest),
        "clean_price": str(result.clean_price),
        "price_per_100": str(result.price_per_100)
    }


@app.get("/")
def home():
    return {
        "message": "Welcome to BondForge API",
        "status": "running"
    }
