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
    assert len(history) == 1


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
