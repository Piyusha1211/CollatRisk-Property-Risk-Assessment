import json
import sqlite3

import pandas as pd
import pytest

import src.database as database


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    """Use an isolated temporary database for every test."""
    db_path = tmp_path / "test_collatrisk.db"
    monkeypatch.setattr(database, "DB_PATH", db_path)
    return db_path


def sample_data():
    return pd.DataFrame([{
        "property_id": "PROP001",
        "city": "Dubai",
        "declared_value_lakh": 100.0,
        "market_value_lakh": 120.0,
        "ownership_match": True,
        "encumbrance_flag": False,
        "documents_complete": True,
        "data_consistent": True,
        "last_review_days": 30,
        "valuation_difference_lakh": 20.0,
        "valuation_difference_pct": 16.6666666667,
        "valuation_position": "Below market",
        "valuation_threshold_triggered": True,
        "risk_score": 20,
        "risk_level": "Low",
        "risk_reasons": "No significant issues",
        "recommendation": "Continue monitoring",
    }])


def test_insert_new_property(test_db):
    database.save_properties(sample_data())

    properties = database.get_properties()
    history = database.get_assessment_history()

    assert len(properties) == 1
    assert properties.iloc[0]["property_id"] == "PROP001"
    assert properties.iloc[0]["valuation_difference_lakh"] == pytest.approx(20.0)
    assert properties.iloc[0]["valuation_difference_pct"] == pytest.approx(
        16.6666666667
    )
    assert properties.iloc[0]["valuation_position"] == "Below market"
    assert int(properties.iloc[0]["valuation_threshold_triggered"]) == 1
    assert len(history) == 1
    snapshot = json.loads(history.iloc[0]["snapshot_json"])
    assert snapshot["valuation_difference_lakh"] == pytest.approx(20.0)
    assert snapshot["valuation_difference_pct"] == pytest.approx(16.6666666667)
    assert snapshot["valuation_position"] == "Below market"
    assert snapshot["valuation_threshold_triggered"] is True


def test_valuation_indicator_change_updates_record_hash():
    original = sample_data().iloc[0].to_dict()
    changed = original.copy()
    changed["valuation_position"] = "At market"

    original_hash, _ = database.create_record_hash(original)
    changed_hash, _ = database.create_record_hash(changed)

    assert original_hash != changed_hash


def test_unchanged_save_does_not_create_history_or_change_timestamp(test_db):
    data = sample_data()

    database.save_properties(data)
    first_timestamp = database.get_properties().iloc[0]["last_assessed_at"]

    database.save_properties(data)
    properties = database.get_properties()
    history = database.get_assessment_history()

    assert len(properties) == 1
    assert len(history) == 1
    assert properties.iloc[0]["last_assessed_at"] == first_timestamp


def test_changed_property_creates_new_history_entry(test_db):
    data = sample_data()

    database.save_properties(data)
    first_timestamp = database.get_properties().iloc[0]["last_assessed_at"]

    updated_data = data.copy()
    updated_data.loc[0, "market_value_lakh"] = 150.0
    updated_data.loc[0, "valuation_difference_lakh"] = 50.0
    updated_data.loc[0, "valuation_difference_pct"] = 33.3333333333
    updated_data.loc[0, "valuation_position"] = "Below market"
    updated_data.loc[0, "valuation_threshold_triggered"] = True
    updated_data.loc[0, "risk_score"] = 40
    updated_data.loc[0, "risk_level"] = "Medium"

    database.save_properties(updated_data)

    properties = database.get_properties()
    history = database.get_assessment_history()

    assert len(properties) == 1
    assert len(history) == 2
    assert properties.iloc[0]["market_value_lakh"] == 150.0
    assert properties.iloc[0]["risk_score"] == 40
    assert properties.iloc[0]["last_assessed_at"] != first_timestamp


def test_duplicate_property_ids_are_rejected(test_db):
    data = sample_data()
    duplicate = pd.concat([data, data], ignore_index=True)

    with pytest.raises(ValueError, match="Duplicate property IDs"):
        database.save_properties(duplicate)


def test_missing_columns_are_rejected(test_db):
    data = sample_data().drop(columns=["city"])

    with pytest.raises(ValueError, match="Missing database columns"):
        database.save_properties(data)


def test_legacy_database_migration_adds_columns_and_unique_index(test_db):
    with sqlite3.connect(test_db) as connection:
        connection.execute("""
            CREATE TABLE properties (
                property_id TEXT,
                city TEXT NOT NULL,
                declared_value_lakh REAL NOT NULL,
                market_value_lakh REAL NOT NULL,
                ownership_match INTEGER NOT NULL,
                encumbrance_flag INTEGER NOT NULL,
                documents_complete INTEGER NOT NULL,
                data_consistent INTEGER NOT NULL,
                last_review_days INTEGER NOT NULL,
                risk_score INTEGER NOT NULL,
                risk_level TEXT NOT NULL,
                risk_reasons TEXT,
                recommendation TEXT
            )
        """)

    database.initialize_database()

    with sqlite3.connect(test_db) as connection:
        columns = {
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(properties)"
            ).fetchall()
        }

        indexes = connection.execute(
            "PRAGMA index_list(properties)"
        ).fetchall()

    assert "last_assessed_at" in columns
    assert "record_hash" in columns
    assert "valuation_difference_lakh" in columns
    assert "valuation_difference_pct" in columns
    assert "valuation_position" in columns
    assert "valuation_threshold_triggered" in columns

    unique_index_names = {
        row[1] for row in indexes if row[2] == 1
    }
    assert "idx_properties_property_id" in unique_index_names

    database.save_properties(sample_data())

    assert len(database.get_properties()) == 1
    assert len(database.get_assessment_history()) == 1


def test_history_can_be_filtered_by_property_id(test_db):
    database.save_properties(sample_data())

    history = database.get_assessment_history("PROP001")
    empty_history = database.get_assessment_history("UNKNOWN")

    assert len(history) == 1
    assert history.iloc[0]["property_id"] == "PROP001"
    assert empty_history.empty
