import pandas as pd
import pytest

from src.risk_scoring import (
    assess_properties,
    calculate_valuation_indicators,
)


def make_property(declared_value, market_value):
    return pd.DataFrame([{
        "property_id": "TEST001",
        "city": "Dubai",
        "declared_value_lakh": declared_value,
        "market_value_lakh": market_value,
        "ownership_match": True,
        "encumbrance_flag": False,
        "documents_complete": True,
        "data_consistent": True,
        "last_review_days": 30,
    }])


@pytest.mark.parametrize(
    "declared,market,expected_difference,expected_pct,expected_position",
    [
        (100, 120, 20, 16.6666666667, "Below market"),
        (120, 100, 20, 20, "Above market"),
        (100, 100, 0, 0, "At market"),
    ],
)
def test_valuation_indicators(
    declared,
    market,
    expected_difference,
    expected_pct,
    expected_position,
):
    result = assess_properties(make_property(declared, market)).iloc[0]

    assert result["valuation_difference_lakh"] == pytest.approx(
        expected_difference
    )
    assert result["valuation_difference_pct"] == pytest.approx(
        expected_pct
    )
    assert result["valuation_position"] == expected_position


@pytest.mark.parametrize(
    "declared,market,expected_trigger,expected_score",
    [
        (85, 100, False, 0),
        (84.9, 100, True, 20),
        (115, 100, False, 0),
        (115.1, 100, True, 20),
    ],
)
def test_valuation_threshold_and_risk_score(
    declared,
    market,
    expected_trigger,
    expected_score,
):
    result = assess_properties(make_property(declared, market)).iloc[0]

    assert bool(result["valuation_threshold_triggered"]) == expected_trigger
    assert result["risk_score"] == expected_score


def test_valuation_indicators_are_returned_with_assessment():
    result = assess_properties(make_property(120, 100))

    expected_columns = {
        "valuation_difference_lakh",
        "valuation_difference_pct",
        "valuation_position",
        "valuation_threshold_triggered",
    }

    assert expected_columns.issubset(result.columns)


def test_market_value_zero_is_rejected():
    with pytest.raises(ValueError, match="Market value must be greater than zero"):
        assess_properties(make_property(100, 0))
