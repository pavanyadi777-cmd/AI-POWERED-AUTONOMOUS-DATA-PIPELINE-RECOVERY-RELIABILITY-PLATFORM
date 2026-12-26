
import json
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)

# Load source files
with open(DATA_DIR / "pipeline_config.json") as file:
    config = json.load(file)

orders = pd.read_csv(DATA_DIR / "orders_batch.csv")
runs = pd.read_csv(DATA_DIR / "pipeline_runs.csv")
quality = pd.read_csv(DATA_DIR / "data_quality_results.csv")
logs = pd.read_csv(DATA_DIR / "pipeline_logs.csv")

# Read configured threshold
max_rejected_percentage = float(
    config["expected_thresholds"]["max_rejected_percentage"]
)

# Get RUN-006 pipeline details
run = runs[runs["run_id"] == "RUN-006"]
quality_rule = quality[
    (quality["run_id"] == "RUN-006")
    & (quality["rule_name"] == "valid_order_fields")
]
quality_log = logs[
    (logs["run_id"] == "RUN-006")
    & (logs["error_code"] == "QUALITY_THRESHOLD")
]

if run.empty or quality_rule.empty:
    raise ValueError("Required RUN-006 pipeline evidence is missing.")

run = run.iloc[0]
quality_rule = quality_rule.iloc[0]

# Calculate pipeline rejection percentage
source_count = int(run["source_count"])
rejected_count = int(run["rejected_count"])
reported_failed_count = int(quality_rule["failed_count"])

rejected_percentage = (
    rejected_count / source_count * 100 if source_count else 0
)

threshold_breached = (
    rejected_percentage > max_rejected_percentage
)

# Independently inspect invalid order records
orders["parsed_date"] = pd.to_datetime(
    orders["order_date"], errors="coerce"
)

checks = {
    "invalid_dates": orders["parsed_date"].isna(),
    "missing_customer_ids": orders["customer_id"].isna(),
    "negative_quantities": (
        pd.to_numeric(orders["quantity"], errors="coerce") < 0
    )
}

invalid_rows = pd.concat(checks.values(), axis=1).any(axis=1)
verified_invalid_count = int(invalid_rows.sum())

# Identify duplicate order IDs separately
duplicate_count = int(
    orders["order_id"].duplicated().sum()
)

# Determine incident status and severity
rule_failed = quality_rule["status"] == "FAILED"

incident_status = (
    "DETECTED" if rule_failed or threshold_breached else "NOT DETECTED"
)

severity = (
    "High" if threshold_breached
    else "Medium" if rule_failed
    else "Low"
)

# Capture supporting log evidence
if not quality_log.empty:
    log_evidence = quality_log.iloc[0]["message"]
else:
    log_evidence = "QUALITY_THRESHOLD log not found."

# Build incident report
report = pd.DataFrame([{
    "incident_id": "INC-06",
    "run_id": "RUN-006",
    "pipeline_name": run["pipeline_name"],
    "checked_count": int(quality_rule["checked_count"]),
    "reported_failed_count": reported_failed_count,
    "source_count": source_count,
    "rejected_count": rejected_count,
    "rejected_percentage": round(rejected_percentage, 2),
    "max_rejected_percentage": max_rejected_percentage,
    "percentage_threshold_breached": threshold_breached,
    "quality_rule": quality_rule["rule_name"],
    "quality_rule_status": quality_rule["status"],
    "verified_invalid_rows": verified_invalid_count,
    "invalid_date_count": int(checks["invalid_dates"].sum()),
    "missing_customer_id_count": int(
        checks["missing_customer_ids"].sum()
    ),
    "negative_quantity_count": int(
        checks["negative_quantities"].sum()
    ),
    "duplicate_order_extra_rows": duplicate_count,
    "severity": severity,
    "status": incident_status,
    "evidence": log_evidence,
    "root_cause": (
        "Invalid dates, missing customer keys, and negative quantities "
        "were identified. The pipeline quality rule also reported "
        "eight failed records."
    ),
    "recommended_action": (
        "Review rejected records and validation rules. Obtain approval "
        "before correcting or reprocessing data. Preserve raw source files."
    )
}])

# Save report
output_file = OUTPUT_DIR / "inc_06_quality_threshold.csv"
report.to_csv(output_file, index=False)

# Display results
print("\n========== INC-06 DATA QUALITY REPORT ==========")
print("Records checked:", source_count)
print("Pipeline-reported failed records:", reported_failed_count)
print("Rejected percentage:", round(rejected_percentage, 2), "%")
print("Configured maximum:", max_rejected_percentage, "%")
print("Percentage threshold breached:", threshold_breached)
print("Quality rule status:", quality_rule["status"])

print("\nIndependently verified issues:")
print("Invalid dates:", int(checks["invalid_dates"].sum()))
print("Missing customer IDs:", int(checks["missing_customer_ids"].sum()))
print("Negative quantities:", int(checks["negative_quantities"].sum()))
print("Distinct invalid rows:", verified_invalid_count)
print("Duplicate extra rows:", duplicate_count)

print("\nSeverity:", severity)
print("Incident status:", incident_status)
print("\nPipeline evidence:", log_evidence)
print("\nReport saved to:", output_file)
