import sqlite3
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest
from src.cohort_dashboard import cohort_data
from src.explorer import explore
from tests import test_explorer


class CohortDashboardTests(unittest.TestCase):
    def setUp(self):
        fixture = test_explorer.ExplorerTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.database = fixture.database

    def test_all_matches_not_displayed_rows(self):
        result = explore(self.database, limit=1, include_timeline=True)
        self.assertEqual(len(result["rows"]), 1)
        for key, expected in [("records", 4), ("fraud_labels", 2), ("legacy_flags", 1)]:
            self.assertEqual(sum(row[key] for row in result["timeline"]), expected)
        self.assertEqual(cohort_data(result)["fraud_labeled_share"], .5)

    def test_filters_apply_to_timeline_and_rates(self):
        result = explore(self.database, account_id="A", kind="TRANSFER",
                         step_min=2, amount_min="2", include_timeline=True)
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["timeline"], [
            {"step_start": 2, "step_end": 2, "records": 1, "fraud_labels": 0, "legacy_flags": 1}
        ])
        self.assertEqual(cohort_data(result)["legacy_flagged_share"], 1)

    def test_empty_cohort_has_no_rate(self):
        result = explore(self.database, account_id="NO_MATCH", include_timeline=True)
        data = cohort_data(result)
        self.assertIsNone(data["fraud_labeled_share"])
        self.assertIsNone(data["legacy_flagged_share"])
        self.assertEqual(data["timeline"], [])

    def test_gaps_are_zero_and_output_is_bounded(self):
        with sqlite3.connect(self.database) as conn:
            conn.execute("UPDATE transactions SET step=1000 WHERE record_id=4")
        result = explore(self.database, include_timeline=True)
        self.assertLessEqual(len(result["timeline"]), 24)
        self.assertTrue(any(row["records"] == 0 for row in result["timeline"]))
        self.assertEqual(sum(row["records"] for row in result["timeline"]), 4)
        self.assertEqual(result["timeline"][-1]["step_end"], 1000)

    def test_read_only_and_default_contract(self):
        before = self.database.read_bytes()
        self.assertNotIn("timeline", explore(self.database))
        explore(self.database, include_timeline=True)
        self.assertEqual(self.database.read_bytes(), before)
        with self.assertRaises(ValueError):
            explore(self.database, include_timeline=1)

    def test_ui_dashboard_filters_and_chart_control(self):
        app = AppTest.from_string("from app import main\nmain(" + repr(str(self.database)) + ")", default_timeout=10).run()
        app.button[0].click().run()
        self.assertFalse(app.exception)
        values = {metric.label: metric.value for metric in app.metric}
        self.assertEqual(values["Fraud-labeled share of cohort"], "50.00%")
        app.radio(key="cohort_trend_measure").set_value("Legacy-flagged records").run()
        self.assertFalse(app.exception)
        app.selectbox[1].select("1")
        app.button[0].click().run()
        values = {metric.label: metric.value for metric in app.metric}
        self.assertEqual(values["Fraud-labeled share of cohort"], "100.00%")
        self.assertFalse(app.exception)

    def test_committed_demo_and_source_switch_clear_results(self):
        import app as app_module
        demo = Path(__file__).resolve().parents[1] / "demo/transactions.json"
        missing = demo.parents[1] / "data/__cohort_test_missing__.db"
        with patch.object(app_module, "DEFAULT_DATABASE", missing):
            app = AppTest.from_string("from app import main\nmain()", default_timeout=10).run()
            app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertEqual(app.metric[0].value, "2,579")
            self.assertTrue(any("not representative" in w.value for w in app.warning))
            result = app.session_state["explorer_result"]
            self.assertEqual(sum(row["records"] for row in result["timeline"]), 2579)
            app.radio[0].set_value("Full local database").run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.metric), 0)


if __name__ == "__main__":
    unittest.main()
