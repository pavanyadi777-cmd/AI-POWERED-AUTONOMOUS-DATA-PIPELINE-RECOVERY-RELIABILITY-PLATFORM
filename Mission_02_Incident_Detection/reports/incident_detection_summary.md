# Day 06 – Incident Detection Module

## Project Overview

Developed an evidence-based incident detection module for the AI-Powered Autonomous Data Pipeline Recovery and Reliability Platform.

The module uses Python and Pandas to analyze pipeline execution records, source datasets, payment information, configuration thresholds, and data-quality results.

It detects six types of pipeline incidents and generates individual CSV reports containing findings, severity, evidence, possible root causes, and recommended actions.

## Technologies Used

- Python
- Pandas
- NumPy
- CSV and JSON data processing

## Incident Detection Summary

| Incident | Detection | Result |
|---|---|---|
| INC-01 | Partial Load | 180 missing records detected |
| INC-02 | Duplicate Batch | 1 duplicate order ID detected |
| INC-03 | Payment Reconciliation | Payment issues identified |
| INC-04 | Schema Drift | 1 schema mismatch detected |
| INC-05 | Late-Arriving Data | 2 late records detected |
| INC-06 | Data Quality Threshold | Quality rule failure detected |

## Implementation

- Created six independent Python detection scripts.
- Used configuration-driven thresholds where applicable.
- Analyzed pipeline logs and quality-check results as supporting evidence.
- Generated six separate CSV incident reports.
- Preserved original input datasets without modifying them.
- Included severity, incident status, evidence, root cause, and recommended action in the detection reports.

## Important Validation Findings

For INC-05, two order dates were earlier than the configured watermark.

For INC-06, the pipeline reported 8 failed records out of 500 (1.6%). This was below the configured 2.0% maximum rejection percentage, although the individual `valid_order_fields` rule was marked FAILED.

## Outcome

Successfully implemented the six assigned incident detection scenarios and generated corresponding CSV reports.

The module provides evidence-based incident identification and recommended actions. It does not automatically execute recovery operations; recovery requires appropriate approval.
