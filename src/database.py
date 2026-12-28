import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


DB_PATH = Path("collatrisk.db")

PROPERTY_COLUMNS = [
    "property_id",
    "city",
    "declared_value_lakh",
    "market_value_lakh",
    "ownership_match",
    "encumbrance_flag",
    "documents_complete",
    "data_consistent",
    "last_review_days",
    "valuation_difference_lakh",
    "valuation_difference_pct",
    "valuation_position",
    "valuation_threshold_triggered",
    "risk_score",
    "risk_level",
    "risk_reasons",
    "recommendation",
]


def get_connection():
    """Create a SQLite connection with foreign key support."""
    connection = sqlite3.connect(DB_PATH, timeout=30)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    """Create database tables and safely migrate existing schema."""
    with closing(get_connection()) as connection:
        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS properties (
                    property_id TEXT PRIMARY KEY,
                    city TEXT NOT NULL,
                    declared_value_lakh REAL NOT NULL,
                    market_value_lakh REAL NOT NULL,
                    ownership_match INTEGER NOT NULL,
                    encumbrance_flag INTEGER NOT NULL,
                    documents_complete INTEGER NOT NULL,
                    data_consistent INTEGER NOT NULL,
                    last_review_days INTEGER NOT NULL,
                    valuation_difference_lakh REAL,
                    valuation_difference_pct REAL,
                    valuation_position TEXT,
                    valuation_threshold_triggered INTEGER,
                    risk_score INTEGER NOT NULL,
                    risk_level TEXT NOT NULL,
                    risk_reasons TEXT,
                    recommendation TEXT,
                    last_assessed_at TEXT,
                    record_hash TEXT
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS assessment_history (
                    history_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    property_id TEXT NOT NULL,
                    assessed_at TEXT NOT NULL,
                    risk_score INTEGER NOT NULL,
                    risk_level TEXT NOT NULL,
                    risk_reasons TEXT,
                    record_hash TEXT NOT NULL,
                    snapshot_json TEXT NOT NULL,
                    UNIQUE(property_id, record_hash)
                )
            """)

            existing_columns = {
                row["name"]
                for row in connection.execute(
                    "PRAGMA table_info(properties)"
                ).fetchall()
            }

            migrations = {
                "last_assessed_at": "TEXT",
                "record_hash": "TEXT",
                "valuation_difference_lakh": "REAL",
                "valuation_difference_pct": "REAL",
                "valuation_position": "TEXT",
                "valuation_threshold_triggered": "INTEGER",
            }

            for column, definition in migrations.items():
                if column not in existing_columns:
                    connection.execute(
                        f"ALTER TABLE properties ADD COLUMN "
                        f"{column} {definition}"
                    )

            connection.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS
                    idx_properties_property_id
                ON properties(property_id)
            """)


