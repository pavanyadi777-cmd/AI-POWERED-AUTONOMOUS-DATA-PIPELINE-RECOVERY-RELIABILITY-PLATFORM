
import os
import pandas as pd


# ==================================================
# INC-04: SCHEMA DRIFT DETECTION
# ==================================================

# 1. LOAD INPUT FILES

logs = pd.read_csv("data/pipeline_logs.csv")
quality = pd.read_csv("data/data_quality_results.csv")

# 2. FIND SCHEMA DRIFT IN PIPELINE LOGS

schema_logs = logs[
    (logs["error_code"] == "SCHEMA_DRIFT")
    | (logs["stage"] == "schema_check")
].copy()

issues = []

# 3. MATCH DATA QUALITY RESULT

for _, log in schema_logs.iterrows():

    run_id = log["run_id"]

    quality_result = quality[
        (quality["run_id"] == run_id)
        & (quality["rule_name"] == "schema_compatibility")
    ]

    failed_count = 0
    checked_count = 0
    quality_status = "NOT_AVAILABLE"

    if not quality_result.empty:
        result = quality_result.iloc[0]
        failed_count = int(result["failed_count"])
        checked_count = int(result["checked_count"])
        quality_status = result["status"]

    # 4. RECORD INCIDENT

    issues.append({
        "incident_id": "INC-04",
        "run_id": run_id,
        "pipeline_stage": log["stage"],
        "error_code": log["error_code"],
        "expected_field": "unit_price",
        "incoming_field": "unit_cost",
        "checked_fields": checked_count,
        "failed_checks": failed_count,
        "quality_status": quality_status,
        "severity": "High",
        "status": "DETECTED",
        "evidence": log["message"],
        "root_cause": (
            "Incoming source schema contains a changed field name "
            "and data type compared with the expected schema."
        ),
        "recommended_action": (
            "Validate the incoming schema with the source owner. "
            "Confirm the intended field name and data type, then "
            "update the schema mapping only after approval."
        )
    })


# 5. CREATE OUTPUT REPORT

os.makedirs("output", exist_ok=True)

columns = [
    "incident_id",
    "run_id",
    "pipeline_stage",
    "error_code",
    "expected_field",
    "incoming_field",
    "checked_fields",
    "failed_checks",
    "quality_status",
    "severity",
    "status",
    "evidence",
    "root_cause",
    "recommended_action"
]

report = pd.DataFrame(issues, columns=columns)

output_path = "output/inc_04_schema_drift.csv"
report.to_csv(output_path, index=False)


# 6. PRINT SUMMARY

print("\n========== INC-04 SCHEMA DRIFT REPORT ==========")

print(f"Schema drift incidents detected: {len(report)}")

if not report.empty:
    print("\nIncident details:")
    print(
        report[
            [
                "run_id",
                "expected_field",
                "incoming_field",
                "failed_checks",
                "severity",
                "status"
            ]
        ].to_string(index=False)
    )

    print("\nEvidence:")
    for evidence in report["evidence"]:
        print(evidence)
else:
    print("No schema drift incidents detected.")

print(f"\nReport saved to: {output_path}")
