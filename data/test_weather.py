import unittest
from datetime import date
from unittest.mock import patch

from data.weather import DAY, district_points, get_history, load_bundle
from model.weather import forecast_card


class OfflineDemoTests(unittest.TestCase):
    night = date(2026, 12, 5)

    @patch("data.weather.urlopen", side_effect=AssertionError("offline network request"))
    def test_packaged_weather_and_members(self, _):
        bundle = load_bundle(self.night, date(2023, 1, 23), offline=True)
        self.assertEqual(len(bundle), 8)
        for sources in bundle.values():
            for kind, payload in sources.items():
                hourly = payload["data"]["hourly"]
                self.assertEqual(hourly["time"][1]-hourly["time"][0], 3600)
                if kind == "ensemble":
                    for member in range(31):
                        suffix = f"_member{member:02d}" if member else ""
                        self.assertTrue(any(t is not None for t in hourly["temperature_850hPa"+suffix]))
                if kind == "history":
                    self.assertTrue(all(t is None for t in hourly["temperature_850hPa"]))

    def test_offline_miss_preserves_date(self):
        with self.assertRaises(FileNotFoundError):
            get_history(43.193, 76.8, "2000-01-01", offline=True)

    @patch("model.weather.datetime")
    def test_expired_weather_suppresses_model_alert(self, clock):
        from data.weather import request_weather
        def expired(*args):
            return dict(request_weather(*args, offline=True), cache_status="expired")
        clock.now.return_value.date.return_value = self.night
        with patch("model.weather.request_weather", side_effect=expired), patch("model.weather.alert_eligible", return_value=True):
            card = forecast_card("Bostandyk", district_points()["Bostandyk"], self.night+DAY, "stove")
        self.assertEqual(card["ensemble"]["complete"], 31)
        self.assertTrue(card["weather_expired"])
        self.assertFalse(card["should_alert"])