def create_record_hash(row):
    """Generate a stable hash for a property assessment."""
    snapshot = {
        column: row[column]
        for column in PROPERTY_COLUMNS
    }

    serialized = json.dumps(
        snapshot,
        sort_keys=True,
        default=str,
        separators=(",", ":"),
        allow_nan=False,
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest(), serialized


def save_properties(df):
    """Save assessments and record each unique property snapshot."""
    missing = set(PROPERTY_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(
            f"Missing database columns: {', '.join(sorted(missing))}"
        )

    df = df[PROPERTY_COLUMNS].copy()

    if df["property_id"].isna().any():
        raise ValueError("Property IDs cannot be missing.")

    if df["property_id"].duplicated().any():
        raise ValueError("Duplicate property IDs found.")

    initialize_database()
    assessed_at = datetime.now(timezone.utc).isoformat()

    with closing(get_connection()) as connection:
        with connection:
            for _, row in df.iterrows():
                record = row.to_dict()
                record_hash, serialized = create_record_hash(record)

                connection.execute("""
                    INSERT INTO properties (
                        property_id,
                        city,
                        declared_value_lakh,
                        market_value_lakh,
                        ownership_match,
                        encumbrance_flag,
                        documents_complete,
                        data_consistent,
                        last_review_days,
                        valuation_difference_lakh,
                        valuation_difference_pct,
                        valuation_position,
                        valuation_threshold_triggered,
                        risk_score,
                        risk_level,
                        risk_reasons,
                        recommendation,
                        last_assessed_at,
                        record_hash
                    )
                    VALUES (
                        :property_id,
                        :city,
                        :declared_value_lakh,
                        :market_value_lakh,
                        :ownership_match,
                        :encumbrance_flag,
                        :documents_complete,
                        :data_consistent,
                        :last_review_days,
                        :valuation_difference_lakh,
                        :valuation_difference_pct,
                        :valuation_position,
                        :valuation_threshold_triggered,
                        :risk_score,
                        :risk_level,
                        :risk_reasons,
                        :recommendation,
                        :last_assessed_at,
                        :record_hash
                    )
                    ON CONFLICT(property_id)
                    DO UPDATE SET
                        city = excluded.city,
                        declared_value_lakh = excluded.declared_value_lakh,
                        market_value_lakh = excluded.market_value_lakh,
                        ownership_match = excluded.ownership_match,
                        encumbrance_flag = excluded.encumbrance_flag,
                        documents_complete = excluded.documents_complete,
                        data_consistent = excluded.data_consistent,
                        last_review_days = excluded.last_review_days,
                        valuation_difference_lakh = excluded.valuation_difference_lakh,
                        valuation_difference_pct = excluded.valuation_difference_pct,
                        valuation_position = excluded.valuation_position,
                        valuation_threshold_triggered = excluded.valuation_threshold_triggered,
                        risk_score = excluded.risk_score,
                        risk_level = excluded.risk_level,
                        risk_reasons = excluded.risk_reasons,
                        recommendation = excluded.recommendation,
                        last_assessed_at = CASE
                            WHEN properties.record_hash IS NOT excluded.record_hash
                            THEN excluded.last_assessed_at
                            ELSE properties.last_assessed_at
                        END,
                        record_hash = excluded.record_hash
                """, {
                    **record,
                    "last_assessed_at": assessed_at,
                    "record_hash": record_hash,
                })

                connection.execute("""
                    INSERT INTO assessment_history (
                        property_id,
                        assessed_at,
                        risk_score,
                        risk_level,
                        risk_reasons,
                        record_hash,
                        snapshot_json
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(property_id, record_hash) DO NOTHING
                """, (
                    record["property_id"],
                    assessed_at,
                    int(record["risk_score"]),
                    record["risk_level"],
                    record["risk_reasons"],
                    record_hash,
                    serialized,
                ))


def get_properties():
    """Retrieve the current property portfolio."""
    initialize_database()

    with closing(get_connection()) as connection:
        return pd.read_sql_query(
            "SELECT * FROM properties ORDER BY property_id",
            connection,
        )


def get_high_risk_properties():
    """Retrieve properties currently classified as high risk."""
    initialize_database()

    with closing(get_connection()) as connection:
        return pd.read_sql_query("""
            SELECT property_id, city, risk_score, risk_level, risk_reasons,
                   valuation_difference_lakh, valuation_difference_pct,
                   valuation_position, valuation_threshold_triggered
            FROM properties
            WHERE risk_level = 'High'
            ORDER BY risk_score DESC
        """, connection)


def get_assessment_history(property_id=None):
    """Retrieve historical assessment records."""
    initialize_database()

    with closing(get_connection()) as connection:
        if property_id is not None:
            return pd.read_sql_query("""
                SELECT *
                FROM assessment_history
                WHERE property_id = ?
                ORDER BY assessed_at DESC, history_id DESC
            """, connection, params=(property_id,))

        return pd.read_sql_query("""
            SELECT *
            FROM assessment_history
            ORDER BY assessed_at DESC, history_id DESC
        """, connection)
