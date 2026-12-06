
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from enum import Enum


class DayCountConvention(str, Enum):
    ACT_ACT = "ACT/ACT"
    ACT_365F = "ACT/365F"
    ACT_360 = "ACT/360"
    THIRTY_360_US = "30/360_US"
    THIRTY_E_360 = "30E/360"


class BusinessDayConvention(str, Enum):
    FOLLOWING = "FOLLOWING"
    MODIFIED_FOLLOWING = "MODIFIED_FOLLOWING"
    PRECEDING = "PRECEDING"
    UNADJUSTED = "UNADJUSTED"


@dataclass(frozen=True, slots=True)
class Bond:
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

    def __post_init__(self):
        # Validate day-count convention
        try:
            object.__setattr__(
                self, "day_count", DayCountConvention(self.day_count)
            )
        except (ValueError, TypeError):
            raise ValueError("Unsupported day-count convention")

        # Validate business-day convention
        try:
            object.__setattr__(
                self,
                "business_day_convention",
                BusinessDayConvention(self.business_day_convention)
            )
        except (ValueError, TypeError):
            raise ValueError("Unsupported business-day convention")

        # Convert numerical inputs safely to Decimal
        try:
            object.__setattr__(
                self, "face_value", Decimal(str(self.face_value))
            )
            object.__setattr__(
                self, "coupon_rate", Decimal(str(self.coupon_rate))
            )
        except (InvalidOperation, ValueError):
            raise ValueError("Invalid financial numerical value")

        # Validate bond identifier
        if not self.bond_id or not self.bond_id.strip():
            raise ValueError("Bond ID cannot be empty")

        # Validate financial values
        if not self.face_value.is_finite() or self.face_value <= 0:
            raise ValueError("Face value must be positive and finite")

        if not self.coupon_rate.is_finite() or self.coupon_rate < 0:
            raise ValueError("Coupon rate must be non-negative and finite")

        # Validate dates
        if self.issue_date >= self.maturity_date:
            raise ValueError("Issue date must be before maturity date")

        # Validate coupon frequency
        if self.coupon_frequency not in (1, 2, 4, 12):
            raise ValueError(
                "Coupon frequency must be 1, 2, 4 or 12"
            )

        # Validate settlement
        if self.settlement_days < 0:
            raise ValueError("Settlement days cannot be negative")

        # Validate currency
        if len(self.currency) != 3 or not self.currency.isalpha():
            raise ValueError("Currency must be a 3-letter code")

        object.__setattr__(self, "currency", self.currency.upper())

        # Validate optional coupon dates
        if self.first_coupon_date is not None:
            if not self.issue_date < self.first_coupon_date < self.maturity_date:
                raise ValueError("Invalid first coupon date")

        if self.penultimate_coupon_date is not None:
            if not self.issue_date < self.penultimate_coupon_date < self.maturity_date:
                raise ValueError("Invalid penultimate coupon date")

        if (
            self.first_coupon_date is not None
            and self.penultimate_coupon_date is not None
            and self.first_coupon_date >= self.penultimate_coupon_date
        ):
            raise ValueError("First coupon must precede penultimate coupon")
