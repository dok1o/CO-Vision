import unittest
from .audit_incidents import audit


class HandoffTests(unittest.TestCase):
    def test_morning_boundary_and_unknown_time(self):
        def row(stamp):
            return dict(id=stamp, night_start='2023-02-20', report_time_local=stamp, source='https://example.org')
        result = audit([row('2023-02-21T08:00'), row('2023-02-21T08:01'), row('')])
        self.assertEqual(result['timestamp_candidates'], 1)
        self.assertEqual(result['outside_window'], 1)
        self.assertEqual(result['time_unverified'], 1)

    def test_backtest_rejects_report_after_eight(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from .backtest import read_cases
        with TemporaryDirectory() as temp:
            p = Path(temp) / 'cases.csv'
            p.write_text('id,place,lat,lon,night_start,device,source,report_time_local\n'
                         'day,X,50,80,2023-02-20,stove,https://example.org,2023-02-21T08:50\n')
            cases, rejected = read_cases(p)
            self.assertEqual(cases, [])
            self.assertIn('outside assigned night', rejected[0]['reason'])
