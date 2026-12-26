
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)

# Read order data
orders = pd.read_csv(DATA_DIR / "orders_batch.csv")

# Identify duplicate order IDs
duplicate_rows = orders[
    orders.duplicated(subset=["order_id"], keep=False)
].copy()

# Generate incident report
incidents = []

if not duplicate_rows.empty:

    duplicate_counts = (
        duplicate_rows.groupby("order_id")
        .size()
        .reset_index(name="occurrences")
    )

    for _, duplicate in duplicate_counts.iterrows():

        order_id = duplicate["order_id"]
        occurrences = int(duplicate["occurrences"])

        incidents.append({
            "incident_id": "INC-02",
            "order_id": order_id,
            "occurrences": occurrences,
            "extra_duplicate_rows": occurrences - 1,
            "severity": "High",
            "status": "DETECTED",
            "evidence": (
                f"Order ID {order_id} appears "
                f"{occurrences} times in the batch."
            ),
            "root_cause": (
                "Possible duplicate batch processing "
                "after a retry or timeout."
            ),
            "recommended_action": (
                "Verify batch history and business key. "
                "Deduplicate staging data using order_id "
                "after approval."
            )
        })

result = pd.DataFrame(incidents)

# Save duplicate incident report
output_file = OUTPUT_DIR / "inc_02_duplicates.csv"
result.to_csv(output_file, index=False)

# Display results
print("\n========== INC-02 DETECTION REPORT ==========")
print(f"Total order rows: {len(orders)}")
print(f"Unique order IDs: {orders['order_id'].nunique()}")
print(f"Duplicate order IDs: {len(incidents)}")

if result.empty:
    print("No duplicate orders detected.")
else:
    print(result.to_string(index=False))

print(f"\nReport saved to: {output_file}")
print("=============================================")
