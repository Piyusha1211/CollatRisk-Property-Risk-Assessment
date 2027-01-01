"""Reproducible CollatRisk ETL: CSV extraction, validation, transformation and SQLite load."""
from __future__ import annotations
import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import pandas as pd

REQUIRED_COLUMNS = [
    "property_id", "city", "declared_value_lakh", "market_value_lakh",
    "ownership_match", "encumbrance_flag", "documents_complete",
    "data_consistent", "last_review_days",
]
BOOLEAN_COLUMNS = ["ownership_match", "encumbrance_flag", "documents_complete", "data_consistent"]
NUMERIC_COLUMNS = ["declared_value_lakh", "market_value_lakh", "last_review_days"]

def extract_csv(path: str | Path) -> pd.DataFrame:
    source = Path(path)
    if not source.exists():
        raise FileNotFoundError(f"Input file not found: {source}")
    return pd.read_csv(source)

def _to_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if pd.isna(value):
        raise ValueError("Boolean value is missing")
    value = str(value).strip().lower()
    if value in {"true", "1", "yes", "y"}: return True
    if value in {"false", "0", "no", "n"}: return False
    raise ValueError(f"Invalid Boolean value: {value!r}")

def validate_and_transform(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    missing = sorted(set(REQUIRED_COLUMNS) - set(raw.columns))
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")
    df = raw[REQUIRED_COLUMNS].copy()
    input_rows, issues = len(df), []
    df["property_id"] = df["property_id"].astype("string").str.strip()
    df["city"] = df["city"].astype("string").str.strip()
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in BOOLEAN_COLUMNS:
        converted = []
        for index, value in df[col].items():
            try: converted.append(_to_bool(value))
            except ValueError as exc:
                converted.append(pd.NA)
                issues.append({"row": int(index) + 2, "column": col, "issue": str(exc)})
        df[col] = pd.Series(converted, index=df.index, dtype="boolean")
    invalid_required = (
        df["property_id"].isna() | df["property_id"].eq("") |
        df["city"].isna() | df["city"].eq("") |
        df[NUMERIC_COLUMNS].isna().any(axis=1) | df[BOOLEAN_COLUMNS].isna().any(axis=1)
    )
    for index in df.index[invalid_required]:
        issues.append({"row": int(index) + 2, "issue": "Missing or invalid required value"})
    invalid_ranges = (
        (df["declared_value_lakh"] <= 0) | (df["market_value_lakh"] <= 0) |
        (df["last_review_days"] < 0)
    )
    for index in df.index[invalid_ranges]:
        issues.append({"row": int(index) + 2, "issue": "Value outside permitted range"})
    duplicate_mask = df["property_id"].duplicated(keep="first") & df["property_id"].notna()
    for index in df.index[duplicate_mask]:
        issues.append({"row": int(index) + 2, "issue": "Duplicate property_id"})
    rejected = invalid_required | invalid_ranges | duplicate_mask
    clean = df.loc[~rejected].copy()
    for col in BOOLEAN_COLUMNS: clean[col] = clean[col].astype(bool)
    clean["valuation_difference_lakh"] = (clean["market_value_lakh"] - clean["declared_value_lakh"]).round(2)
    clean["valuation_difference_pct"] = (clean["valuation_difference_lakh"] / clean["declared_value_lakh"] * 100).round(2)
    clean["data_quality_status"] = "PASS"
    clean["processed_at_utc"] = datetime.now(timezone.utc).isoformat()
    report = {"input_rows": int(input_rows), "accepted_rows": int(len(clean)),
              "rejected_rows": int(rejected.sum()), "issue_count": len(issues), "issues": issues}
    return clean.reset_index(drop=True), report

def load_to_sqlite(df: pd.DataFrame, database_path: str | Path) -> int:
    if df.empty: return 0
    db = Path(database_path)
    db.parent.mkdir(parents=True, exist_ok=True)
    columns = REQUIRED_COLUMNS + ["valuation_difference_lakh", "valuation_difference_pct",
                                  "data_quality_status", "processed_at_utc"]
    with sqlite3.connect(db) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS property_analytics (
            property_id TEXT PRIMARY KEY, city TEXT NOT NULL,
            declared_value_lakh REAL NOT NULL, market_value_lakh REAL NOT NULL,
            ownership_match INTEGER NOT NULL, encumbrance_flag INTEGER NOT NULL,
            documents_complete INTEGER NOT NULL, data_consistent INTEGER NOT NULL,
            last_review_days INTEGER NOT NULL, valuation_difference_lakh REAL NOT NULL,
            valuation_difference_pct REAL NOT NULL, data_quality_status TEXT NOT NULL,
            processed_at_utc TEXT NOT NULL)""")
        placeholders = ", ".join(["?"] * len(columns))
        updates = ", ".join(f"{c}=excluded.{c}" for c in columns if c != "property_id")
        sql = f"INSERT INTO property_analytics ({', '.join(columns)}) VALUES ({placeholders}) ON CONFLICT(property_id) DO UPDATE SET {updates}"
        rows = []
        for record in df[columns].to_dict(orient="records"):
            rows.append(tuple(int(record[c]) if c in BOOLEAN_COLUMNS else record[c] for c in columns))
        conn.executemany(sql, rows)
    return len(rows)

def run_pipeline(input_path: str | Path, database_path: str | Path,
                 report_path: str | Path | None = None) -> dict:
    clean, report = validate_and_transform(extract_csv(input_path))
    report["loaded_rows"] = load_to_sqlite(clean, database_path)
    report["database_path"] = str(database_path)
    if report_path:
        dest = Path(report_path); dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(report, indent=2), encoding="utf-8")
        report["report_path"] = str(dest)
    return report

def main() -> None:
    parser = argparse.ArgumentParser(description="Run CollatRisk property ETL")
    parser.add_argument("--input", default="data/properties.csv")
    parser.add_argument("--database", default="collatrisk.db")
    parser.add_argument("--report", default="reports/etl_quality_report.json")
    args = parser.parse_args()
    print(json.dumps(run_pipeline(args.input, args.database, args.report), indent=2))

if __name__ == "__main__": main()
