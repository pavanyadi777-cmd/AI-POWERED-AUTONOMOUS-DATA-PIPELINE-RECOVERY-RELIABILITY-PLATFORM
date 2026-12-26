# AI-Powered Autonomous Data Pipeline Recovery & Reliability Platform

NorthStar Retail Analytics — Model Hackathon (Day 06, 26 December 2026). This repository implements observability, deterministic validation, AI-assisted root-cause diagnosis, human-gated recovery simulation, and acceptance testing for e-commerce data pipelines[cite: 6, 7, 8, 9, 10, 11, 12].

---

## Architecture Diagram

![NorthStar AI-Powered Autonomous Data Pipeline Architecture](architecture.png)

*(Place the generated diagram image at `architecture.png` in the repo root, or update the path to `documentation/architecture.png` if you store docs in a subfolder.)*

---

## Project Scope & Incident Pack

* **INC-01:** Partial pipeline load (`RUN-001`: 500 source rows, 320 loaded, `FAILED`)
* **INC-02:** Duplicate batch after retry (`RUN-002`: retry duplicates `order_id`s)
* **INC-03:** Payment reconciliation mismatch (`RUN-003`: order vs. payment count/amount variance)
* **INC-04:** Schema drift (`RUN-004`: column rename/type change such as `unit_price` vs. `unit_cost`)
* **INC-05:** Late-arriving data (`RUN-005`: event dates earlier than `late_arrival_watermark`)
* **INC-06:** Data-quality threshold breach (invalid dates, missing foreign keys, negative quantities)[cite: 6, 8]

### Engineering Coverage
* **Core Missions (A–F):** Pipeline observability, deterministic incident rules & severity, AI root-cause assistant, business impact calculation, recovery planner, and local recovery simulation with before/after checks[cite: 8, 9, 10].
* **Advanced Requirements (3+):** Idempotent batch registry (`A1`), watermark & controlled backfill (`A3`), structured AI JSON contract (`A4`), human approval gate & audit trail (`A5`), drift detection (`A7`), and recovery effectiveness scorecard (`A8`)[cite: 9, 10].
* **Mandatory Acceptance Tests (1–8):** Replay idempotency, partial-load staging recovery, schema drift diff, payment variance calculation, late-arrival backfill, before/after recovery proof, AI-disabled deterministic fallback, and human-approval/rejection gating[cite: 10, 11].

---

## Safety & Design Constraints

* AI models never execute SQL, shell commands, or pipeline mutations directly.
* Deterministic Python/SQL handles all counts, totals, duplicates, severity rules, and verification checks.
* Local demo data only; no production systems or databases.
* Simulated state-changing recovery actions require explicit human approval and an audit record.
* No hardcoded credentials or committed API keys; use environment variables or excluded local config files.
* Raw input files stay read-only; recovery outputs write to a separate staging/recovery location.
* Insufficient evidence is reported as `Needs investigation` rather than guessed[cite: 6, 7, 10, 11].

---

## Repository Structure

```text
Incident-scenario-pack/
├── README.md
├── architecture.png
├── .gitignore
├── Data/
│   ├── orders_batch.csv
│   ├── payments_batch.csv
│   ├── inventory_snapshot.csv
│   ├── pipeline_runs.csv
│   ├── pipeline_tasks.csv
│   ├── pipeline_logs.csv
│   ├── data_quality_results.csv
│   └── pipeline_config.json
├── Acceptance test/
│   ├── run_acceptance_tests.py
│   └── approval_audit.jsonl
├── Recovery out/                  # Local/staged recovery outputs (not raw inputs)
├── ingestion/                     # Teammate module: ingestion, schema contract, watermarks
├── rules/                         # Teammate module: deterministic DQ & reconciliation
└── ai_console/                    # Teammate module: AI diagnosis wrapper & dashboard UI
