
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

terraform_files = [
    "main.tf",
    "iam.tf",
    "outputs.tf"
]

required_resources = {
    "aws_s3_bucket": "Data lake storage",
    "aws_glue_catalog_database": "Glue metadata catalog",
    "aws_cloudwatch_log_group": "Pipeline monitoring",
    "aws_iam_role": "Glue execution permissions"
}

results = []

for filename in terraform_files:
    file_path = BASE_DIR / filename

    if not file_path.exists():
        results.append({
            "file": filename,
            "status": "MISSING"
        })
        continue

    content = file_path.read_text(encoding="utf-8")

    results.append({
        "file": filename,
        "status": "PRESENT",
        "size_bytes": file_path.stat().st_size
    })

all_content = "\n".join(
    (BASE_DIR / filename).read_text(encoding="utf-8")
    for filename in terraform_files
    if (BASE_DIR / filename).exists()
)

resource_checks = {}

for resource, description in required_resources.items():
    resource_checks[resource] = {
        "description": description,
        "found": resource in all_content
    }

files_valid = all(item["status"] == "PRESENT" for item in results)
resources_valid = all(
    item["found"] for item in resource_checks.values()
)

report = {
    "project": "MetroMart Serverless Data Lake",
    "terraform_files": results,
    "required_resources": resource_checks,
    "validation_status": (
        "PASSED" if files_valid and resources_valid else "FAILED"
    ),
    "deployment_performed": False
}

report_file = BASE_DIR / "infrastructure_validation_report.json"

with open(report_file, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)

print("\n===== METROMART IaC VALIDATION =====")
print(json.dumps(report, indent=4))
print("\nINFRASTRUCTURE CONFIGURATION CHECK COMPLETED")
