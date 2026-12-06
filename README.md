# BondForge -- High-Precision Bond Pricing Engine

**Yubi Engineering Campus Challenge \| Problem Statement 1**

BondForge is a Python-based bond pricing and analytics engine designed
to calculate fixed-income instrument prices using bond contractual
terms, market yields, day-count conventions and scheduled cash flows.

The system combines financial mathematics, market data integration, risk
analytics and price-elasticity-of-demand estimation through a modular
architecture. It provides a Streamlit dashboard for interactive analysis
and a FastAPI backend for programmatic access.

Streamlit link: https://bondforge.streamlit.app/

------------------------------------------------------------------------

## 1. Problem Statement

**Problem 1 -- High-Precision Bond Pricing Engine**

The objective is to construct a deterministic, high-throughput bond
pricing engine capable of handling:

-   Market data integration.
-   Bond term-sheet conventions.
-   Day-count fractions.
-   Coupon and principal cash-flow schedules.
-   Bond pricing and yield-to-maturity calculations.
-   Price elasticity of demand estimation.

BondForge addresses these requirements through independently testable
modules that separate financial calculations from the user interface and
API layer.

## 2. Key Features

### 2.1 Bond Data Management

-   Configurable face value, coupon rate and maturity date.
-   Annual, semi-annual, quarterly and monthly coupon frequencies.
-   Configurable day-count and business-day conventions.
-   Validation of bond parameters and financial inputs.

### 2.2 Day-Count Convention Engine

The current implementation supports:

-   ACT/ACT (ISDA implementation).
-   ACT/365F.
-   ACT/360.
-   30/360 US.
-   30E/360 (basic European implementation).

The engine calculates year fractions between dates and uses them in
coupon and accrued-interest calculations.

### 2.3 Cash-Flow Schedule Generation

-   Generates coupon payment schedules.
-   Calculates coupon amounts using the selected day-count convention.
-   Includes principal repayment in the final payment.
-   Adjusts payment dates according to business-day conventions.
-   Supports weekends and user-supplied holidays.

### 2.4 Bond Pricing Engine

Calculates:

-   Clean price.
-   Dirty price.
-   Accrued interest.
-   Price per 100 of face value.

The engine discounts future bond cash flows using a specified market
yield and compounding frequency.

### 2.5 Yield to Maturity (YTM)

Implements a numerical bisection method to estimate the yield that makes
the calculated bond price match a given market clean price.

### 2.6 Risk Analytics

Calculates:

-   Macaulay duration.
-   Modified duration.
-   Convexity.

These measures help analyse the sensitivity of bond prices to changes in
market yields.

### 2.7 Market Data Integration

-   Loads market quotes from CSV files.
-   Validates market data fields and yield values.
-   Selects the latest available quote for a bond on or before the
    valuation date.
-   Supports configurable stale-quote validation.
-   Rejects duplicate bond-date quotes.

### 2.8 Price Elasticity of Demand

Uses a constant-elasticity demand model:

\[
Q=Q_0`\left`{=tex}(`\frac{P}{P_0}`{=tex}`\right`{=tex})\^`\epsilon`{=tex}
\]

Where:

-   \(Q\) = Estimated demand.
-   (Q_0) = Reference demand.
-   \(P\) = Current bond price.
-   (P_0) = Reference bond price.
-   (`\epsilon`{=tex}) = Price elasticity of demand.

The model estimates how demand changes when the bond price changes. The
elasticity parameter is configurable.

**Important:** This is a stylized demand model. Its estimates should not
be interpreted as real-world investor demand forecasts without
calibration against observed market data.

### 2.9 User Interface

A Streamlit dashboard allows users to:

-   Enter bond and market information.
-   Calculate bond prices.
-   View risk metrics.
-   Estimate demand.
-   Explore coupon and principal payment schedules.
-   Visualize future cash flows.

### 2.10 REST API

A FastAPI backend exposes bond pricing functionality through HTTP
endpoints.

  Method   Endpoint   Description
  -------- ---------- ---------------------------------
  GET      `/`        API health and welcome response
  POST     `/price`   Calculate bond pricing metrics

