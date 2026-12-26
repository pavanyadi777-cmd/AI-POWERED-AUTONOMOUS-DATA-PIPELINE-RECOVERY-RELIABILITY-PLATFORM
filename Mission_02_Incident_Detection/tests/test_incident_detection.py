
import unittest
from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"

EXPECTED_REPORTS = {
    "inc_01_partial_load.csv": "INC-01",
    "inc_02_duplicates.csv": "INC-02",
    "inc_03_payment_reconciliation.csv": "INC-03",
    "inc_04_schema_drift.csv": "INC-04",
    "inc_05_late_arrival.csv": "INC-05",
    "inc_06_quality_threshold.csv": "INC-06",
}


class TestIncidentDetection(unittest.TestCase):

    def test_all_six_reports_exist(self):
        for filename in EXPECTED_REPORTS:
            with self.subTest(report=filename):
                self.assertTrue(
                    (OUTPUT_DIR / filename).is_file(),
                    f"Missing report: {filename}"
                )

    def test_reports_are_not_empty(self):
        for filename in EXPECTED_REPORTS:
            with self.subTest(report=filename):
                report = pd.read_csv(OUTPUT_DIR / filename)
                self.assertGreater(len(report), 0)

    def test_correct_incident_ids(self):
        for filename, expected_id in EXPECTED_REPORTS.items():
            with self.subTest(report=filename):
                report = pd.read_csv(OUTPUT_DIR / filename)
                self.assertIn("incident_id", report.columns)
                self.assertTrue(
                    (report["incident_id"] == expected_id).all()
                )

    def test_reports_have_status_and_severity(self):
        for filename in EXPECTED_REPORTS:
            with self.subTest(report=filename):
                report = pd.read_csv(OUTPUT_DIR / filename)
                self.assertIn("status", report.columns)
                self.assertIn("severity", report.columns)
                self.assertTrue(report["status"].notna().all())
                self.assertTrue(report["severity"].notna().all())

    def test_incident_01_missing_records(self):
        report = pd.read_csv(
            OUTPUT_DIR / "inc_01_partial_load.csv"
        )
        self.assertEqual(int(report["missing_count"].sum()), 180)

    def test_incident_02_duplicate_records(self):
        report = pd.read_csv(
            OUTPUT_DIR / "inc_02_duplicates.csv"
        )
        self.assertEqual(int(report["extra_duplicate_rows"].sum()), 1)

    def test_incident_05_late_records(self):
        report = pd.read_csv(
            OUTPUT_DIR / "inc_05_late_arrival.csv"
        )
        self.assertEqual(len(report), 2)

    def test_incident_06_threshold_calculation(self):
        report = pd.read_csv(
            OUTPUT_DIR / "inc_06_quality_threshold.csv"
        )
        self.assertAlmostEqual(
            float(report.iloc[0]["rejected_percentage"]), 1.6
        )
        self.assertFalse(
            bool(report.iloc[0]["percentage_threshold_breached"])
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
