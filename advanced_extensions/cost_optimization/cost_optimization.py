
import csv
import os
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import col

BASE_DIR = Path(__file__).resolve().parent
SOURCE_FILE = BASE_DIR / "orders_cost_data.csv"
LARGE_CSV = BASE_DIR / "orders_cost_data_large.csv"
PARQUET_DIR = BASE_DIR / "partitioned_parquet"
REPORT_FILE = BASE_DIR / "cost_optimization_report.json"

def create_large_dataset():
    with open(SOURCE_FILE, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    # Expand the sample dataset to make scan comparison meaningful.
    with open(LARGE_CSV, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()

        for _ in range(1000):
            for row in rows:
                writer.writerow(row)

    print("Generated dataset records:", len(rows) * 1000)


def get_file_size(path):
    if path.is_file():
        return path.stat().st_size

    return sum(
        file.stat().st_size
        for file in path.rglob("*")
        if file.is_file()
    )


def main():
    create_large_dataset()

    spark = (
    SparkSession.builder
    .appName("MetroMart-Cost-Optimization")
    .master("local[*]")
    .config("spark.driver.host", "127.0.0.1")
    .config("spark.driver.bindAddress", "127.0.0.1")
    .getOrCreate()
)

    spark.sparkContext.setLogLevel("ERROR")

    # Baseline: read the complete CSV dataset.
    csv_df = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv(str(LARGE_CSV))
    )

    csv_result = csv_df.filter(
        col("city") == "Bangalore"
    ).count()

    csv_bytes = get_file_size(LARGE_CSV)

    # Optimized: convert data into city-partitioned Parquet.
    if PARQUET_DIR.exists():
        import shutil
        shutil.rmtree(PARQUET_DIR)

    csv_df.write.mode("overwrite").partitionBy("city").parquet(
        str(PARQUET_DIR)
    )

    # Read only the required city partition.
    parquet_df = spark.read.parquet(str(PARQUET_DIR))

    optimized_result = (
        parquet_df
        .filter(col("city") == "Bangalore")
        .count()
    )

    bangalore_partition = PARQUET_DIR / "city=Bangalore"
    parquet_bytes = get_file_size(bangalore_partition)

    reduction = (
        (1 - parquet_bytes / csv_bytes) * 100
        if csv_bytes else 0
    )

    report = {
        "total_records": csv_df.count(),
        "matching_bangalore_records": csv_result,
        "optimized_matching_records": optimized_result,
        "csv_bytes_scanned_baseline": csv_bytes,
        "parquet_bangalore_partition_bytes": parquet_bytes,
        "estimated_scan_reduction_percent": round(reduction, 2),
        "partition_column": "city",
        "format": "Parquet",
        "result_match": csv_result == optimized_result
    }

    import json
    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n===== COST OPTIMIZATION RESULTS =====")
    print(json.dumps(report, indent=4))
    print("\nCost optimization completed successfully.")

    spark.stop()


if __name__ == "__main__":
    main()
