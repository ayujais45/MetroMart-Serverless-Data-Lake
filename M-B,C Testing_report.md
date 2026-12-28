# MetroMart - Mission B and C Test Report

## 1. Objective

To verify that batch and streaming ingestion (Mission B) and data transformation (Mission C) handle duplicates, late events and bad records correctly.

## 2. Test Environment

- Implementation: local Python simulation (Mission B) and local PySpark (Mission C)
- Cloud deployment: not performed (AWS account suspension)
- Test data: synthetic records

## 3. Test Results

| No. | Mission | Test Scenario | Test Evidence | Result |
|-----|---------|---------------|---------------|--------|
| 1 | B | Duplicate file delivery | Ledger: `SKIPPED_DUPLICATE` | PASS |
| 2 | B | Replayed stream events | 197 duplicates ignored | PASS |
| 3 | B | Late-arriving events | 162 events flagged | PASS |
| 4 | B | Interrupted stream consumer | Resumed at offset 2500 | PASS |
| 5 | B | Bad stream events | 63 quarantined with reasons | PASS |
| 6 | C | Invalid values | 90 rows rejected with reasons | PASS |
| 7 | C | Duplicate business keys | 400 duplicates removed | PASS |
| 8 | C | Rerun of transformation | Same counts and sales totals | PASS |

## 4. Test Observations

### Mission B

- The second delivery of the orders file added no rows.
- The stream had 6200 lines: 5940 accepted, 197 duplicates and 63 quarantined.
- Quarantine reasons: MALFORMED_JSON 18, MISSING_ID 15, INVALID_TIMESTAMP 15, UNKNOWN_EVENT_TYPE 15.
- Running the consumer again left the accepted count at 5940.
- Late events were flagged and kept. Backfill is outside Missions B and C.

### Mission C

| Source | Input | Accepted | Rejected | Duplicates |
|--------|-------|----------|----------|------------|
| orders | 20120 | 19860 | 60 | 200 |
| payments | 19150 | 18920 | 30 | 200 |
| inventory | 2980 | 2980 | 0 | 0 |
| delivery | 2980 | 2980 | 0 | 0 |
| customers | 2000 | 2000 | 0 | 0 |

For every source, input = accepted + rejected + duplicates.

## 5. Limitations

- Glue, Glue Data Catalog, Athena and Kinesis were not run on AWS.
- Schema drift was not tested.

## 6. Conclusion

All eight tests passed in the local environment.
