import sqlite3
import tempfile
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.fraud_economics import economics
from src.investigation_priority import replay


class ReviewTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "test.db"
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE TABLE transactions(record_id INTEGER PRIMARY KEY, step INTEGER, "
                       "transaction_type TEXT, amount_minor INTEGER, legacy_flag INTEGER, is_fraud INTEGER)")
            db.executemany("INSERT INTO transactions VALUES (?,?,?,?,?,?)", [
                (1, 1, "TRANSFER", 100, 1, 1),
                (2, 24, "TRANSFER", 200, 0, 0),
                (3, 25, "PAYMENT", 300, 1, 1),
                (4, 25, "TRANSFER", 300, 0, 0),
                (5, 26, "PAYMENT", 400, 0, 1),
            ])

    def simulate(self, cap=1):
        return replay(self.path, "full", "1", cap)

    def test_cap_resets_at_step_25_and_ties_use_id(self):
        before = self.path.read_bytes()
        result = self.simulate()
        self.assertEqual(result["policies"]["Combine"],
                         dict(alerts=4, reviewed=2, hits=1, overflow_days=2))
        self.assertEqual(result["policies"]["Replace"]["hits"], 0)
        self.assertEqual(result["policies"]["Legacy"]["hits"], 2)
        self.assertEqual(self.path.read_bytes(), before)

    def test_costs_and_exposure(self):
        row = economics(self.simulate(), 15, 2000, 70, 25)[2]
        self.assertEqual(row["Net value"], 1345)
        self.assertEqual(row["Missed exposure"], 4000)
        self.assertEqual(row["ROI (%)"], 2445.45)
        self.assertEqual(economics(self.simulate(), 15, 2000, 0, 25)[2]["Net value"], -55)

    def test_zero_capacity_and_zero_cost(self):
        row = economics(self.simulate(0), 15, 2000, 70, 25)[2]
        self.assertIsNone(row["ROI (%)"])
        self.assertEqual(row["Labels missed"], 3)
        self.assertEqual(row["Overflow"], 4)
        self.assertIsNone(economics(self.simulate(), 0, 100, 100, 0)[0]["ROI (%)"])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            self.simulate(-1)
        with self.assertRaises(ValueError):
            economics(self.simulate(), 1, 2, 101, 0)
        with sqlite3.connect(self.path) as db:
            db.execute("UPDATE transactions SET is_fraud=NULL WHERE record_id=5")
        with self.assertRaises(ValueError):
            self.simulate()

    def test_dashboard_reprices_and_hides_stale_results(self):
        app = AppTest.from_string(f"from app import main\nmain({str(self.path)!r})").run()
        app.text_input(key="rule_threshold").set_value("1")
        app.number_input(key="daily_capacity").set_value(1)
        app.button(key="simulate").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[2].value, "1,345.00")
        app.slider(key="recovery_pct").set_value(0).run()
        self.assertEqual(app.metric[2].value, "-55.00")
        app.number_input(key="daily_capacity").set_value(3).run()
        self.assertFalse(app.metric)
        self.assertFalse(app.exception)
