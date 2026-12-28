# CollatRisk --- Property Risk Assessment & Financial Valuation Platform

**A Python-based fintech decision-support prototype for collateral risk
assessment, financial analysis and business valuation.**

[![Live
App](https://img.shields.io/badge/Live%20App-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://collatrisk-property-risk-assessment-s5k6r2fw94sfixecmmz9tz.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/Tests-114%20passed-success)](#testing)

**Live application:**
https://collatrisk-property-risk-assessment-s5k6r2fw94sfixecmmz9tz.streamlit.app/\
**Local demo (when running locally):**
http://localhost:8504/\
**Repository:**
https://github.com/Piyusha1211/CollatRisk-Property-Risk-Assessment

------------------------------------------------------------------------

## Overview

CollatRisk brings together property collateral risk monitoring and core
financial analysis workflows in one Streamlit application. It combines
rule-based risk scoring, data validation, persistent assessment history,
financial ratio analysis and valuation models.

The project is designed as a demonstrable decision-support prototype. It
is not a production lending system, independent property appraisal,
credit approval engine or AI document-extraction product.

## Application workspaces

### 1. Property Risk Intelligence

-   Portfolio-level dashboard and risk distribution.
-   Property register and individual property investigation.
-   High-risk property alerts and city-level exposure analysis.
-   CSV-based property data import and export.
-   Strict validation of required fields, numeric values, property
    identifiers and Boolean inputs.
-   SQLite persistence for property assessments.

### 2. Property Valuation Indicators

The application calculates:

-   Absolute difference between declared and market value.
-   Percentage valuation difference relative to market value.
-   Valuation position: below market, above market or at market.
-   A threshold indicator for valuation differences greater than 15%.

The valuation threshold contributes to the existing property risk score;
it is not an independent property appraisal.

### 3. Business Valuation --- Discounted Cash Flow

A five-year FCFF-based DCF model calculates:

-   Revenue and operating projections.
-   EBITDA, EBIT, taxes and NOPAT.
-   Capital expenditure and changes in working capital.
-   Free Cash Flow to Firm (FCFF).
-   Discounted forecast cash flows and terminal value using the Gordon
    Growth method.
-   Enterprise value and equity value after net debt.

The model validates key assumptions, including forecast inputs, tax
rate, WACC and terminal growth.

### 4. Comparable Company Analysis

A trading-multiples model calculates peer valuation multiples:

-   EV / Revenue
-   EV / EBITDA
-   Price / Earnings (P/E)

It derives median peer multiples and applies relevant multiples to
subject-company financials to estimate implied enterprise value or
equity value. Peers with non-positive EBITDA or net income are excluded
from the corresponding multiples.

### 5. Financial Ratio Analysis

A three-period comparison engine calculates 12 financial ratios:

  -----------------------------------------------------------------------
  Category                            Ratios
  ----------------------------------- -----------------------------------
  Profitability                       Gross profit margin, EBITDA margin,
                                      net profit margin, return on assets
                                      (ROA), return on equity (ROE)

  Liquidity                           Current ratio, quick ratio

  Leverage / solvency                 Debt-to-equity, debt-to-assets,
                                      interest coverage

  Efficiency                          Asset turnover, receivables
                                      turnover
  -----------------------------------------------------------------------

The comparison uses three chronological statements so ROA and ROE can
use average asset and equity balances for the two periods being
compared. It displays prior-period values, current-period values and
absolute changes. Undefined ratios are shown as unavailable rather than
causing division-by-zero errors.

## Property risk scoring methodology

The property risk prototype uses the following illustrative rule-based
weights:

  Risk indicator                      Weight
  -------------------------------- ---------
  Ownership mismatch                      30
  Encumbrance flag                        25
  Valuation difference above 15%          20
  Incomplete documentation                15
  Data inconsistency                      10
  **Maximum score**                  **100**

Risk bands:

-   **Low:** 0--30
-   **Medium:** 31--60
-   **High:** 61--100

These weights and bands are prototype assumptions, not a validated bank
policy or regulatory standard.

## Data integrity and audit history

The property assessment database uses SQLite and includes:

-   Validated property records.
-   Insert/update handling for existing property identifiers.
-   Record hashes to identify changes in assessed data.
-   Assessment history that records distinct property snapshots.
-   Duplicate-history prevention when unchanged records are saved.
-   Database migration support for earlier schema versions.

## Technology stack

  Technology     Use
  -------------- ----------------------------------------------------
  Python         Application logic and financial models
  Streamlit      Interactive application and forms
  Pandas         Tabular data processing and reporting
  NumPy          Numerical and data operations
  Plotly         Interactive visual analytics
  SQLite         Persistent property records and assessment history
  Pytest         Automated unit and validation tests
  Git / GitHub   Version control and source management

## Project structure

``` text
CollatRisk-Property-Risk-Assessment/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   └── properties.csv
├── src/
│   ├── risk_scoring.py
│   ├── database.py
│   ├── dcf_valuation.py
│   ├── comparable_valuation.py
│   └── financial_ratios.py
└── tests/
    ├── test_risk_scoring.py
    ├── test_database.py
    ├── test_valuation_indicators.py
    ├── test_dcf_valuation.py
    ├── test_comparable_valuation.py
    └── test_financial_ratios.py
```

## Run locally

### 1. Clone the repository

``` bash
git clone https://github.com/Piyusha1211/CollatRisk-Property-Risk-Assessment.git
cd CollatRisk-Property-Risk-Assessment
```

### 2. Create and activate a virtual environment

Windows PowerShell:

``` powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS / Linux:

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

``` bash
pip install -r requirements.txt
```

### 4. Launch the application

``` bash
streamlit run app.py
```

Open the local URL shown in the terminal.

## Testing

Run the complete automated test suite:

``` bash
python -m pytest -v
```

**Latest verified result: 114 tests passed.**

The test suite covers property data validation, risk scoring, valuation
indicators, database persistence and history, DCF calculations,
comparable-company valuation and financial ratio calculations.

## Current scope and limitations

-   Property records and default financial inputs are illustrative;
    replace them with verified data before analysis.
-   Property risk scores are rule-based and configurable prototype
    assumptions.
-   DCF and comparable-company outputs depend on the quality and
    consistency of user-provided assumptions and financial inputs.
-   The application does not independently verify property ownership,
    encumbrances, market values or company financial statements.
-   AI-powered document extraction, OCR, external banking integrations
    and production-grade access controls are not currently implemented.

## Author

**Piyusha Satam**\
M.Sc. Data Science and Big Data Analytics

Project focus: FinTech, financial analysis, valuation automation, data
validation, risk analytics and Python application development.
