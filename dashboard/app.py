import sys
from pathlib import Path

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))


import streamlit as st
import pandas as pd

from decimal import Decimal
from datetime import date

from src.bond.models import (
    Bond,
    DayCountConvention,
    BusinessDayConvention
)

from src.bond.schedule import generate_cash_flows

from src.pricing.engine import calculate_bond_price

from src.analytics.risk import calculate_bond_risk

from src.analytics.demand import (
    DemandModel,
    estimate_demand
)


# Page configuration
st.set_page_config(
    page_title="BondForge",
    page_icon="📈",
    layout="wide"
)

st.title("📈 BondForge")
st.subheader("High-Precision Bond Pricing & Analytics Engine")

st.write(
    "Calculate bond prices, analyse financial risk "
    "and estimate investor demand."
)

st.divider()


# Bond information
st.header("1. Bond Information")

col1, col2, col3 = st.columns(3)

with col1:
    bond_id = st.text_input("Bond ID", "BOND001")

    face_value = st.number_input(
        "Face Value (INR)",
        min_value=1.0,
        value=1000.0
    )

    coupon_rate = st.number_input(
        "Coupon Rate (%)",
        min_value=0.0,
        value=8.0
    )

with col2:
    issue_date = st.date_input(
        "Issue Date",
        value=date(2025, 1, 1)
    )

    maturity_date = st.date_input(
        "Maturity Date",
        value=date(2030, 1, 1)
    )

    frequency = st.selectbox(
        "Coupon Frequency",
        options=[1, 2, 4, 12],
        format_func=lambda x: {
            1: "Annual",
            2: "Semi-Annual",
            4: "Quarterly",
            12: "Monthly"
        }[x],
        index=1
    )

with col3:
    day_count = st.selectbox(
        "Day Count Convention",
        options=list(DayCountConvention),
        format_func=lambda x: x.value
    )

    business_day = st.selectbox(
        "Business Day Convention",
        options=list(BusinessDayConvention),
        format_func=lambda x: x.value,
        index=1
    )

    valuation_date = st.date_input(
        "Valuation Date",
        value=date.today()
    )


st.divider()


# Market information
st.header("2. Market Information")

col1, col2 = st.columns(2)

with col1:
    market_yield = st.number_input(
        "Market Yield (%)",
        min_value=-100.0,
        max_value=100.0,
        value=7.5,
        step=0.1
    )

with col2:
    compounding_frequency = st.selectbox(
        "Compounding Frequency",
        options=[1, 2, 4, 12],
        index=1
    )


st.divider()


# Demand model inputs
st.header("3. Demand Model")

col1, col2, col3 = st.columns(3)

with col1:
    reference_price = st.number_input(
        "Reference Price (per 100)",
        min_value=0.01,
        value=100.0
    )

with col2:
    reference_quantity = st.number_input(
        "Reference Demand",
        min_value=0.01,
        value=1000.0
    )

with col3:
    elasticity = st.number_input(
        "Price Elasticity",
        min_value=-10.0,
        max_value=0.0,
        value=-2.0,
        step=0.1
    )


calculate = st.button(
    "Calculate Bond Analytics",
    type="primary",
    use_container_width=True
)


# Perform calculations
if calculate:

    try:

        # Create Bond object
        bond = Bond(
            bond_id=bond_id,
            face_value=Decimal(str(face_value)),
            coupon_rate=Decimal(str(coupon_rate / 100)),
            issue_date=issue_date,
            maturity_date=maturity_date,
            coupon_frequency=frequency,
            day_count=day_count,
            currency="INR",
            settlement_days=0,
            business_day_convention=business_day
        )

        # Generate cash flows
        cash_flows = generate_cash_flows(bond)

        # Convert market yield into decimal
        yield_decimal = Decimal(str(market_yield / 100))

        # Calculate bond price
        pricing = calculate_bond_price(
            bond=bond,
            cash_flows=cash_flows,
            valuation_date=valuation_date,
            market_yield=yield_decimal,
            compounding_frequency=compounding_frequency
        )

        # Calculate risk analytics
        risk = calculate_bond_risk(
            bond=bond,
            cash_flows=cash_flows,
            valuation_date=valuation_date,
            market_yield=yield_decimal,
            compounding_frequency=compounding_frequency
        )

        # Create demand model
        demand_model = DemandModel(
            reference_price=Decimal(str(reference_price)),
            reference_quantity=Decimal(str(reference_quantity)),
            elasticity=Decimal(str(elasticity))
        )

        # Estimate demand using price per 100
        demand = estimate_demand(
            demand_model,
            pricing.price_per_100
        )

        st.session_state["results"] = {
            "pricing": pricing,
            "risk": risk,
            "demand": demand,
            "cash_flows": cash_flows,
            "bond_id": bond_id
        }

    except Exception as error:
        st.error(f"Calculation failed: {error}")


# Display results
if "results" in st.session_state:

    results = st.session_state["results"]

    pricing = results["pricing"]
    risk = results["risk"]
    demand = results["demand"]
    cash_flows = results["cash_flows"]

    st.divider()

    st.header("4. Bond Pricing Results")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Clean Price",
        f"₹{float(pricing.clean_price):,.2f}"
    )

    col2.metric(
        "Dirty Price",
        f"₹{float(pricing.dirty_price):,.2f}"
    )

    col3.metric(
        "Accrued Interest",
        f"₹{float(pricing.accrued_interest):,.2f}"
    )

    col4.metric(
        "Price per 100",
        f"₹{float(pricing.price_per_100):,.2f}"
    )


    # Risk analytics
    st.divider()

    st.header("5. Risk Analytics")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Macaulay Duration",
        f"{float(risk.macaulay_duration):.4f} years"
    )

    col2.metric(
        "Modified Duration",
        f"{float(risk.modified_duration):.4f}"
    )

    col3.metric(
        "Convexity",
        f"{float(risk.convexity):.4f}"
    )


    # Demand analytics
    st.divider()

    st.header("6. Demand Estimation")

    col1, col2 = st.columns(2)

    col1.metric(
        "Estimated Demand",
        f"{float(demand.estimated_quantity):,.2f}"
    )

    col2.metric(
        "Demand Change",
        f"{float(demand.percentage_change):.2f}%"
    )

    st.caption(
        "Demand is estimated using a constant-elasticity model. "
        "It is illustrative unless calibrated with observed market data."
    )


    # Cash flow schedule
    st.divider()

    st.header("7. Cash Flow Schedule")

    cash_flow_data = []

    for flow in cash_flows:

        cash_flow_data.append({
            "Accrual Start": flow.accrual_start,
            "Accrual End": flow.accrual_end,
            "Payment Date": flow.payment_date,
            "Coupon": float(flow.coupon_amount),
            "Principal": float(flow.principal_amount),
            "Total Payment": float(flow.total_amount)
        })

    df = pd.DataFrame(cash_flow_data)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Cash Flow Visualization")

    chart_df = df.set_index("Payment Date")[
        ["Coupon", "Principal"]
    ]

    st.bar_chart(chart_df)

    st.success("Bond analytics calculated successfully!")
