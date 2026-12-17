
import sqlite3
import pandas as pd

DB_PATH = "collatrisk.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS properties (
            property_id TEXT PRIMARY KEY,
            city TEXT,
            declared_value_lakh REAL,
            market_value_lakh REAL,
            ownership_match INTEGER,
            encumbrance_flag INTEGER,
            documents_complete INTEGER,
            data_consistent INTEGER,
            last_review_days INTEGER,
            risk_score INTEGER,
            risk_level TEXT,
            risk_reasons TEXT,
            recommendation TEXT
        )
    """)

    connection.commit()
    connection.close()


def save_properties(df):

    initialize_database()

    connection = get_connection()

    connection.execute("DELETE FROM properties")

    df.to_sql(
        "properties",
        connection,
        if_exists="append",
        index=False
    )

    connection.commit()
    connection.close()

def get_properties():

    initialize_database()

    connection = get_connection()

    df = pd.read_sql_query(
        "SELECT * FROM properties",
        connection
    )

    connection.close()

    return df


def get_high_risk_properties():

    connection = get_connection()

    df = pd.read_sql_query(
        """
        SELECT property_id, city, risk_score,
               risk_level, risk_reasons
        FROM properties
        WHERE risk_level = 'High'
        ORDER BY risk_score DESC
        """,
        connection
    )

    connection.close()

    return df