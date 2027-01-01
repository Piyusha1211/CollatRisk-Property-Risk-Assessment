"""Optional PySpark ETL demonstration. Install with: pip install pyspark."""
import argparse
from pathlib import Path

def run_spark_pipeline(input_path: str, output_path: str) -> None:
    try:
        from pyspark.sql import SparkSession, functions as F
    except ImportError as exc:
        raise RuntimeError("PySpark is optional; install it with `pip install pyspark`.") from exc
    spark = SparkSession.builder.appName("CollatRiskPropertyETL").getOrCreate()
    try:
        df = spark.read.option("header", True).option("inferSchema", True).csv(input_path)
        required = {"property_id", "city", "declared_value_lakh", "market_value_lakh", "last_review_days"}
        missing = sorted(required - set(df.columns))
        if missing: raise ValueError(f"Missing required columns: {', '.join(missing)}")
        result = (df.withColumn("property_id", F.trim(F.col("property_id").cast("string")))
            .withColumn("valuation_difference_lakh", F.round(F.col("market_value_lakh") - F.col("declared_value_lakh"), 2))
            .withColumn("valuation_difference_pct", F.round((F.col("market_value_lakh") - F.col("declared_value_lakh")) / F.col("declared_value_lakh") * 100, 2))
            .withColumn("data_quality_status", F.when(
                F.col("property_id").isNotNull() & (F.length("property_id") > 0) &
                (F.col("declared_value_lakh") > 0) & (F.col("market_value_lakh") > 0) &
                (F.col("last_review_days") >= 0), "PASS").otherwise("FAIL"))
            .dropDuplicates(["property_id"]))
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        result.write.mode("overwrite").parquet(output_path)
    finally: spark.stop()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/properties.csv")
    parser.add_argument("--output", default="data/spark_output")
    args = parser.parse_args()
    run_spark_pipeline(args.input, args.output)