Interactive API documentation is available through Swagger UI.

------------------------------------------------------------------------

## 3. Technology Stack

  Technology   Purpose
  ------------ ----------------------------------
  Python       Core implementation
  Decimal      Financial arithmetic
  Pandas       Market data and cash-flow tables
  NumPy        Numerical computing dependency
  FastAPI      REST API development
  Streamlit    Interactive dashboard
  Pydantic     API input validation
  Pytest       Automated testing
  Uvicorn      ASGI server

------------------------------------------------------------------------

## 4. System Architecture

BondForge follows a modular architecture that separates financial
calculations, data handling, API operations and visualization.

``` text
                         USER
                           |
             +-------------+-------------+
             |                           |
             v                           v
      Streamlit Dashboard           FastAPI Backend
      (dashboard/app.py)            (src/api/main.py)
             |                           |
             |                           |
             +-------------+-------------+
                           |
                           v
                    BOND FORGE CORE
                           |
          +----------------+----------------+
          |                |                |
          v                v                v
       Bond Model      Day-Count       Cash-Flow
                       Engine          Generator
          |                |                |
          +----------------+----------------+
                           |
                           v
                     Pricing Engine
                           |
             +-------------+-------------+
             |             |             |
             v             v             v
            YTM           Risk         Demand
         Calculation   Analytics     Estimation
                           |
                           v
                    Pricing Results
```

### Module Responsibilities

  -----------------------------------------------------------------------
  Module                              Responsibility
  ----------------------------------- -----------------------------------
  `src/bond/`                         Bond models, day-count calculations
                                      and cash-flow schedules

  `src/pricing/`                      Bond pricing, YTM and
                                      market-quote-based pricing

  `src/analytics/`                    Duration, convexity and demand
                                      estimation

  `src/market_data/`                  CSV market data loading and quote
                                      selection

  `src/api/`                          FastAPI endpoints

  `dashboard/`                        Streamlit user interface

  `tests/`                            Automated unit and invariant tests

  `data/`                             Sample market data
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 5. Mathematical Formulation

### 5.1 Year Fraction

For ACT/365F:

\[ YF=`\frac{\text{Actual Number of Days}}{365}`{=tex} \]

For ACT/360:

\[ YF=`\frac{\text{Actual Number of Days}}{360}`{=tex} \]

Other supported conventions use their respective date-counting rules.

### 5.2 Coupon Calculation

\[ Coupon=F`\times `{=tex}C`\times `{=tex}YF \]

Where:

-   \(F\) = Face value.
-   \(C\) = Annual coupon rate.
-   (YF) = Accrual-period year fraction.

### 5.3 Bond Pricing

For a nominal annual yield compounded (m) times per year:

\[ P\_{`\text{dirty}`{=tex}}= `\sum`{=tex}\_{i=1}\^{n}
`\frac{CF_i}`{=tex}
{`\left`{=tex}(1+`\frac{y}{m}`{=tex}`\right`{=tex})\^{m t_i}} \]

Where:

-   (CF_i) = Future cash flow.
-   \(y\) = Market yield.
-   \(m\) = Compounding frequency.
-   (t_i) = Time to payment in years.

The current implementation uses ACT/365F for the discounting time
calculation.

### 5.4 Clean and Dirty Price

\[
P\_{`\text{clean}`{=tex}}=P\_{`\text{dirty}`{=tex}}-`\text{Accrued Interest}`{=tex}
\]

### 5.5 Modified Duration

\[ D\_{`\text{modified}`{=tex}}=
`\frac{D_{\text{Macaulay}}}{1+y/m}`{=tex} \]

### 5.6 Price Sensitivity

The approximate percentage change in price for a yield change is:

\[ `\frac{\Delta P}{P}`{=tex} `\approx`{=tex}
-D\_{`\text{modified}`{=tex}}`\Delta `{=tex}y
+`\frac{1}{2}`{=tex}C(`\Delta `{=tex}y)\^2 \]

Where (C) represents convexity.

------------------------------------------------------------------------

## 6. Project Directory Structure

The following is the intended project layout. Keep it aligned with the
actual files in the repository as the implementation evolves.

