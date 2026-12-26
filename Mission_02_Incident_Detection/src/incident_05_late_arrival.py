
import json
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)

# Load configuration and source files
with open(DATA_DIR / "pipeline_config.json") as file:
    config = json.load(file)

orders = pd.read_csv(DATA_DIR / "orders_batch.csv")
logs = pd.read_csv(DATA_DIR / "pipeline_logs.csv")
quality = pd.read_csv(DATA_DIR / "data_quality_results.csv")

# Read the configured watermark
watermark = pd.to_datetime(
    config["expected_thresholds"]["late_arrival_watermark"]
)

# Convert order dates safely
orders["parsed_date"] = pd.to_datetime(
    orders["order_date"], errors="coerce"
)

# Identify records earlier than the watermark
late_records = orders[
    orders["parsed_date"].notna()
    & (orders["parsed_date"] < watermark)
].copy()

# Check supporting pipeline evidence
run_logs = logs[
    (logs["run_id"] == "RUN-005")
    & (logs["error_code"] == "LATE_ARRIVAL")
]

quality_check = quality[
    (quality["run_id"] == "RUN-005")
    & (quality["rule_name"] == "watermark_compliance")
]

if late_records.empty:
    print("No late-arriving records detected.")
else:
    # Build incident report
    report = late_records[["order_id", "order_date"]].copy()

    report.insert(0, "incident_id", "INC-05")
    report["watermark"] = watermark.strftime("%Y-%m-%d %H:%M:%S")
    report["severity"] = "Medium"
    report["status"] = "DETECTED"
    report["evidence"] = (
        "Order event date is earlier than the configured watermark."
    )
    report["root_cause"] = (
        "Records with older event dates were found in the current batch."
    )
    report["recommended_action"] = (
        "Validate the records and process them through an approved "
        "late-arrival handling procedure without changing raw data."
    )

    # Add pipeline evidence to the report
    if not run_logs.empty and not quality_check.empty:
        report["pipeline_evidence"] = run_logs.iloc[0]["message"]
        report["quality_failed_count"] = quality_check.iloc[0]["failed_count"]
        report["quality_status"] = quality_check.iloc[0]["status"]
    else:
        report["pipeline_evidence"] = "Supporting pipeline evidence not found."
        report["quality_failed_count"] = None
        report["quality_status"] = "NOT VERIFIED"

    output_file = OUTPUT_DIR / "inc_05_late_arrival.csv"
    report.to_csv(output_file, index=False)

    print("\n========== INC-05 LATE ARRIVAL REPORT ==========")
    print("Configured watermark:", watermark)
    print("Late-arriving records:", len(report))
    print("\nIncident details:")
    print(report[
        ["incident_id", "order_id", "order_date",
         "watermark", "severity", "status"]
    ].to_string(index=False))

    print("\nPipeline evidence:")
    print(report["pipeline_evidence"].iloc[0])

    print("\nReport saved to:", output_file)
