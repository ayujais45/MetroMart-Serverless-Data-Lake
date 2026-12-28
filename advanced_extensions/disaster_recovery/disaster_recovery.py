
import json
import shutil
import hashlib
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent
SOURCE_DIR = BASE_DIR / "source_data"
BACKUP_DIR = BASE_DIR / "backup"
RESTORED_DIR = BASE_DIR / "restored_data"
REPORT_FILE = BASE_DIR / "disaster_recovery_report.json"

SOURCE_DIR.mkdir(exist_ok=True)
BACKUP_DIR.mkdir(exist_ok=True)
RESTORED_DIR.mkdir(exist_ok=True)

SOURCE_FILE = SOURCE_DIR / "metromart_orders.csv"
BACKUP_FILE = BACKUP_DIR / "metromart_orders_backup.csv"
RESTORED_FILE = RESTORED_DIR / "metromart_orders.csv"

# Create sample MetroMart data
original_data = (
    "order_id,customer_id,amount,city\n"
    "ORD001,CUST001,1200.50,Bangalore\n"
    "ORD002,CUST002,850.00,Chennai\n"
    "ORD003,CUST003,450.75,Hyderabad\n"
    "ORD004,CUST004,2000.00,Bangalore\n"
)

SOURCE_FILE.write_text(original_data, encoding="utf-8")

def calculate_checksum(file_path):
    return hashlib.sha256(file_path.read_bytes()).hexdigest()

# Step 1: Create backup
shutil.copy2(SOURCE_FILE, BACKUP_FILE)
original_checksum = calculate_checksum(SOURCE_FILE)

print("Backup created successfully.")

# Step 2: Simulate data loss/corruption
SOURCE_FILE.write_text(
    "CORRUPTED DATA - ORIGINAL CONTENT LOST",
    encoding="utf-8"
)

print("Simulated source data corruption.")

# Step 3: Restore from backup
shutil.copy2(BACKUP_FILE, RESTORED_FILE)
restored_checksum = calculate_checksum(RESTORED_FILE)

# Step 4: Verify recovery
recovery_success = original_checksum == restored_checksum

report = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "backup_created": BACKUP_FILE.exists(),
    "failure_simulated": True,
    "recovery_completed": RESTORED_FILE.exists(),
    "original_checksum": original_checksum,
    "restored_checksum": restored_checksum,
    "data_integrity_verified": recovery_success,
    "recovery_status": "SUCCESS" if recovery_success else "FAILED"
}

with open(REPORT_FILE, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)

print("\n===== METROMART DISASTER RECOVERY RESULTS =====")
print(json.dumps(report, indent=4))

if recovery_success:
    print("\nDISASTER RECOVERY COMPLETED SUCCESSFULLY")
else:
    print("\nDISASTER RECOVERY FAILED")
