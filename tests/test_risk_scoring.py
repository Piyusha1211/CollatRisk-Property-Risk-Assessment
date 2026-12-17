
import pandas as pd
import pytest

from src.risk_scoring import (
    assess_properties,
    classify_risk
)


def test_high_risk_property():

    data = pd.DataFrame([{
        "property_id": "P003",
        "city": "Nashik",
        "declared_value_lakh": 45,
        "market_value_lakh": 50,
        "ownership_match": False,
        "encumbrance_flag": True,
        "documents_complete": False,
        "data_consistent": False,
        "last_review_days": 180
    }])

    result = assess_properties(data)

    assert result.iloc[0]["risk_score"] == 80
    assert result.iloc[0]["risk_level"] == "High"


def test_low_risk_classification():

    assert classify_risk(10) == "Low"


def test_medium_risk_classification():

    assert classify_risk(50) == "Medium"


def test_high_risk_classification():

    assert classify_risk(80) == "High"


def test_duplicate_property_ids():

    data = pd.DataFrame([
        {
            "property_id": "P001",
            "city": "Pune",
            "declared_value_lakh": 50,
            "market_value_lakh": 50,
            "ownership_match": True,
            "encumbrance_flag": False,
            "documents_complete": True,
            "data_consistent": True,
            "last_review_days": 10
        },
        {
            "property_id": "P001",
            "city": "Mumbai",
            "declared_value_lakh": 60,
            "market_value_lakh": 60,
            "ownership_match": True,
            "encumbrance_flag": False,
            "documents_complete": True,
            "data_consistent": True,
            "last_review_days": 10
        }
    ])

    with pytest.raises(ValueError):
        assess_properties(data)
