# CollatRisk | Property Risk Assessment & Financial Valuation Platform

**An integrated Python-based FinTech application for property risk intelligence, financial analysis and business valuation.**

<p align="center">
  <a href="https://collatrisk-property-risk-assessment-s5k6r2fw94sfixecmmz9tz.streamlit.app/?utm_source=chatgpt.com">
    <img src="https://img.shields.io/badge/Live%20Demo-Launch%20Application-FF4B4B?logo=streamlit&amp;logoColor=white" alt="Live Demo">
  </a>
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&amp;logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Framework-Streamlit-FF4B4B?logo=streamlit&amp;logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&amp;logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Tests-114%20Passed-success" alt="Tests">
</p>

<p align="center">
  <a href="https://collatrisk-property-risk-assessment-s5k6r2fw94sfixecmmz9tz.streamlit.app/?utm_source=chatgpt.com">Live Application</a> |
  <a href="https://github.com/Piyusha1211/CollatRisk-Property-Risk-Assessment">GitHub Repository</a>
</p>

---

## Overview

CollatRisk is a financial decision-support prototype that brings together property collateral risk assessment, financial statement analysis and business valuation in a single interactive application.

It combines rule-based risk scoring, property valuation indicators, financial ratio analysis and valuation models to demonstrate how data analytics and financial modelling can support risk assessment and financial decision-making.

## Application Features

### 1. Property Risk Intelligence

- Portfolio-level risk dashboard and risk distribution.
- Property register and individual property investigation.
- Rule-based collateral risk scoring.
- Ownership mismatch, encumbrance and documentation risk indicators.
- Property valuation variance analysis.
- High-risk alerts and city-level exposure analysis.
- CSV import and export.
- SQLite-based assessment history and data persistence.

**Valuation indicators include:**

- Absolute difference between declared and market value.
- Percentage valuation difference.
- Below-market, above-market and at-market classification.
- Alert when valuation difference exceeds 15%.

### 2. Business Valuation – Discounted Cash Flow (DCF)

A five-year FCFF-based valuation model incorporating:

- Revenue and operating projections.
- EBITDA, EBIT, taxes and NOPAT.
- Capital expenditure and changes in working capital.
- Free Cash Flow to Firm (FCFF).
- Weighted Average Cost of Capital (WACC).
- Gordon Growth terminal value.
- Enterprise value and equity value.

### 3. Comparable Company Analysis (CCA)

A trading-multiples valuation model using:

- EV / Revenue
- EV / EBITDA
- Price / Earnings (P/E)

The model calculates peer valuation multiples, derives median multiples and estimates implied enterprise or equity value for a subject company.

### 4. Financial Ratio Analysis

A three-period financial statement comparison covering 12 financial ratios.

| Category            | Financial Ratios                                                |
| ------------------- | --------------------------------------------------------------- |
| Profitability       | Gross Profit Margin, EBITDA Margin, Net Profit Margin, ROA, ROE |
| Liquidity           | Current Ratio, Quick Ratio                                      |
| Leverage & Solvency | Debt-to-Equity, Debt-to-Assets, Interest Coverage               |
| Efficiency          | Asset Turnover, Receivables Turnover                            |

The analysis includes prior-period and current-period values, absolute changes and average-balance calculations for ROA and ROE.

---

## Property Risk Scoring Methodology

The prototype uses a weighted, rule-based risk scoring framework.

| Risk Indicator                 |  Weight |
| ------------------------------ | ------: |
| Ownership mismatch             |      30 |
| Encumbrance flag               |      25 |
| Valuation difference above 15% |      20 |
| Incomplete documentation       |      15 |
| Data inconsistency             |      10 |
| **Maximum Score**              | **100** |

**Risk classification**

| Risk Category |  Score |
| ------------- | -----: |
| Low           |   0–30 |
| Medium        |  31–60 |
| High          | 61–100 |

These weights and risk bands are illustrative prototype assumptions, not validated banking policies or regulatory standards.

## Technology Stack

| Technology   | Application                                  |
| ------------ | -------------------------------------------- |
| Python       | Application logic and financial calculations |
| Streamlit    | Interactive application interface            |
| Pandas       | Data processing and analysis                 |
| NumPy        | Numerical operations                         |
| Plotly       | Interactive visualisations                   |
| SQLite       | Database and assessment history              |
| Pytest       | Automated testing                            |
| Git & GitHub | Version control                              |

## Data Integrity & Validation

The application incorporates:

- Required-field and data-type validation.
- Numeric and Boolean input validation.
- Property identifier validation.
- SQLite record persistence.
- Insert and update handling.
- Record hashing for change identification.
- Assessment history and duplicate-history prevention.
- Database migration support.

## Project Structure

```text
CollatRisk-Property-Risk-Assessment/
│
├── app.py
├── requirements.txt
├── README.md
│
├── data/
│   └── properties.csv
│
├── src/
│   ├── risk_scoring.py
│   ├── database.py
│   ├── dcf_valuation.py
│   ├── comparable_valuation.py
│   └── financial_ratios.py
│
└── tests/
    ├── test_risk_scoring.py
    ├── test_database.py
    ├── test_valuation_indicators.py
    ├── test_dcf_valuation.py
    ├── test_comparable_valuation.py
    └── test_financial_ratios.py
```

## Installation & Local Setup

**1. Clone the repository**

```bash
git clone https://github.com/Piyusha1211/CollatRisk-Property-Risk-Assessment.git

cd CollatRisk-Property-Risk-Assessment
```

**2. Create a virtual environment**

Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Run the application**

```bash
streamlit run app.py
```

## Automated Testing

Execute the test suite:

```bash
python -m pytest -v
```

**Latest verified test result: 114 passed.**

Testing covers risk scoring, data validation, database operations, property valuation indicators, DCF calculations, comparable-company valuation and financial ratio analysis.

## Scope & Limitations

- Property records and default financial inputs are illustrative.
- Risk scoring weights are prototype assumptions.
- Valuation outputs depend on the quality of user-provided data and assumptions.
- The application does not independently verify property ownership, encumbrances or market values.
- AI-powered document extraction, OCR, external banking integrations and production-grade access controls are not implemented.

This project is intended for demonstration and analytical learning. It is not a production credit approval system or an independent property appraisal.

## Author

**Piyusha Satam**
M.Sc. Data Science and Big Data Analytics

**Project Focus:** FinTech | Financial Analysis | Business Valuation | Risk Analytics | Python | Automation

---

<p align="center">
  <b>CollatRisk - Bringing Risk Intelligence and Financial Valuation Together.</b>
</p>
