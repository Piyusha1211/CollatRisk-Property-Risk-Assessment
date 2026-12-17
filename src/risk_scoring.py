
import pandas as pd


REQUIRED_COLUMNS = [
    "property_id",
    "city",
    "declared_value_lakh",
    "market_value_lakh",
    "ownership_match",
    "encumbrance_flag",
    "documents_complete",
    "data_consistent",
    "last_review_days"
]


def convert_boolean(value):
    """Convert common CSV values into Python booleans."""
    if isinstance(value, bool):
        return value

    return str(value).strip().lower() in [
        "true", "1", "yes", "y"
    ]


def clean_data(df):
    """Validate and clean uploaded property records."""

    df = df.copy()

    missing = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {', '.join(sorted(missing))}"
        )

    df = df[REQUIRED_COLUMNS].copy()

    df["property_id"] = (
        df["property_id"].astype(str).str.strip()
    )

    df["city"] = df["city"].astype(str).str.strip()

    if (df["property_id"] == "").any():
        raise ValueError("Property IDs cannot be blank.")

    if df["property_id"].duplicated().any():
        raise ValueError("Duplicate property IDs found.")

    numeric_columns = [
        "declared_value_lakh",
        "market_value_lakh",
        "last_review_days"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column], errors="raise"
        )

    if (df[numeric_columns] < 0).any().any():
        raise ValueError("Negative values are not allowed.")

    if (df["market_value_lakh"] <= 0).any():
        raise ValueError("Market value must be greater than zero.")

    boolean_columns = [
        "ownership_match",
        "encumbrance_flag",
        "documents_complete",
        "data_consistent"
    ]

    for column in boolean_columns:
        df[column] = df[column].apply(convert_boolean)

    return df


def calculate_risk(row):
    """Calculate an illustrative rule-based collateral risk score."""

    score = 0
    reasons = []

    if not row["ownership_match"]:
        score += 30
        reasons.append("Ownership mismatch")

    if row["encumbrance_flag"]:
        score += 25
        reasons.append("Recorded encumbrance flag")

    valuation_difference = (
        abs(
            row["declared_value_lakh"]
            - row["market_value_lakh"]
        ) / row["market_value_lakh"]
    ) * 100

    if valuation_difference > 15:
        score += 20
        reasons.append("Significant valuation difference")

    if not row["documents_complete"]:
        score += 15
        reasons.append("Incomplete documents")

    if not row["data_consistent"]:
        score += 10
        reasons.append("Inconsistent property information")

    return min(score, 100), reasons


def classify_risk(score):

    if score <= 30:
        return "Low"

    elif score <= 60:
        return "Medium"

    return "High"


def assess_properties(df):

    df = clean_data(df)

    results = df.apply(calculate_risk, axis=1)

    df["risk_score"] = [result[0] for result in results]

    df["risk_reasons"] = [
        ", ".join(result[1]) if result[1] else "No configured risk flags"
        for result in results
    ]

    df["risk_level"] = df["risk_score"].apply(
        classify_risk
    )

    df["recommendation"] = df["risk_level"].map({
        "Low": "Continue to next verification stage",
        "Medium": "Request additional review",
        "High": "Escalate for legal and credit review"
    })

    return df