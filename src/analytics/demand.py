
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class DemandModel:
    reference_price: Decimal
    reference_quantity: Decimal
    elasticity: Decimal

    def __post_init__(self):
        object.__setattr__(
            self, "reference_price", Decimal(str(self.reference_price))
        )
        object.__setattr__(
            self, "reference_quantity", Decimal(str(self.reference_quantity))
        )
        object.__setattr__(
            self, "elasticity", Decimal(str(self.elasticity))
        )

        if not self.reference_price.is_finite() or self.reference_price <= 0:
            raise ValueError("Reference price must be positive and finite")

        if (
            not self.reference_quantity.is_finite()
            or self.reference_quantity <= 0
        ):
            raise ValueError("Reference quantity must be positive and finite")

        if not self.elasticity.is_finite() or self.elasticity > 0:
            raise ValueError(
                "Elasticity must be finite and non-positive"
            )


@dataclass(frozen=True, slots=True)
class DemandResult:
    estimated_quantity: Decimal
    reference_quantity: Decimal
    percentage_change: Decimal


def estimate_demand(
    model: DemandModel,
    current_price: Decimal,
) -> DemandResult:
    """Estimate demand using a constant-elasticity demand curve."""

    current_price = Decimal(str(current_price))

    if not current_price.is_finite() or current_price <= 0:
        raise ValueError("Current price must be positive and finite")

    price_ratio = current_price / model.reference_price

    estimated_quantity = (
        model.reference_quantity * (price_ratio ** model.elasticity)
    )

    percentage_change = (
        (estimated_quantity - model.reference_quantity)
        / model.reference_quantity
    ) * Decimal("100")

    return DemandResult(
        estimated_quantity=estimated_quantity,
        reference_quantity=model.reference_quantity,
        percentage_change=percentage_change,
    )
