# AI-Powered Autonomous Data Pipeline Recovery & Reliability Platform

## 1. Project Overview

The **AI-Powered Autonomous Data Pipeline Recovery & Reliability Platform** is a data engineering project developed as part of the HCL Model Hackathon – Day 06.

The project focuses on monitoring data pipelines, detecting failures, identifying root causes, assessing business impact, recommending recovery actions, and verifying pipeline recovery.

It aims to improve data pipeline reliability by combining Python-based data analysis, automated incident detection, AI-assisted diagnosis, and recovery planning.

## 2. Project Objectives

- Monitor pipeline execution and identify failures.
- Detect data pipeline incidents and assign severity levels.
- Identify possible root causes using pipeline logs and data evidence.
- Assess the impact of incidents on business operations.
- Recommend appropriate recovery actions.
- Simulate recovery operations and verify the results.
- Maintain reliable and consistent data processing.

## 3. Project Architecture

The project follows a six-mission architecture:

```text
                 SOURCE DATA
                      |
                      v
          MISSION 01: OBSERVABILITY
          Pipeline Monitoring & Logs
                      |
                      v
        MISSION 02: INCIDENT DETECTION
          Incident Identification
             & Severity Assessment
                      |
                      v
         MISSION 03: AI ROOT CAUSE
             Root Cause Analysis
                      |
                      v
        MISSION 04: BUSINESS IMPACT
             Impact Assessment
                      |
                      v
        MISSION 05: RECOVERY PLANNER
             Recovery Recommendations
                      |
                      v
       MISSION 06: RECOVERY SIMULATION
          Recovery & Verification
                      |
                      v
              FINAL RESULTS
```

## 4. Six Project Missions

### Mission 01 – Observability Engine

- Monitor pipeline execution and task statuses.
- Analyze pipeline runs and execution logs.
- Identify failed tasks and pipeline execution issues.
- Provide operational visibility into pipeline performance.

### Mission 02 – Incident Detection and Severity

- Detect pipeline and data-quality incidents.
- Identify affected records and datasets.
- Calculate incident severity using evidence and predefined rules.
- Generate structured incident reports.

The platform handles six incident scenarios:

| Incident ID | Incident Description |
|---|---|
| INC-01 | Partial Data Load |
| INC-02 | Duplicate Batch Processing |
| INC-03 | Payment Reconciliation Mismatch |
| INC-04 | Schema Drift |
| INC-05 | Late-Arriving Data |
| INC-06 | Data Quality Threshold Breach |

### Mission 03 – AI Root Cause Assistant

- Analyze detected incidents and supporting evidence.
- Identify possible root causes.
- Interpret pipeline logs and error information.
- Generate explanations and diagnostic recommendations.

### Mission 04 – Business Impact Assessment

- Evaluate the impact of pipeline failures on business operations.
- Identify affected orders, payments, and records.
- Assess the potential impact on reporting and business processes.
- Generate business impact information.

### Mission 05 – Recovery Recommendation Planner

- Recommend suitable recovery actions for detected incidents.
- Identify the steps required to resolve pipeline failures.
- Consider dependencies and recovery requirements.
- Support approval-based recovery planning.

### Mission 06 – Recovery Simulation and Verification

- Simulate proposed recovery operations.
- Verify whether recovery actions resolve identified issues.
- Compare pipeline and data-quality results before and after recovery.
- Generate recovery verification results.

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core development and automation |
| Pandas | Data processing and analysis |
| NumPy | Numerical operations |
| SQL | Data validation and reconciliation where applicable |
| Jupyter Notebook | Development and analysis |
| CSV | Input datasets and generated reports |
| JSON | Pipeline configuration |
| Git & GitHub | Version control and team collaboration |
| AI-assisted analysis | Root cause explanation and recovery recommendations |

## 6. Dataset Description

The project uses structured CSV and JSON files containing pipeline execution information, transaction records, inventory information, and data-quality results.

The `Data/` directory contains:

| File | Description |
|---|---|
| `pipeline_runs.csv` | Pipeline execution details |
| `pipeline_tasks.csv` | Individual pipeline task information |
| `pipeline_logs.csv` | Pipeline execution logs and errors |
| `orders_batch.csv` | Order transaction records |
| `payments_batch.csv` | Payment transaction records |
| `inventory_snapshot.csv` | Inventory snapshot information |
| `data_quality_results.csv` | Data-quality validation results |
| `pipeline_config.json` | Pipeline thresholds and configuration settings |

## 7. Repository Structure

```text
AI-POWERED-AUTONOMOUS-D
