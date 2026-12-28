# MetroMart - Mandatory Failure Injection Test Report

## 1. Objective
To verify that the MetroMart data lake prototype handles common
data pipeline failures while preserving data integrity.

## 2. Test Environment
- Implementation: Local Python simulation
- Project: MetroMart Serverless Data Lake
- Cloud deployment: Not performed
- Test data: Synthetic records

## 3. Failure Injection Results

| No. | Failure Scenario | Test Evidence | Result |
|---|---|---|---|
| 1 | Duplicate Delivery | MD - ME/sim_results.json (R2, R3, R6) | PASS |
| 2 | Late-Arriving Events | MD - ME/sim_results.json (R5, R7) | PASS |
| 3 | Schema Drift | advanced_extensions/schema_evolution/schema_evolution_report.json | PASS |
| 4 | Partial Pipeline Failure | MD - ME/sim_results.json (R4, R5) | PASS |
| 5 | Permission Denial | failure_injection/permission_denial_report.json | PASS |
| 6 | Bad Records | MD - ME/sim_results.json (R1, R3, R5) | PASS |

## 4. Test Observations

### Duplicate Delivery
Repeated batches were skipped through idempotency checks.
Forced replay did not duplicate curated totals.

### Late-Arriving Events
Records outside the seven-day lookback period were rejected.
An approved backfill successfully processed the older record.

### Schema Drift
The schema evolution test added optional fields:
- payment_method
- sales_channel

Backward compatibility was maintained.

### Partial Pipeline Failure
An injected failure occurred before the curated commit.
The previous curated totals remained unchanged.
A restart subsequently completed successfully.

### Permission Denial
Two unauthorized write attempts were denied.
One authorized write was allowed.
Data integrity was preserved after denied operations.

### Bad Records
Records with invalid negative amounts were rejected
without corrupting the curated totals.

## 5. Overall Result

All six required failure scenarios have corresponding
local simulation or validation evidence.

Overall Status: PASSED

## 6. Limitations
These tests use local simulations and synthetic data.
They demonstrate expected pipeline behavior but do not
represent live AWS IAM, S3, Kinesis, Glue or CloudWatch
failure testing.
Schema evolution validates backward compatibility for
the tested optional-field additions; it does not cover
every possible incompatible schema change.

## 7. Evidence Files
- MD - ME/sim_results.json
- advanced_extensions/schema_evolution/schema_evolution_report.json
- failure_injection/permission_denial.py
- failure_injection/permission_denial_report.json
