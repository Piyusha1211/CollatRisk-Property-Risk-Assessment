# 🏦 CollatRisk
### Property Collateral Risk Intelligence & Monitoring System

<p align="center">

**A Fintech Analytics & Risk Assessment Prototype**

[🚀 Live Demo](https://collatrisk-property-risk-assessment-s5k6r2fw94sfixecmmz9tz.streamlit.app/)

</p>

---

## 📌 Project Overview

CollatRisk is a Python-based fintech prototype designed to help financial institutions assess, monitor and analyze property collateral risk.

The application evaluates property records using rule-based risk scoring, identifies potential risk indicators, classifies properties into risk categories and provides an interactive analytics dashboard.

## 🚀 Live Demo

**Explore the application:** [Launch CollatRisk Dashboard](YOUR_STREAMLIT_CLOUD_URL)

*Note: Replace this placeholder with your actual deployed Streamlit application URL.*

## 📸 Application Screenshots

### 1. Portfolio Dashboard

![CollatRisk Dashboard](screenshots/dashboard.png)

### 2. Risk Analytics & Visualization

![Risk Analytics](screenshots/analytics.png)

### 3. Individual Property Investigation

![Property Investigation](screenshots/property-investigation.png)

---

## 💡 Business Problem

Property-backed lending requires financial institutions to evaluate property ownership information, encumbrance indicators, property valuation and document completeness.

Manual assessment can be time-consuming and makes portfolio-level risk monitoring difficult.

## 🎯 Solution

CollatRisk provides a centralized decision-support dashboard that:

- Processes property records.
- Calculates collateral risk scores.
- Identifies potential risk indicators.
- Classifies properties into risk categories.
- Monitors portfolio-level risk.
- Generates actionable recommendations.
- Exports assessment reports.

## ✨ Key Features

- 📂 Property CSV upload and processing
- 🧹 Data validation and cleaning
- 🗄️ SQLite database integration
- 📊 Rule-based collateral risk scoring
- 🚦 Low, Medium and High risk classification
- 📈 Interactive portfolio dashboard
- 🌆 City-wise risk analytics
- 🔍 Individual property investigation
- 🚨 High-risk property alerts
- 📥 Downloadable CSV assessment reports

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
| Git & GitHub | Version control |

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
│
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── src/
│   ├── risk_scoring.py
│   └── database.py
│
├── data/
│   └── properties.csv
│
└── screenshots/
    ├── dashboard.png
    ├── analytics.png
    └── property-investigation.png
```

## ⚙️ Installation & Setup

**1. Clone the repository**

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

**2. Navigate to the project directory**

```bash
cd CollatRisk
```

**3. Create a virtual environment**

```bash
python -m venv .venv
```

**4. Activate the environment**

Windows:

```powershell
.venv\Scripts\activate
```

**5. Install dependencies**

```bash
pip install -r requirements.txt
```

**6. Run the application**

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## 📋 Business Analyst Documentation

This project also demonstrates business analysis and product thinking through:

- Business Requirements Document (BRD)
- User Stories
- Functional Requirements
- Test Cases
- Product Roadmap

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

M.Sc. Data Science & Big Data Analytics

Interested in Data Analytics, Fintech, Business Intelligence and Data-Driven Decision Systems.