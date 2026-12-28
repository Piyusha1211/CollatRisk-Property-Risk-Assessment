import pandas as pd
import pytest

from src.risk_scoring import assess_properties, classify_risk, clean_data


BASE_PROPERTY = {
    "property_id": "P001",
    "city": "Pune",
    "declared_value_lakh": 100,
    "market_value_lakh": 100,
    "ownership_match": True,
    "encumbrance_flag": False,
    "documents_complete": True,
    "data_consistent": True,
    "last_review_days": 10,
}


def make_data(**updates):
    record = BASE_PROPERTY.copy()
    record.update(updates)
    return pd.DataFrame([record])


def test_existing_risk_weights_and_classification_are_preserved():
    data = make_data(
        property_id="P003",
        city="Nashik",
        declared_value_lakh=45,
        market_value_lakh=50,
        ownership_match=False,
        encumbrance_flag=True,
        documents_complete=False,
        data_consistent=False,
        last_review_days=180,
    )

    result = assess_properties(data).iloc[0]

    assert result["risk_score"] == 80
    assert result["risk_level"] == "High"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (True, True),
        (False, False),
        (" YES ", True),
        ("no", False),
        ("y", True),
        ("N", False),
        ("1", True),
        ("0", False),
        (1, True),
        (0, False),
    ],
)
def test_recognized_boolean_values_are_normalized(value, expected):
    result = clean_data(make_data(ownership_match=value))
    assert bool(result.loc[0, "ownership_match"]) == expected


@pytest.mark.parametrize("value", ["maybe", "2", "", None, pd.NA])
def test_invalid_boolean_values_are_rejected(value):
    with pytest.raises(ValueError, match="ownership_match"):
        assess_properties(make_data(ownership_match=value))


@pytest.mark.parametrize(
    "column",
    ["declared_value_lakh", "market_value_lakh", "last_review_days"],
)
@pytest.mark.parametrize(
    "value",
    [None, float("nan"), "not-a-number", float("inf"), float("-inf")],
)
def test_missing_invalid_or_non_finite_numeric_values_are_rejected(column, value):
    with pytest.raises(ValueError, match=column):
        assess_properties(make_data(**{column: value}))


@pytest.mark.parametrize(
    ("column", "value"),
    [
        ("property_id", None),
        ("property_id", float("nan")),
        ("property_id", "  "),
        ("city", None),
        ("city", "  "),
    ],
)
def test_missing_or_blank_property_identity_fields_are_rejected(column, value):
    with pytest.raises(ValueError):
        assess_properties(make_data(**{column: value}))


def test_zero_market_value_is_rejected():
    with pytest.raises(ValueError, match="Market value"):
        assess_properties(make_data(market_value_lakh=0))


@pytest.mark.parametrize("declared_value", [85, 115])
def test_exactly_fifteen_percent_valuation_difference_does_not_add_risk(
    declared_value,
):
    result = assess_properties(
        make_data(declared_value_lakh=declared_value)
    ).iloc[0]

    assert result["risk_score"] == 0


@pytest.mark.parametrize("declared_value", [84.9, 115.1])
def test_valuation_difference_above_fifteen_percent_adds_existing_weight(
    declared_value,
):
    result = assess_properties(
        make_data(declared_value_lakh=declared_value)
    ).iloc[0]

    assert result["risk_score"] == 20
    assert "Significant valuation difference" in result["risk_reasons"]


def test_empty_property_data_is_rejected():
    with pytest.raises(ValueError, match="No property records"):
        assess_properties(make_data().iloc[0:0])


def test_duplicate_property_ids_are_rejected():
    first = make_data().iloc[0].to_dict()
    second = first.copy()
    second["city"] = "Mumbai"

    with pytest.raises(ValueError, match="Duplicate property IDs"):
        assess_properties(pd.DataFrame([first, second]))


def test_risk_classification_boundaries():
    assert classify_risk(30) == "Low"
    assert classify_risk(31) == "Medium"
    assert classify_risk(60) == "Medium"
    assert classify_risk(61) == "High"