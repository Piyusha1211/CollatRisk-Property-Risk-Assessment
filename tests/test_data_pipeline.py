import sqlite3
import pandas as pd
import pytest
from src.data_pipeline import validate_and_transform, load_to_sqlite, run_pipeline

def sample_data():
    return pd.DataFrame([
        {"property_id":"T001","city":"Pune","declared_value_lakh":50,"market_value_lakh":55,
         "ownership_match":"True","encumbrance_flag":"False","documents_complete":"True",
         "data_consistent":"True","last_review_days":20},
        {"property_id":"T002","city":"Mumbai","declared_value_lakh":80,"market_value_lakh":75,
         "ownership_match":"False","encumbrance_flag":"True","documents_complete":"False",
         "data_consistent":"True","last_review_days":120},
    ])

def test_transform_derives_variance():
    clean, report = validate_and_transform(sample_data())
    assert len(clean) == 2
    assert clean.loc[0, "valuation_difference_lakh"] == 5
    assert clean.loc[0, "valuation_difference_pct"] == 10
    assert report["accepted_rows"] == 2 and report["rejected_rows"] == 0

def test_duplicate_ids_are_rejected():
    raw = pd.concat([sample_data(), sample_data().iloc[[0]]], ignore_index=True)
    clean, report = validate_and_transform(raw)
    assert len(clean) == 2 and report["rejected_rows"] == 1

def test_invalid_value_is_rejected():
    raw = sample_data(); raw.loc[0, "declared_value_lakh"] = -1
    clean, report = validate_and_transform(raw)
    assert "T001" not in clean["property_id"].tolist()
    assert report["rejected_rows"] == 1

def test_missing_column_raises():
    with pytest.raises(ValueError, match="Missing required columns"):
        validate_and_transform(sample_data().drop(columns=["city"]))

def test_sqlite_load_is_idempotent(tmp_path):
    clean, _ = validate_and_transform(sample_data()); db = tmp_path / "test.db"
    assert load_to_sqlite(clean, db) == 2
    assert load_to_sqlite(clean, db) == 2
    with sqlite3.connect(db) as conn:
        assert conn.execute("SELECT COUNT(*) FROM property_analytics").fetchone()[0] == 2

def test_end_to_end_report(tmp_path):
    source = tmp_path / "properties.csv"; sample_data().to_csv(source, index=False)
    report_path = tmp_path / "reports" / "quality.json"
    report = run_pipeline(source, tmp_path / "analytics.db", report_path)
    assert report["loaded_rows"] == 2 and report_path.exists()
