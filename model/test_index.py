import unittest
from datetime import date, timedelta

from .index import (ALMATY, Hour, MissingWeather, agreement, alert_eligible, draft_pa, epoch,
                    factors_for_hour, index_points, level, night_features, summarise)


class IndexTests(unittest.TestCase):
    def test_physics_units_and_thresholds(self):
        self.assertAlmostEqual(draft_pa(-10), 19.77, delta=.08)
        self.assertLess(draft_pa(5), draft_pa(-10))
        h = Hour(-10, -5, 95, 2, 15, 0)
        f = factors_for_hour(h, -18, 3, "open_chamber")
        self.assertEqual(f, dict(draft=0, thaw=1, inv=1, fog=0, gust=.5, frost=1))
        self.assertEqual(index_points(f, "open_chamber"), 55)
        self.assertEqual(index_points(f, "closed_chamber"), 22)
        self.assertEqual([level(i) for i in [34.999,35,59.999,60]], ["green","yellow","yellow","red"])

    def test_ensemble_policy(self):
        self.assertEqual(agreement(3, 5, 5), .6)
        self.assertIsNone(agreement(3, 3, 5))
        self.assertIsNone(agreement(0, 0, 0))
        for i, c, expected in [(60,.6,True),(60,.5999,False),(59.999,1,False),(70,None,False)]:
            self.assertEqual(alert_eligible(i, c), expected)

    def test_proxy_and_missing_inputs(self):
        h = Hour(0, None, 96, 1, 20, 0)
        self.assertEqual(factors_for_hour(h, -8, 0, "stove", archive_proxy=True)["inv"], 1)
        with self.assertRaises(MissingWeather):
            factors_for_hour(h, -8, 0, "stove")
        with self.assertRaises(MissingWeather):
            factors_for_hour(Hour(0, 1, 80, 2, None, 0), -8, 0, "stove")

    def test_window_and_explanation(self):
        f = dict(draft=0, thaw=1, inv=1, fog=1, gust=0, frost=1)
        calm = dict.fromkeys(f, 0)
        r = summarise([("20", f), ("21", calm), ("22", f)], "stove")
        self.assertEqual(r["night_index"], 60)
        self.assertEqual(r["window"], ["20", "22"])
        self.assertEqual(r["red_hours"], ["20", "22"])
        self.assertEqual(sum(r["contributions"].values()), 60)
        self.assertEqual(summarise([("20", calm)], "stove")["window"], [])

    def test_history_and_date_boundary(self):
        day = date(2024, 1, 2)
        start = epoch(day - timedelta(days=3), 0, ALMATY)
        end = epoch(day + timedelta(days=1), 8, ALMATY)
        series = {t: Hour(-16, -16, 50, 1, 2, 0) for t in range(start,end+1,3600)}
        for t in range(epoch(day, 0, ALMATY), end+1, 3600):
            series[t] = Hour(0, 0, 50, 1, 2, 0)
        profile = night_features(series, day, "stove")
        self.assertEqual(len(profile), 13)
        self.assertEqual(profile[0][1]["frost"], 1)
        self.assertEqual(profile[-1][1]["frost"], 0)
        self.assertTrue(profile[-1][0].endswith("08:00+06:00"))
        del series[end]
        with self.assertRaises(MissingWeather):
            night_features(series, day, "stove")
