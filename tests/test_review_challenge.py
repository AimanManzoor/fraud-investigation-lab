import json
from pathlib import Path
import tempfile
import unittest

from streamlit.testing.v1 import AppTest
from src.demo import COLUMNS
from src.review_challenge import REASONS, load_round, score


class ChallengeTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "sample.json"
        self.rows = [[i, i, "TRANSFER", (20-i)*100, "X", "Y", i % 2, 0]
                     for i in range(1, 20)]
        self.write()

    def write(self):
        self.path.write_text(json.dumps(dict(format_version=1, columns=COLUMNS.split(","),
                                             rows=self.rows)))

    def test_label_flip_does_not_change_cards_or_advice(self):
        cards, labels, advice = load_round(self.path)
        self.assertEqual([c["Case"] for c in sorted(cards, key=lambda c: float(c["Amount"]),
                                                   reverse=True)[:3]], advice)
        for row in self.rows:
            row[-2] = 1 - row[-2]
            row[-1] = 1
        self.write()
        other, changed, rule = load_round(self.path)
        self.assertEqual((cards, advice), (other, rule))
        self.assertNotEqual(labels, changed)

    def test_invalid_choices(self):
        _, labels, rule = load_round(self.path)
        for picks in ("AAE", "AB", "ABCD", "ABZ"):
            with self.assertRaises(ValueError):
                score(labels, picks, rule, rule, REASONS[0])

    def test_equal_workload(self):
        labels = dict(zip("ABCDEF", (0, 0, 0, 1, 1, 1)))
        result = score(labels, "ABC", "DBF", "DEF", REASONS[0])
        self.assertEqual([r["Labels covered"] for r in result["summary"]], [0, 2, 3])
        self.assertEqual([r["Labels missed"] for r in result["summary"]], [3, 1, 0])

    def test_reveal_and_reset(self):
        a = AppTest.from_string("from src.review_challenge import render_challenge\n"
                                f"render_challenge({str(self.path)!r})").run()
        a.button[0].click().run()
        self.assertTrue(a.button[0].disabled)
        self.assertEqual(list(a.dataframe[0].value.columns), ["Case", "Step", "Amount"])
        a.multiselect[0].set_value(list("ABC")).run()
        a.button[0].click().run()
        self.assertEqual(len(a.dataframe), 1)
        self.assertTrue(a.button[0].disabled)
        a.multiselect[0].set_value(list("DEF"))
        a.radio[0].set_value(REASONS[0]).run()
        a.button[0].click().run()
        self.assertFalse(a.exception)
        self.assertEqual(len(a.dataframe), 3)
        self.assertIn("Synthetic label", a.dataframe[-1].value.columns)
        a.button[0].click().run()
        self.assertFalse(a.dataframe)
        self.assertFalse(a.exception)
