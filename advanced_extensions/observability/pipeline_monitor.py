
import json
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent
REPORT_FILE = BASE_DIR / "observability_report.json"
LOG_FILE = BASE_DIR / "pipeline_monitor.log"

# Simulated pipeline execution records
pipeline_runs = [
    {
        "run_id": "RUN-001",
        "pipeline": "Raw-to-Curated",
        "status": "SUCCESS",
        "duration_seconds": 12.5,
        "error": None
    },
    {
        "run_id": "RUN-002",
        "pipeline": "Streaming-Ingestion",
        "status": "FAILED",
        "duration_seconds": 8.2,
        "error": "Source connection timeout"
    },
    {
        "run_id": "RUN-003",
        "pipeline": "Data-Quality",
        "status": "SUCCESS",
        "duration_seconds": 45.0,
        "error": None
    }
]

SLOW_PIPELINE_THRESHOLD = 30

alerts = []
successful_runs = 0
failed_runs = 0

for run in pipeline_runs:
    if run["status"] == "SUCCESS":
        successful_runs += 1
    else:
        failed_runs += 1
        alerts.append({
            "run_id": run["run_id"],
            "severity": "CRITICAL",
            "message": f'{run["pipeline"]} failed: {run["error"]}'
        })

    if run["duration_seconds"] > SLOW_PIPELINE_THRESHOLD:
        alerts.append({
            "run_id": run["run_id"],
            "severity": "WARNING",
            "message": f'{run["pipeline"]} exceeded the duration threshold'
        })

report = {
    "monitoring_timestamp": datetime.now(timezone.utc).isoformat(),
    "total_runs": len(pipeline_runs),
    "successful_runs": successful_runs,
    "failed_runs": failed_runs,
    "success_rate_percent": round(
        successful_runs / len(pipeline_runs) * 100, 2
    ),
    "alerts_generated": len(alerts),
    "alerts": alerts,
    "overall_status": "ALERT" if alerts else "HEALTHY"
}

with open(REPORT_FILE, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)

with open(LOG_FILE, "w", encoding="utf-8") as file:
    for run in pipeline_runs:
        file.write(
            f'{run["run_id"]} | {run["pipeline"]} | '
            f'{run["status"]} | {run["duration_seconds"]} seconds\n'
        )

    for alert in alerts:
        file.write(
            f'ALERT | {alert["severity"]} | {alert["message"]}\n'
        )

print("\n===== METROMART PIPELINE MONITORING =====")
print(json.dumps(report, indent=4))
print("\nMonitoring log:", LOG_FILE)
print("OBSERVABILITY MONITORING COMPLETED")
