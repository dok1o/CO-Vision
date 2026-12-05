import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from .backtest import control_nights, perturbed_weights, read_cases, stats
from .index import WEIGHTS


class BacktestTests(unittest.TestCase):
    def test_matching_uses_evening_month(self):
        night = date(2021, 2, 28)
        self.assertEqual(control_nights(night), [date(2021,2,n) for n in [7,14,21]])

    def test_sensitivity_and_empty_metrics(self):
        for factor in WEIGHTS:
            w = perturbed_weights(factor, 1.2)
            self.assertAlmostEqual(sum(w.values()), 1)
            self.assertGreater(w[factor], WEIGHTS[factor])
        self.assertIsNone(stats([])["red_fraction"])
        self.assertEqual(stats([59.999, 60])["red_fraction"], .5)

    def test_case_audit(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "cases.csv"
            path.write_text("place,lat,lon,date,device,source\n"
                            "X,50,80,2023-01-02,stove,https://example.org/a\n"
                            "X,50,80,2023-01-02,stove,https://example.org/a\n")
            self.assertEqual(len(read_cases(path)[1]), 2)
            cases, excluded = read_cases(path, True)
            self.assertEqual(len(cases), 1)
            self.assertIn("duplicate", excluded[0]["reason"])