``` text
BondForge/
│
├── dashboard/
│   └── app.py
│
├── data/
│   └── market_data.csv
│
├── src/
│   ├── __init__.py
│   │
│   ├── bond/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── day_count.py
│   │   └── schedule.py
│   │
│   ├── pricing/
│   │   ├── __init__.py
│   │   ├── engine.py
│   │   ├── ytm.py
│   │   └── market_pricer.py
│   │
│   ├── analytics/
│   │   ├── __init__.py
│   │   ├── risk.py
│   │   ├── demand.py
│   │   └── demand_pricer.py
│   │
│   ├── market_data/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   └── loader.py
│   │
│   └── api/
│       ├── __init__.py
│       └── main.py
│
├── tests/
│   ├── test_api.py
│   ├── test_models.py
│   ├── test_day_count.py
│   ├── test_schedule.py
│   ├── test_pricing.py
│   ├── test_ytm.py
│   ├── test_risk.py
│   ├── test_market_data.py
│   ├── test_market_pricer.py
│   ├── test_demand.py
│   └── test_demand_pricer.py
│
├── README.md
├── SUBMISSION.md
└── requirements.txt
```

------------------------------------------------------------------------

## 7. Installation and Setup

### Prerequisites

-   Python 3.12 or a compatible version.
-   Git.
-   pip.

### Step 1: Clone the Repository

``` bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd BondForge
```

### Step 2: Create a Virtual Environment

``` bash
python -m venv venv
```

Activate it on Windows PowerShell:

``` powershell
.\venv\Scripts\Activate.ps1
```

On Linux/macOS:

``` bash
source venv/bin/activate
```

### Step 3: Install Dependencies

``` bash
pip install -r requirements.txt
```

The `requirements.txt` file should contain exact dependency versions to
support reproducible installation.

------------------------------------------------------------------------

## 8. Running the Application

### Option 1: Run the Streamlit Dashboard

From the project root directory:

``` bash
streamlit run dashboard/app.py
```

The dashboard will be available at:

``` text
http://localhost:8501
```

### Option 2: Run the FastAPI Backend

``` bash
uvicorn src.api.main:app --reload
```

The API will be available at:

``` text
http://127.0.0.1:8000
```

Swagger documentation:

``` text
http://127.0.0.1:8000/docs
```

**Note:** The dashboard currently calls the core Python modules
directly. The FastAPI service runs separately and provides an interface
for external clients.

### Primary Application Launch Command

After installing dependencies and activating the virtual environment,
launch the dashboard with:

``` bash
streamlit run dashboard/app.py
```

The dashboard uses the existing core modules and does not require a
separate database service.

------------------------------------------------------------------------

## 9. API Usage

### Endpoint: POST `/price`

Example request:

``` json
{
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
    "end_of_month": false
  },
  "valuation_date": "2026-12-04",
  "market_yield": "0.075",
  "compounding_frequency": 2
}
```

The API returns:

``` json
{
  "bond_id": "BOND001",
  "dirty_price": "...",
  "accrued_interest": "...",
  "clean_price": "...",
  "price_per_100": "..."
}
```

The numerical values are calculated dynamically by the pricing engine.

------------------------------------------------------------------------

## 10. Testing and Validation

BondForge uses Pytest to verify individual modules and important
financial invariants.

Run the complete test suite:

``` bash
python -m pytest tests/ -v
```

### Current Test Coverage

  Module                  Tests
  -------------------- --------
  API                         3
  Day Count                  12
  Demand Model               10
  Demand Pricing              3
  Market Data                10
  Market Pricer               3
  Bond Models                 8
  Bond Pricing                8
  Risk Analytics             10
  Cash-Flow Schedule         10
  Yield to Maturity           8
  **Total**              **85**

### Verified Invariants and Behaviours

-   Face value must be positive.
-   Coupon rate cannot be negative.
-   Unsupported coupon frequencies are rejected.
-   Maturity must be after issue date.
-   Invalid day-count conventions are rejected.
-   Dirty price equals clean price plus accrued interest.
-   Higher market yields result in lower bond prices under the tested
    scenarios.
