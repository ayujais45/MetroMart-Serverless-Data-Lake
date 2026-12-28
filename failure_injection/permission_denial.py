import json
from pathlib import Path
from datetime import datetime, timezone

POLICY = {
    "data_engineer": {
        "raw": ["read", "write"],
        "curated": ["read", "write"]
    },
    "analytics_reader": {
        "curated": ["read"]
    }
}

storage = {
    "raw": ["ORD-001"],
    "curated": ["ORD-001"]
}

results = []

def access(principal, zone, action):
    allowed = action in POLICY.get(principal, {}).get(zone, [])
    if not allowed:
        raise PermissionError(
            f"Access denied: {principal} cannot {action} {zone}"
        )

def attempt(principal, zone, action, record):
    before = list(storage[zone])
    try:
        access(principal, zone, action)
        if action == "write":
            storage[zone].append(record)
        results.append({
            "principal": principal,
            "zone": zone,
            "action": action,
            "status": "ALLOWED",
            "data_unchanged_on_denial": None
        })
    except PermissionError as error:
        results.append({
            "principal": principal,
            "zone": zone,
            "action": action,
            "status": "DENIED",
            "message": str(error),
            "data_unchanged_on_denial": storage[zone] == before
        })

attempt("unauthorized_user", "raw", "write", "ORD-002")
attempt("analytics_reader", "curated", "write", "ORD-003")
attempt("data_engineer", "raw", "write", "ORD-004")

passed = (
    results[0]["status"] == "DENIED"
    and results[1]["status"] == "DENIED"
    and results[2]["status"] == "ALLOWED"
    and results[0]["data_unchanged_on_denial"]
    and results[1]["data_unchanged_on_denial"]
)

report = {
    "test_name": "Permission Denial Simulation",
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "total_tests": len(results),
    "denied_actions": sum(r["status"] == "DENIED" for r in results),
    "allowed_actions": sum(r["status"] == "ALLOWED" for r in results),
    "data_integrity_preserved": passed,
    "overall_status": "PASSED" if passed else "FAILED",
    "results": results
}

output = Path(__file__).with_name("permission_denial_report.json")
output.write_text(json.dumps(report, indent=4), encoding="utf-8")

print(json.dumps(report, indent=4))
print("\nPERMISSION DENIAL TEST:", report["overall_status"])
