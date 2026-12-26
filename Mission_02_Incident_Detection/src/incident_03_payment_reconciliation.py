
import json
import os
import pandas as pd


# ==================================================
# INC-03: PAYMENT RECONCILIATION
# ==================================================

# 1. LOAD INPUT FILES

orders = pd.read_csv("data/orders_batch.csv")
payments = pd.read_csv("data/payments_batch.csv")

with open("data/pipeline_config.json", "r") as file:
    config = json.load(file)

tolerance = float(
    config["expected_thresholds"]["payment_amount_variance"]
)


# 2. PREPARE ORDER DATA

orders = orders.drop_duplicates(
    subset=["order_id"],
    keep="first"
).copy()

orders["expected_amount"] = (
    orders["quantity"]
    * orders["unit_price"]
    * (1 - orders["discount"])
)

order_ids = set(orders["order_id"].dropna())


# 3. DETECT DUPLICATE PAYMENT IDs

duplicate_rows = payments[
    payments.duplicated(
        subset=["payment_id"],
        keep=False
    )
].copy()

issues = []

for payment_id, group in duplicate_rows.groupby("payment_id"):

    issues.append({
        "incident_id": "INC-03",
        "issue_type": "DUPLICATE_PAYMENT_ID",
        "order_id": group["order_id"].iloc[0],
        "payment_id": payment_id,
        "expected_amount": None,
        "actual_amount": None,
        "difference": None,
        "severity": "High",
        "status": "DETECTED",
        "evidence": (
            f"Payment ID {payment_id} appears "
            f"{len(group)} times."
        ),
        "recommended_action": (
            "Verify the payment transaction in the source system "
            "and investigate the repeated record."
        )
    })


# 4. REMOVE REPEATED PAYMENT ROWS FOR CALCULATIONS

# This affects calculations only.
# The original payments CSV is not modified.

unique_payments = payments.drop_duplicates(
    subset=["payment_id"],
    keep="first"
).copy()

successful = unique_payments[
    unique_payments["payment_status"] == "SUCCESS"
].copy()

pending = unique_payments[
    unique_payments["payment_status"] == "PENDING"
].copy()


# 5. DETECT ORDERS WITH NO PAYMENT RECORD

payment_order_ids = set(
    unique_payments["order_id"].dropna()
)

orders_without_payment = orders[
    ~orders["order_id"].isin(payment_order_ids)
]

for _, order in orders_without_payment.iterrows():

    issues.append({
        "incident_id": "INC-03",
        "issue_type": "NO_PAYMENT_RECORD",
        "order_id": order["order_id"],
        "payment_id": None,
        "expected_amount": round(
            float(order["expected_amount"]), 2
        ),
        "actual_amount": None,
        "difference": None,
        "severity": "Critical",
        "status": "DETECTED",
        "evidence": "No payment record exists for this order.",
        "recommended_action": (
            "Check the payment source and investigate "
            "the missing payment record."
        )
    })


# 6. DETECT PENDING PAYMENTS

for _, payment in pending.iterrows():

    issues.append({
        "incident_id": "INC-03",
        "issue_type": "PENDING_PAYMENT",
        "order_id": payment["order_id"],
        "payment_id": payment["payment_id"],
        "expected_amount": None,
        "actual_amount": round(
            float(payment["amount"]), 2
        ),
        "difference": None,
        "severity": "Medium",
        "status": "DETECTED",
        "evidence": "Payment status is PENDING.",
        "recommended_action": (
            "Check the payment gateway for the final "
            "transaction status."
        )
    })


# 7. DETECT MULTIPLE DISTINCT SUCCESSFUL PAYMENTS

successful_counts = (
    successful.groupby("order_id")["payment_id"]
    .nunique()
)

multiple_success_orders = successful_counts[
    successful_counts > 1
]

for order_id, count in multiple_success_orders.items():

    payment_ids = successful[
        successful["order_id"] == order_id
    ]["payment_id"].tolist()

    issues.append({
        "incident_id": "INC-03",
        "issue_type": "MULTIPLE_SUCCESSFUL_PAYMENTS",
        "order_id": order_id,
        "payment_id": ", ".join(payment_ids),
        "expected_amount": None,
        "actual_amount": None,
        "difference": None,
        "severity": "High",
        "status": "DETECTED",
        "evidence": (
            f"{count} distinct successful payment IDs "
            "exist for this order."
        ),
        "recommended_action": (
            "Verify whether the order was charged more than once."
        )
    })


# 8. RECONCILE SUCCESSFUL PAYMENT AMOUNTS

successful_totals = (
    successful.groupby("order_id")["amount"]
    .sum()
    .reset_index(name="actual_amount")
)

reconciliation = orders[
    ["order_id", "expected_amount"]
].merge(
    successful_totals,
    on="order_id",
    how="inner"
)

reconciliation["difference"] = (
    reconciliation["actual_amount"]
    - reconciliation["expected_amount"]
)

mismatches = reconciliation[
    reconciliation["difference"].abs() > tolerance
]

for _, row in mismatches.iterrows():

    issues.append({
        "incident_id": "INC-03",
        "issue_type": "AMOUNT_MISMATCH",
        "order_id": row["order_id"],
        "payment_id": None,
        "expected_amount": round(
            float(row["expected_amount"]), 2
        ),
        "actual_amount": round(
            float(row["actual_amount"]), 2
        ),
        "difference": round(
            float(row["difference"]), 2
        ),
        "severity": "High",
        "status": "DETECTED",
        "evidence": (
            f"Payment difference exceeds tolerance "
            f"of {tolerance}."
        ),
        "recommended_action": (
            "Verify the order calculation and payment transaction."
        )
    })


# 9. DETECT PAYMENTS WITH UNKNOWN ORDER IDs

unmatched_payments = unique_payments[
    ~unique_payments["order_id"].isin(order_ids)
]

for _, payment in unmatched_payments.iterrows():

    issues.append({
        "incident_id": "INC-03",
        "issue_type": "UNMATCHED_PAYMENT_ORDER",
        "order_id": payment["order_id"],
        "payment_id": payment["payment_id"],
        "expected_amount": None,
        "actual_amount": round(
            float(payment["amount"]), 2
        ),
        "difference": None,
        "severity": "High",
        "status": "DETECTED",
        "evidence": (
            "Payment refers to an order ID not found in orders."
        ),
        "recommended_action": (
            "Verify the order reference with the source system."
        )
    })


# 10. SAVE INCIDENT REPORT

os.makedirs("output", exist_ok=True)

columns = [
    "incident_id",
    "issue_type",
    "order_id",
    "payment_id",
    "expected_amount",
    "actual_amount",
    "difference",
    "severity",
    "status",
    "evidence",
    "recommended_action"
]

report = pd.DataFrame(issues, columns=columns)

output_path = "output/inc_03_payment_reconciliation.csv"

report.to_csv(output_path, index=False)


# 11. PRINT SUMMARY

print("\n========== INC-03 PAYMENT RECONCILIATION REPORT ==========")

print(f"Total orders checked: {len(orders)}")
print(f"Total payment records: {len(payments)}")
print(f"Unique payment records: {len(unique_payments)}")
print(f"Successful payment records: {len(successful)}")
print(f"Pending payment records: {len(pending)}")
print(f"Payment variance tolerance: {tolerance}")

print("\nIssue breakdown:")

if report.empty:
    print("No issues detected.")
else:
    print(
        report["issue_type"]
        .value_counts()
        .to_string()
    )

print(f"\nTotal issues detected: {len(report)}")
print(f"Report saved to: {output_path}")
