
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SCHEMA_FILE = BASE_DIR / "schema_versions.json"
OUTPUT_FILE = BASE_DIR / "schema_evolution_report.json"


def load_schemas():
    with open(SCHEMA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def compare_schemas(old_schema, new_schema):
    old_fields = old_schema["fields"]
    new_fields = new_schema["fields"]

    added_fields = [
        field for field in new_fields if field not in old_fields
    ]

    removed_fields = [
        field for field in old_fields if field not in new_fields
    ]

    changed_types = [
        field for field in old_fields
        if field in new_fields and old_fields[field] != new_fields[field]
    ]

    return {
        "added_fields": added_fields,
        "removed_fields": removed_fields,
        "changed_types": changed_types,
        "backward_compatible": (
            len(removed_fields) == 0 and len(changed_types) == 0
        )
    }


def migrate_old_record(record):
    migrated = record.copy()

    migrated.setdefault("payment_method", "UNKNOWN")
    migrated.setdefault("sales_channel", "UNKNOWN")

    return migrated


def main():
    schemas = load_schemas()

    version_1 = schemas["version_1"]
    version_2 = schemas["version_2"]

    comparison = compare_schemas(version_1, version_2)

    old_record = {
        "event_id": "EVT101",
        "order_id": "ORD501",
        "customer_id": "CUST201",
        "amount": 1250.50,
        "event_time": "2026-12-28T10:00:00Z"
    }

    migrated_record = migrate_old_record(old_record)

    report = {
        "old_version": version_1["schema_version"],
        "new_version": version_2["schema_version"],
        "schema_comparison": comparison,
        "original_record": old_record,
        "migrated_record": migrated_record,
        "migration_status": "SUCCESS"
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n===== SCHEMA EVOLUTION RESULTS =====")
    print(json.dumps(report, indent=4))
    print("\nSchema compatibility:", comparison["backward_compatible"])
    print("Migration status: SUCCESS")
    print("Schema evolution completed successfully.")


if __name__ == "__main__":
    main()
