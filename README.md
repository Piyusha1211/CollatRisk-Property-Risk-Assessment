# 🏦 CollatRisk

### Property Collateral Risk Intelligence & Monitoring System

CollatRisk is a Python-based fintech prototype that helps financial institutions assess, monitor and analyze property collateral risk.

**[🚀 Launch the Live Dashboard](https://collatrisk-property-risk-assessment-s5k6r2fw94sfixecmmz9tz.streamlit.app/)**

---

## Table of Contents

- [Overview](#-overview)
- [Application Screenshots](#-application-screenshots)
- [Key Features](#-key-features)
- [Business Problem and Solution](#-business-problem-and-solution)
- [Technology Stack](#-technology-stack)
- [Risk Assessment Methodology](#-risk-assessment-methodology)
- [Project Structure](#-project-structure)
- [Installation and Setup](#-installation-and-setup)
- [Project Documentation](#-project-documentation)
- [Future Enhancements](#-future-enhancements)
- [Disclaimer](#-disclaimer)
- [Author](#-author)

---

## 📌 Overview

The application evaluates property records using rule-based risk scoring, identifies potential risk indicators, classifies properties into risk categories and provides an interactive analytics dashboard.

## 📸 Application Screenshots

### Portfolio Dashboard

![CollatRisk Portfolio Dashboard](screenshots/dashboard.png)

### Risk Analytics and Visualization

![CollatRisk Risk Analytics](screenshots/analytics.png)

### Individual Property Investigation

![CollatRisk Property Investigation](screenshots/property-investigation.png)

## ✨ Key Features

- Strict Boolean and numerical data validation
- Automated data quality checks
- Valuation difference analysis
- Validated collateral risk scoring
- Automated risk classification and recommendations
- Property CSV upload and processing
- Data validation and cleaning
- SQLite database integration
- Rule-based collateral risk scoring
- Low, Medium and High risk classification
- Interactive portfolio dashboard
- City-wise risk analytics
- Individual property investigation
- High-risk property alerts
- Downloadable CSV assessment reports

## 💡 Business Problem and Solution

Property-backed lending requires financial institutions to evaluate ownership information, encumbrance indicators, property valuation and document completeness. Manual assessment is time-consuming and makes portfolio-level risk monitoring difficult.

CollatRisk provides a centralized decision-support dashboard that:

- Processes property records
- Calculates collateral risk scores
- Identifies potential risk indicators
- Classifies properties by risk category
- Monitors portfolio-level risk
- Generates actionable recommendations
- Exports assessment reports

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Pandas | Data processing |
| NumPy | Numerical operations |
| SQLite | Database management |
| SQL | Data querying |
| Streamlit | Interactive web application |
| Plotly | Data visualization |
| Git and GitHub | Version control |

## 📊 Risk Assessment Methodology

The prototype uses illustrative rule-based scoring:

| Risk Indicator | Weight |
|---|---:|
| Ownership mismatch | 30 points |
| Encumbrance flag | 25 points |
| Valuation difference above 15% | 20 points |
| Incomplete documentation | 15 points |
| Data inconsistency | 10 points |

### Risk Classification

- 🟢 Low Risk: 0–30
- 🟠 Medium Risk: 31–60
- 🔴 High Risk: 61–100

## 📁 Project Structure

```text
CollatRisk/
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
├── src/
│   ├── risk_scoring.py
│   └── database.py
├── data/
│   └── properties.csv
├── docs/
│   ├── business_requirements.md
│   ├── user_stories.md
│   ├── test_cases.md
│   └── product_roadmap.md
└── screenshots/
    ├── dashboard.png
    ├── analytics.png
    └── property-investigation.png
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Piyusha1211/CollatRisk-Property-Risk-Assessment.git
cd CollatRisk-Property-Risk-Assessment
```

### 2. Create and activate a virtual environment

Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## 📋 Project Documentation

- [Business Requirements Document](docs/business_requirements.md)
- [User Stories](docs/user_stories.md)
- [Test Cases](docs/test_cases.md)
- [Product Roadmap](docs/product_roadmap.md)

## 🔮 Future Enhancements

- OCR-based property document extraction
- Automated document completeness checks
- AI-assisted document intelligence
- Automated collateral monitoring
- Banking API integration
- Advanced portfolio risk reporting

## ⚠️ Disclaimer

CollatRisk uses synthetic property records and illustrative rule-based scoring. It is an educational fintech prototype and does not provide legal ownership verification, actual property valuation or loan approval decisions.

## 👩‍💻 Author

**Piyusha Satam**

M.Sc. Data Science and Big Data Analytics

Interested in Data Analytics, Fintech, Business Intelligence and Data-Driven Decision Systems.