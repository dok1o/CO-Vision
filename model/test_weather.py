import unittest
from datetime import date, timedelta
from unittest.mock import patch

from .index import ALMATY, epoch
from .weather import FIELDS, forecast_card


class ForecastContractTests(unittest.TestCase):
    def test_members_are_scored_independently_and_missing_data_suppresses_alert(self):
        today = date(2026, 12, 5)
        first = epoch(today - timedelta(days=4), 0, ALMATY)
        start = epoch(today, 0, ALMATY)
        end = epoch(today + timedelta(days=1), 9, ALMATY)
        times = list(range(first, end, 3600))
        def columns(risky):
            temps = [-18 if t < start else (3 if risky else -18) for t in times]
            return dict(zip(FIELDS, (temps, [v+(6 if risky else 0) for v in temps],
                        [99 if risky else 40]*len(times), [1]*len(times),
                        [20 if risky else 1]*len(times), [45 if risky else 0]*len(times))))
        def payload(hourly):
            return dict(data=dict(hourly=hourly),url="fixture",retrieved_utc="fixture")
        det = payload(dict(time=times, **columns(True)))
        members = {"time": times}
        for i in range(31):
            suffix = "" if i == 0 else f"_member{i:02d}"
            members.update({k+suffix: v for k,v in columns(i < 19).items()})
        with patch("model.weather.datetime") as clock, patch("model.weather.request_weather") as request:
            clock.now.return_value.date.return_value = today
            request.side_effect = [det,payload(members),det,payload(members)]
            card = forecast_card("District", (43,77), today, "stove")
            self.assertEqual(card["confidence"], 19/31)
            self.assertTrue(card["should_alert"])
            del members["wind_gusts_10m_member30"]
            incomplete = forecast_card("District", (43,77), today, "stove")
            self.assertEqual(incomplete["ensemble"]["complete"], 30)
            self.assertIsNone(incomplete["confidence"])
            self.assertFalse(incomplete["should_alert"])
