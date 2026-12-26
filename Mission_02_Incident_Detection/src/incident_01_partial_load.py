
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)

runs = pd.read_csv(DATA_DIR / "pipeline_runs.csv")
tasks = pd.read_csv(DATA_DIR / "pipeline_tasks.csv")
logs = pd.read_csv(DATA_DIR / "pipeline_logs.csv")

incidents = []

for _, run in runs.iterrows():

    run_id = run["run_id"]

    # Get load-stage task
    load_task = tasks[
        (tasks["run_id"] == run_id) &
        (tasks["task_name"] == "load")
    ]

    if load_task.empty:
        continue

    task = load_task.iloc[0]

    rows_read = int(task["rows_read"])
    rows_written = int(task["rows_written"])

    # Confirm a genuine failed partial load
    if (
        run["status"] == "FAILED"
        and task["task_status"] == "FAILED"
        and rows_written < rows_read
    ):

        log = logs[
            (logs["run_id"] == run_id) &
            (logs["error_code"] == "LOAD_PARTIAL")
        ]

        evidence = (
            log.iloc[0]["message"]
            if not log.empty
            else f"Load task read {rows_read} rows but wrote {rows_written}."
        )

        incidents.append({
            "incident_id": "INC-01",
            "run_id": run_id,
            "pipeline_name": run["pipeline_name"],
            "severity": "Critical",
            "rows_read": rows_read,
            "rows_written": rows_written,
            "missing_count": rows_read - rows_written,
            "status": "DETECTED",
            "evidence": evidence,
            "root_cause": "Partial failure during load stage",
            "recommended_action": (
                "Inspect staging and target records. "
                "Require approval before controlled restart."
            )
        })

result = pd.DataFrame(incidents)

output_file = OUTPUT_DIR / "inc_01_partial_load.csv"
result.to_csv(output_file, index=False)

print("\n========== INC-01 DETECTION REPORT ==========")

if result.empty:
    print("No partial load incidents detected.")
else:
    print(result.to_string(index=False))

print(f"\nReport saved to: {output_file}")
print("=============================================")
