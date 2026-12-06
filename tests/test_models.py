
import pytest
from datetime import date
from decimal import Decimal
from dataclasses import FrozenInstanceError

from src.bond.models import Bond, DayCountConvention


def create_bond(**overrides):
    values = {
        "bond_id": "BOND001",
        "face_value": Decimal("1000"),
        "coupon_rate": Decimal("0.08"),
        "issue_date": date(2026, 1, 1),
        "maturity_date": date(2029, 1, 1),
        "coupon_frequency": 2,
        "day_count": DayCountConvention.ACT_ACT,
    }
    values.update(overrides)
    return Bond(**values)


def test_valid_bond_creation():
    bond = create_bond()

    assert bond.bond_id == "BOND001"
    assert bond.face_value == Decimal("1000")
    assert bond.currency == "INR"


def test_negative_face_value():
    with pytest.raises(ValueError):
        create_bond(face_value=Decimal("-1000"))


def test_negative_coupon_rate():
    with pytest.raises(ValueError):
        create_bond(coupon_rate=Decimal("-0.05"))


def test_invalid_coupon_frequency():
    with pytest.raises(ValueError):
        create_bond(coupon_frequency=3)


def test_invalid_maturity_date():
    with pytest.raises(ValueError):
        create_bond(
            maturity_date=date(2025, 1, 1)
        )


def test_invalid_day_count():
    with pytest.raises(ValueError):
        create_bond(day_count="INVALID")


def test_bond_is_immutable():
    bond = create_bond()

    with pytest.raises(FrozenInstanceError):
        bond.face_value = Decimal("2000")


def test_currency_is_normalized():
    bond = create_bond(currency="usd")

    assert bond.currency == "USD"
