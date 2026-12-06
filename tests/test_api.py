
from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_price_endpoint():
    payload = {
        "bond": {
            "bond_id": "BOND001",
            "face_value": "1000",
            "coupon_rate": "0.08",
            "issue_date": "2025-01-01",
            "maturity_date": "2030-01-01",
            "coupon_frequency": 2,
            "day_count": "ACT/365F",
            "currency": "INR",
            "settlement_days": 0,
            "business_day_convention": "MODIFIED_FOLLOWING",
            "end_of_month": False
        },
        "valuation_date": "2026-12-04",
        "market_yield": "0.075",
        "compounding_frequency": 2
    }

    response = client.post("/price", json=payload)

    assert response.status_code == 200

    result = response.json()

    assert result["bond_id"] == "BOND001"
    assert float(result["clean_price"]) > 0
    assert float(result["dirty_price"]) > 0
    assert float(result["accrued_interest"]) >= 0
    assert float(result["price_per_100"]) > 0


def test_invalid_day_count():
    payload = {
        "bond": {
            "bond_id": "BOND001",
            "face_value": "1000",
            "coupon_rate": "0.08",
            "issue_date": "2025-01-01",
            "maturity_date": "2030-01-01",
            "coupon_frequency": 2,
            "day_count": "INVALID",
            "currency": "INR"
        },
        "valuation_date": "2026-12-04",
        "market_yield": "0.075"
    }

    response = client.post("/price", json=payload)

    assert response.status_code == 422
