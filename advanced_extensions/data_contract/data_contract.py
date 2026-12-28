
import csv
import json
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "orders_contract.csv"
CONTRACT_FILE = BASE_DIR / "data_contract.json"
REPORT_FILE = BASE_DIR / "data_contract_report.json"

with open(CONTRACT_FILE, "r", encoding="utf-8") as file:
    contract = json.load(file)

required_columns = contract["required_columns"]

valid_records = []
rejected_records = []

with open(DATA_FILE, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    missing_columns = [
        column for column in required_columns
        if column not in (reader.fieldnames or [])
    ]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    for row_number, row in enumerate(reader, start=2):
        errors = []

        for field, rules in contract["field_rules"].items():
            value = (row.get(field) or "").strip()

            if rules.get("required") and not value:
                errors.append(f"{field} is required")
                continue

            if not value:
                continue

            if rules["type"] == "number":
                try:
                    number = float(value)
                    if number < rules.get("minimum", float("-inf")):
                        errors.append(f"{field} is below minimum")
                except ValueError:
                    errors.append(f"{field} must be numeric")

            elif rules["type"] == "date":
                try:
                    datetime.strptime(value, "%Y-%m-%d")
                except ValueError:
                    errors.append(f"{field} must use YYYY-MM-DD format")

            elif rules["type"] == "string":
                if not value:
                    errors.append(f"{field} cannot be empty")

        if errors:
            rejected_records.append({
                "row_number": row_number,
                "record": row,
                "errors": errors
            })
        else:
            valid_records.append(row)

report = {
    "contract_name": contract["contract_name"],
    "contract_version": contract["version"],
    "total_records": len(valid_records) + len(rejected_records),
    "valid_records": len(valid_records),
    "rejected_records": len(rejected_records),
    "validation_status": "PASSED" if not rejected_records else "COMPLETED_WITH_REJECTIONS",
    "rejected_details": rejected_records
}

with open(REPORT_FILE, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)

print("\n===== METROMART DATA CONTRACT RESULTS =====")
print(json.dumps(report, indent=4))
print("\nDATA CONTRACT VALIDATION COMPLETED")
