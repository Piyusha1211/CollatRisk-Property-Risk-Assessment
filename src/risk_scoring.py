import math
import numbers

import numpy as np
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
    "last_review_days",
]

VALUATION_THRESHOLD_PCT = 15


def convert_boolean(value):
    """Convert recognized Boolean values; reject missing or ambiguous values."""
    if isinstance(value, (bool, np.bool_)):
        return bool(value)

    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"true", "1", "yes", "y"}:
            return True
        if normalized in {"false", "0", "no", "n"}:
            return False

    if isinstance(value, numbers.Real) and value in (0, 1):
        return bool(value)

    raise ValueError(
        f"Invalid Boolean value {value!r}; expected true/false, "
        "1/0, yes/no, or y/n."
    )


def clean_data(df):
    """Validate and clean uploaded property records before scoring."""
    df = df.copy()

    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(
            f"Missing required columns: {', '.join(sorted(missing))}"
        )

    df = df[REQUIRED_COLUMNS].copy()

    if df.empty:
        raise ValueError("No property records were provided.")

    for column in ("property_id", "city"):
        if df[column].isna().any():
            raise ValueError(
                f"{column.replace('_', ' ').title()} cannot be missing."
            )

        df[column] = df[column].map(str).str.strip()
        if (df[column] == "").any():
            raise ValueError(
                f"{column.replace('_', ' ').title()} cannot be blank."
            )

    if df["property_id"].duplicated().any():
        raise ValueError("Duplicate property IDs found.")

    numeric_columns = [
        "declared_value_lakh",
        "market_value_lakh",
        "last_review_days",
    ]

    for column in numeric_columns:
        numeric_values = pd.to_numeric(df[column], errors="coerce")
        invalid = numeric_values.isna()

        if invalid.any():
            indices = numeric_values.index[invalid].tolist()
            raise ValueError(
                f"Column '{column}' contains missing or invalid numeric "
                f"values at row index(es): {indices}."
            )

        finite = np.isfinite(numeric_values.astype(float).to_numpy())
        if not finite.all():
            indices = numeric_values.index[~finite].tolist()
            raise ValueError(
                f"Column '{column}' must contain finite values; "
                f"invalid row index(es): {indices}."
            )

        df[column] = numeric_values

    if (df[numeric_columns] < 0).any().any():
        raise ValueError("Negative values are not allowed.")

    if (df["market_value_lakh"] <= 0).any():
        raise ValueError("Market value must be greater than zero.")

    boolean_columns = [
        "ownership_match",
        "encumbrance_flag",
        "documents_complete",
        "data_consistent",
    ]

    for column in boolean_columns:
        converted = []
        for index, value in df[column].items():
            try:
                converted.append(convert_boolean(value))
            except ValueError as exc:
                raise ValueError(
                    f"Invalid Boolean value in column '{column}' "
                    f"at row index {index!r}: {value!r}."
                ) from exc
        df[column] = converted

    return df


def calculate_valuation_indicators(row):
    """Compare declared value with the supplied market value."""
    declared_value = float(row["declared_value_lakh"])
    market_value = float(row["market_value_lakh"])

    if not math.isfinite(declared_value) or declared_value < 0:
        raise ValueError("Declared value must be finite and non-negative.")

    if not math.isfinite(market_value) or market_value <= 0:
        raise ValueError(
            "Market value must be finite and greater than zero."
        )

    difference = declared_value - market_value
    difference_pct = abs(difference) / market_value * 100

    if difference > 0:
        position = "Above market"
    elif difference < 0:
        position = "Below market"
    else:
        position = "At market"

    return {
        "valuation_difference_lakh": abs(difference),
        "valuation_difference_pct": difference_pct,
        "valuation_position": position,
        "valuation_threshold_triggered": (
            difference_pct > VALUATION_THRESHOLD_PCT
        ),
    }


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

    if "valuation_threshold_triggered" in row:
        threshold_triggered = row["valuation_threshold_triggered"]
    else:
        threshold_triggered = calculate_valuation_indicators(
            row
        )["valuation_threshold_triggered"]

    if threshold_triggered:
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

    valuation_results = pd.DataFrame(
        [
            calculate_valuation_indicators(row)
            for _, row in df.iterrows()
        ],
        index=df.index,
    )
    df = pd.concat([df, valuation_results], axis=1)

    results = df.apply(calculate_risk, axis=1)

    df["risk_score"] = [result[0] for result in results]
    df["risk_reasons"] = [
        ", ".join(result[1]) if result[1] else "No configured risk flags"
        for result in results
    ]
    df["risk_level"] = df["risk_score"].apply(classify_risk)
    df["recommendation"] = df["risk_level"].map({
        "Low": "Continue to next verification stage",
        "Medium": "Request additional review",
        "High": "Escalate for legal and credit review",
    })

    return df