-   Final cash flow includes principal repayment.
-   No future cash flows are priced after maturity.
-   Higher bond prices reduce estimated demand under the configured
    negative elasticity.
-   Duplicate market quotes for the same bond and date are rejected.
-   Future market quotes are not selected for earlier valuation dates.
-   Invalid API input is rejected.

### Latest Test Result

**85 tests passed, 0 failed.**

Recorded environment: Python 3.12.4, Windows, Pytest 9.2.0.

These are automated test results, not throughput or latency benchmarks.

------------------------------------------------------------------------

## 11. Design Decisions and Trade-Offs

### Decimal-Based Financial Arithmetic

The Decimal type is used for important financial inputs and calculations
to avoid common binary floating-point representation issues in monetary
values.

### Modular Architecture

Pricing, bond models, market data and analytics are separated into
independent modules. This improves maintainability, testability and
future extensibility.

### Bisection for YTM

The bisection method is used because it is simple, deterministic and
does not require derivative calculations. It is generally more robust
than an unconstrained Newton-style approach when a valid root is
bracketed.

### CSV-Based Market Data

CSV is used as the initial market data source to keep the implementation
simple and reproducible. A live market data provider can be integrated
later.

### Direct Dashboard Integration

Streamlit currently calls the core pricing modules directly rather than
making HTTP requests to FastAPI. This reduces unnecessary network
overhead for the local application while preserving the API for external
integration.

------------------------------------------------------------------------

## 12. Current Assumptions and Limitations

The current implementation is an extensible prototype and has the
following limitations:

1.  Pricing uses a single flat market yield rather than a complete
    bootstrapped yield curve.
2.  Discounting uses ACT/365F for time-to-payment.
3.  ACT/ACT currently implements the ISDA variant.
4.  30E/360 currently implements the basic European convention.
5.  Cash-flow generation supports regular schedules; contractual short
    and long coupon stubs are not yet fully implemented.
6.  Business-day adjustment currently considers weekends and optionally
    supplied holidays, not a complete exchange-specific holiday
    calendar.
7.  Market data is loaded from CSV rather than a live vendor feed.
8.  The demand elasticity parameter is illustrative unless calibrated
    with real market observations.
9.  Performance under high-concurrency or large-scale workloads has not
    yet been benchmarked.
10. The dashboard and API are separate interfaces; the dashboard
    currently calls the core engine directly.

These limitations are documented so that results are interpreted within
the actual scope of the implementation.

------------------------------------------------------------------------

## 13. Future Enhancements

Potential improvements include:

-   Yield curve construction and multi-curve discounting.
-   Additional contractual day-count variants.
-   Short and long coupon stub support.
-   Exchange-specific holiday calendars.
-   Independent numerical validation against QuantLib.
-   YTM, duration and demand endpoints in the API.
-   Live market data integration.
-   Database-backed bond and market quote storage.
-   Performance benchmarking and concurrency testing.
-   Docker-based reproducible deployment.
-   Authentication and API access controls.

------------------------------------------------------------------------

## 14. AI Assistance

AI development assistance was used during the development process for:

-   Architecture planning.
-   Python implementation guidance.
-   Debugging and error diagnosis.
-   Test case design.
-   Documentation preparation.

All generated code and suggestions were reviewed and tested as part of
the implementation. Specific AI-generated mistakes, their diagnosis and
corrections should be documented in the mandatory AI Assistance Audit
Log in `SUBMISSION.md`.

------------------------------------------------------------------------

## 15. Challenge Submission Information

**Project:** BondForge -- High-Precision Bond Pricing Engine

**Problem Statement:** Problem 1

**Challenge:** Yubi Engineering Campus Challenge

**Candidate Name:** Udit Ray

**Institution:** Vellore Institute of Technology (VIT-AP)

**Roll Number:** 23BCB7008

**GitHub Repository:** https://github.com/Frederick188/BondForge

**Target Commit SHA:** 14a1dfe8e60070126fea02e63db3decc2a6e6ba6 

------------------------------------------------------------------------

## 16. License

This project was developed for the Yubi Engineering Campus Challenge.
Add an appropriate license if you intend to distribute or reuse the code
publicly.
