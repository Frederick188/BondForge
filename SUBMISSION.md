# Yubi Engineering Campus Challenge -- Technical Submission

**Problem Number & Title:** Problem 1 -- High-Precision Bond Pricing
Engine\
**Candidate Name:** Udit Ray\
**Institution & Roll Identifier:** VIT-AP University | 23BCB7008\
**GitHub Repository Link:** https://github.com/Frederick188/BondForge \
**Target Commit Hash:** 14a1dfe8e60070126fea02e63db3decc2a6e6ba6 \

## 1. Problem Definition

The objective is to build a deterministic bond pricing engine handling
market data, bond term-sheet conventions, day-count fractions, cash-flow
schedules and price elasticity of demand. BondForge addresses this
through a modular Python application for bond pricing, yield, risk and
demand analytics.

## 2. Solution Approach with Use Case

A user enters bond terms, valuation date and market yield through the
Streamlit dashboard. BondForge validates inputs, generates coupon and
principal cash flows, discounts future cash flows and displays clean
price, dirty price, accrued interest and price per 100. It also
calculates duration and convexity, estimates demand using a configurable
elasticity model, and displays the cash-flow schedule.

Market quotes can be loaded from CSV. The loader validates fields,
rejects duplicate bond/date records and selects the latest quote not
later than the valuation date.

Decimal is used for financial arithmetic. Streamlit calls the core
modules directly to avoid an extra local HTTP hop; FastAPI is available
separately for external clients. CSV was chosen as a simple,
reproducible initial data source instead of adding a live vendor
dependency.

## 3. User Interface Design

The Streamlit dashboard groups bond inputs, market inputs and demand
assumptions. It displays pricing and risk metrics, estimated demand, and
a cash-flow table and chart. FastAPI exposes a pricing endpoint with
interactive Swagger documentation at `/docs`.

## 4. System Architecture & Technical Approach

The code is separated into `bond`, `pricing`, `analytics`,
`market_data`, `api`, `dashboard` and `tests` modules.

Coupon cash flow is:

\[ Coupon=F`\times `{=tex}C`\times `{=tex}YF \]

where (F) is face value, (C) is annual coupon rate and (YF) is the year
fraction.

For nominal annual yield (y), compounded (m) times yearly:

\[ P\_{`\text{dirty}`{=tex}}=`\sum`{=tex}\_{i=1}\^{n}
`\frac{CF_i}{(1+y/m)^{m t_i}}`{=tex} \]

Clean price equals dirty price less accrued interest. Discount time
currently uses ACT/365F. YTM is solved by bisection. Risk analytics
calculate Macaulay duration, modified duration and convexity. Demand
uses (Q=Q_0(P/P_0)\^`\epsilon`{=tex}).

Supported conventions are ACT/ACT ISDA, ACT/365F, ACT/360, 30/360 US and
basic 30E/360. The demand model is stylized, not a calibrated
investor-demand forecast.

## 5. Invariants, Concurrency & Edge Conditions

Tests cover positive face value, non-negative coupon, valid maturity and
frequency, valid conventions, clean/dirty price reconciliation,
yield-price direction, final principal repayment, exclusion of
post-maturity cash flows, quote-date selection, duplicate quote
rejection, demand response and invalid API input.

Concurrency stress testing and throughput guarantees have not yet been
established. Regular coupon schedules are supported; contractual
short/long stubs and full exchange-specific holiday calendars are not
yet implemented.

## 6. Empirical Benchmarks & Performance Metrics

The automated suite has **85 passing tests** on Python 3.12.4, Windows
and Pytest 9.2.0. The recorded suite execution took 0.74 seconds; this
is not a pricing-latency or throughput benchmark. No controlled
throughput, percentile-latency or concurrency benchmark has yet been
measured. Market data is sample CSV data, not a live feed.

## 7. Trade-Off Analysis & Scalability Limits

The modular design improves testability. Decimal prioritizes decimal
financial arithmetic over raw floating-point throughput. CSV simplifies
reproducibility but is not intended for concurrent production ingestion.
A single flat yield is simpler than a bootstrapped curve but cannot
represent term-structure effects.

At 10× workload, areas to profile include repeated schedule generation,
per-bond pricing, CSV loading and API concurrency. Potential
improvements include caching unchanged schedules, batch valuation,
persistent market-data storage, curve-based pricing and load testing
before selecting infrastructure changes.

## 8. AI Assistance Audit Log (Mandatory)

**Tool used:** OpenAI ChatGPT (GPT-6), for architecture guidance,
implementation support, debugging, test design and documentation.

**Example of an issue and correction:** The initial dashboard import
setup did not ensure the project root was on Python's import path.
Running `streamlit run dashboard/app.py` raised
`ModuleNotFoundError: No module named 'src'`. This was diagnosed as an
import-path issue, not a pricing defect. The correction added the
project root, derived using `Path(__file__).resolve().parents[1]`, to
`sys.path` before importing `src` modules; package `__init__.py` files
were also added. The dashboard could then resolve the modules.

