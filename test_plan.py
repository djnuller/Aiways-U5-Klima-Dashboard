import sys
import unittest
from pathlib import Path
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components/u5_climate"))
from plan import DEFAULT, due, valid, payload


class Schedule(unittest.TestCase):
    def test_week(self):
        for day in range(7):
            t = datetime(2026, 12, 21 + day, tzinfo=ZoneInfo("Europe/Berlin"))
            p = [1, 22, 5, 1, 1] + DEFAULT[5:]
            p[5 + day] = "100:00"
            slot = t.strftime("%Y-%m-%d %H:%M")
            self.assertEqual(due(p, t - timedelta(seconds=30), None), slot)
            self.assertEqual(due(p, t, None), slot)
            self.assertIsNone(due(p, t, slot))
            self.assertIsNone(due(p, t + timedelta(days=1), None))
            p[5 + day] = "100:01"
            self.assertTrue(due(p, t + timedelta(minutes=1), slot))

    def test_parameters(self):
        self.assertTrue(valid(DEFAULT))
        for level in range(4):
            for mask in range(4):
                p = [1, 22, 5, level, mask, "107:00"] + DEFAULT[6:]
                if not level or not mask:
                    self.assertFalse(valid(p))
                    continue
                params = payload(p, "demo")
                self.assertEqual(params["seat_level"], level)
                self.assertEqual(params["seat_driver"], bool(mask & 1))
                self.assertEqual(params["seat_passenger"], bool(mask & 2))

    def test_invalid(self):
        for bad in (None, [], [1] + DEFAULT[1:], [1,22,5,1,1,"124:00"] + DEFAULT[6:]):
            self.assertFalse(valid(bad))
