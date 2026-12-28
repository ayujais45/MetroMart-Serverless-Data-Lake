
import csv
import json
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent
SMALL_DIR = BASE_DIR / "small_files"
COMPACTED_DIR = BASE_DIR / "compacted_files"
REPORT_FILE = BASE_DIR / "compaction_report.json"

SMALL_DIR.mkdir(exist_ok=True)
COMPACTED_DIR.mkdir(exist_ok=True)

# Sample records for the compaction demonstration
records = [
    ["ORD001", "CUST001", 1200.50, "Bangalore"],
    ["ORD002", "CUST002", 850.00, "Chennai"],
    ["ORD003", "CUST003", 450.75, "Hyderabad"],
    ["ORD004", "CUST004", 2000.00, "Bangalore"],
    ["ORD005", "CUST005", 950.25, "Chennai"],
    ["ORD006", "CUST006", 700.00, "Hyderabad"],
    ["ORD007", "CUST007", 1500.00, "Bangalore"],
    ["ORD008", "CUST008", 650.00, "Chennai"]
]

headers = ["order_id", "customer_id", "amount", "city"]

# Step 1: Generate small CSV files
for index, record in enumerate(records, start=1):
    file_path = SMALL_DIR / f"part_{index:03d}.csv"

    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerow(record)

small_files = list(SMALL_DIR.glob("*.csv"))
small_file_count = len(small_files)
small_total_bytes = sum(file.stat().st_size for file in small_files)

# Step 2: Read all small files
all_records = []

for file_path in small_files:
    with open(file_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        all_records.extend(reader)

# Step 3: Compact into one larger file
compacted_file = COMPACTED_DIR / "compacted_orders.csv"

with open(compacted_file, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=headers)
    writer.writeheader()
    writer.writerows(all_records)

compacted_files = list(COMPACTED_DIR.glob("*.csv"))
compacted_file_count = len(compacted_files)
compacted_total_bytes = sum(file.stat().st_size for file in compacted_files)

report = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "records_processed": len(all_records),
    "before_compaction": {
        "file_count": small_file_count,
        "total_size_bytes": small_total_bytes
    },
    "after_compaction": {
        "file_count": compacted_file_count,
        "total_size_bytes": compacted_total_bytes
    },
    "files_reduced_by": small_file_count - compacted_file_count,
    "file_count_reduction_percent": round(
        (small_file_count - compacted_file_count)
        / small_file_count * 100, 2
    ),
    "data_preserved": len(all_records) == len(records)
}

with open(REPORT_FILE, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)

print("\n===== METROMART FILE COMPACTION RESULTS =====")
print(json.dumps(report, indent=4))
print("\nFILE COMPACTION COMPLETED SUCCESSFULLY")
