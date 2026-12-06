
from datetime import date
from decimal import Decimal

from src.bond.models import (
    Bond,
    DayCountConvention,
    BusinessDayConvention
)

bond = Bond(
    bond_id="BOND001",
    face_value=Decimal("1000.00"),
    coupon_rate=Decimal("0.08"),
    issue_date=date(2026, 1, 1),
    maturity_date=date(2029, 1, 1),
    coupon_frequency=2,
    day_count=DayCountConvention.ACT_ACT,
    currency="INR",
    settlement_days=2,
    business_day_convention=BusinessDayConvention.MODIFIED_FOLLOWING
)

print("Bond created successfully!")
print("Bond ID:", bond.bond_id)
print("Face Value:", bond.face_value)
print("Coupon Rate:", bond.coupon_rate)
print("Coupon Frequency:", bond.coupon_frequency)
print("Day Count:", bond.day_count.value)
print("Currency:", bond.currency)
