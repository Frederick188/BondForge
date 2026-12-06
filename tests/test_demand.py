
from decimal import Decimal

import pytest

from src.analytics.demand import (
    DemandModel,
    estimate_demand,
)


def setup_model():
    return DemandModel(
        reference_price=Decimal("100"),
        reference_quantity=Decimal("1000"),
        elasticity=Decimal("-2"),
    )


def test_demand_at_reference_price():
    model = setup_model()

    result = estimate_demand(model, Decimal("100"))

    assert result.estimated_quantity == Decimal("1000")
    assert result.percentage_change == Decimal("0")


def test_demand_decreases_when_price_increases():
    model = setup_model()

    result = estimate_demand(model, Decimal("105"))

    assert result.estimated_quantity < Decimal("1000")


def test_demand_increases_when_price_decreases():
    model = setup_model()

    result = estimate_demand(model, Decimal("95"))

    assert result.estimated_quantity > Decimal("1000")


def test_higher_elasticity_causes_larger_demand_change():
    low_elasticity = DemandModel(
        Decimal("100"), Decimal("1000"), Decimal("-1")
    )

    high_elasticity = DemandModel(
        Decimal("100"), Decimal("1000"), Decimal("-3")
    )

    low_result = estimate_demand(low_elasticity, Decimal("110"))
    high_result = estimate_demand(high_elasticity, Decimal("110"))

    low_change = abs(low_result.percentage_change)
    high_change = abs(high_result.percentage_change)

    assert high_change > low_change


def test_zero_elasticity_keeps_demand_constant():
    model = DemandModel(
        Decimal("100"), Decimal("1000"), Decimal("0")
    )

    result = estimate_demand(model, Decimal("120"))

    assert result.estimated_quantity == Decimal("1000")


def test_invalid_reference_price():
    with pytest.raises(ValueError):
        DemandModel(
            Decimal("0"), Decimal("1000"), Decimal("-2")
        )


def test_invalid_reference_quantity():
    with pytest.raises(ValueError):
        DemandModel(
            Decimal("100"), Decimal("0"), Decimal("-2")
        )


def test_positive_elasticity_is_rejected():
    with pytest.raises(ValueError):
        DemandModel(
            Decimal("100"), Decimal("1000"), Decimal("2")
        )


def test_invalid_current_price():
    model = setup_model()

    with pytest.raises(ValueError):
        estimate_demand(model, Decimal("0"))


def test_invalid_elasticity():
    with pytest.raises(ValueError):
        DemandModel(
            Decimal("100"), Decimal("1000"), Decimal("NaN")
        )
