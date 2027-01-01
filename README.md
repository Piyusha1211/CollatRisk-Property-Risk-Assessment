# CollatRisk | Property Risk Assessment & Financial Valuation Platform

**A Python-based FinTech decision-support application combining property risk intelligence, financial analysis and business valuation.**

<p align="center">
  <a href="https://collatrisk-property-risk-assessment-s5k6r2fw94sfixecmmz9tz.streamlit.app/">
    <img src="https://img.shields.io/badge/Live%20Demo-Open%20Application-FF4B4B?logo=streamlit&logoColor=white" alt="Live Demo">
  </a>
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-Framework-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Tests-114%20Passed-success" alt="Tests">
</p>

---

## Overview

CollatRisk is an interactive financial analytics application designed to demonstrate how property risk assessment, financial statement analysis and business valuation can be brought together in a single platform.

The application combines rule-based risk scoring, property valuation indicators, DCF modelling, comparable company analysis and financial ratio calculations.

## Application Modules

### 1. Property Risk Intelligence

- Portfolio dashboard and risk distribution.
- Property register and individual property investigation.
- Rule-based collateral risk scoring.
- Ownership, encumbrance and documentation risk indicators.
- Property valuation variance analysis.
- High-risk alerts and city-level exposure.
- CSV import/export and SQLite assessment history.

### 2. Discounted Cash Flow (DCF) Valuation

Five-year FCFF-based business valuation incorporating:

- Revenue and operating projections.
- EBITDA, EBIT, tax and NOPAT.
- Capital expenditure and working capital changes.
- WACC and Gordon Growth terminal value.
- Enterprise value and equity value.

### 3. Comparable Company Analysis

Market-multiples-based valuation using:

- EV / Revenue
- EV / EBITDA
- Price / Earnings (P/E)

Calculates peer multiples, median benchmarks and implied enterprise or equity value.

### 4. Financial Ratio Analysis

Comparative analysis across three financial periods, covering 12 ratios.

| Category | Ratios |
|---|---|
| Profitability | Gross Profit Margin, EBITDA Margin, Net Profit Margin, ROA, ROE |
| Liquidity | Current Ratio, Quick Ratio |
| Leverage | Debt-to-Equity, Debt-to-Assets, Interest Coverage |
| Efficiency | Asset Turnover, Receivables Turnover |

Includes prior-period and current-period comparisons, absolute changes and average-balance calculations for ROA and ROE.

---

## Application Screenshots

Add actual application screenshots to the `screenshots/` folder and use the following references:

| Workspace | Screenshot |
|---|---|
| Property Risk Intelligence | `screenshots/property-risk-dashboard.png` |
| Property Valuation Analysis | `screenshots/property-valuation-analysis.png` |
| DCF Valuation | `screenshots/dcf-valuation.png` |
| Comparable Company Analysis | `screenshots/comparable-company-analysis.png` |
| Financial Ratio Analysis | `screenshots/financial-ratio-analysis.png` |

<!-- Add screenshots here after uploading the actual images to the screenshots folder. -->

---

## Risk Scoring Framework

The property risk engine uses an illustrative weighted scoring methodology.

| Risk Indicator | Weight |
|---|---:|
| Ownership mismatch | 30 |
| Encumbrance flag | 25 |
| Valuation difference above 15% | 20 |
| Incomplete documentation | 15 |
| Data inconsistency | 10 |
| **Maximum Score** | **100** |

| Risk Category | Score |
|---|---:|
| Low | 0–30 |
| Medium | 31–60 |
| High | 61–100 |

These are prototype assumptions, not validated banking or regulatory standards.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic and financial modelling |
| Streamlit | Interactive user interface |
| Pandas & NumPy | Data processing and numerical calculations |
| Plotly | Data visualisation |
| SQLite | Data persistence and assessment history |
| Pytest | Automated testing |
| Git & GitHub | Version control |

## Data Integrity & Validation

- Structured property data validation.
- Numeric, Boolean and identifier checks.
- SQLite-based record persistence.
- Insert and update handling.
- Record hashing and assessment history.
- Duplicate-history prevention.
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
├── screenshots/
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

## Installation & Execution

**1. Clone the repository**

```bash
git clone https://github.com/Piyusha1211/CollatRisk-Property-Risk-Assessment.git
cd CollatRisk-Property-Risk-Assessment
```

**2. Create a virtual environment**

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Launch the application**

```bash
streamlit run app.py
```

## Testing

Run the automated test suite:

```bash
python -m pytest -v
```

**Latest verified result: 114 tests passed.**

Tests cover property validation, risk scoring, database operations, valuation indicators, DCF, comparable company analysis and financial ratio calculations.

## Scope & Limitations

- Uses illustrative property records and financial assumptions.
- Risk weights are prototype configurations.
- Valuation outputs depend on user-provided inputs.
- Does not independently verify ownership, encumbrances or market values.
- AI-powered document extraction, OCR, external banking integrations and production-grade access controls are not implemented.

This is a decision-support prototype, not a production credit approval system or independent property appraisal.

## Author

**Piyusha Satam**
M.Sc. Data Science and Big Data Analytics

**Focus:** FinTech | Financial Analysis | Business Valuation | Risk Analytics | Python Development

---

<p align="center">
  <b>CollatRisk — Bringing Risk Intelligence and Financial Valuation Together.</b>
</p>


## Data Engineering Extension

The repository includes a reproducible ETL workflow for property portfolio data.

### Pipeline stages

1. **Extract:** reads the source property CSV.
2. **Validate:** checks required columns, missing values, numeric ranges, Boolean fields and duplicate property IDs.
3. **Transform:** standardizes values and derives valuation variance in lakh and percentage terms.
4. **Load:** upserts accepted records into the dedicated SQLite `property_analytics` table.
5. **Report:** writes an ETL quality report with accepted/rejected row counts and row-level issues.

Run locally:

```bash
python -m src.data_pipeline --input data/properties.csv --database collatrisk.db --report reports/etl_quality_report.json
```

### SQL analytics

`sql/property_analytics.sql` defines a view for primary risk flags and review freshness, followed by a city-level portfolio aggregation query. Execute it after the ETL has created and populated `property_analytics`.

### Optional PySpark implementation

`src/spark_pipeline.py` provides a distributed-processing equivalent that writes Parquet output. PySpark is deliberately optional so the existing Streamlit application and standard test suite do not require a Spark runtime.

```bash
pip install pyspark
python -m src.spark_pipeline --input data/properties.csv --output data/spark_output
```

### CI/CD

`.github/workflows/ci.yml` runs the automated test suite and an ETL smoke test on pushes and pull requests. This is GitHub Actions CI; deployment automation is not configured.

### Cloud platform scope

The project does not currently include a deployed Azure Data Factory pipeline or a Databricks workspace. The PySpark job is a local implementation that can be adapted for Databricks. `docs/azure_data_factory_design.md` documents the proposed cloud orchestration and the remaining deployment steps. Azure Data Factory and Databricks deployment are not claimed as completed.
