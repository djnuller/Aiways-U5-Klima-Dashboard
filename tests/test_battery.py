import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components/u5_climate"))
from battery import DEFAULTS, next_level, recipients


class Battery(unittest.TestCase):
    def test_select(self):
        self.assertEqual(recipients({}), ["off"])
        self.assertEqual(recipients({"notify":{"mobile_app_demo":{}, "group":{}}}), ["off","mobile_app_demo"])

    def test_sequence(self):
        level = "normal"
        alerts = []
        for v in [12.5, "12,49", 12.22, "unknown",12.2,12.19,12,12.3,12.6,12.61,13]:
            result = next_level(v, level, DEFAULTS)
            if result:
                level = result[0]
                alerts.append(level)
        self.assertEqual(alerts, ["warning", "critical", "normal"])

    def test_restored(self):
        self.assertIsNone(next_level("12.1","critical",DEFAULTS))
        self.assertIsNone(next_level("unavailable","critical",DEFAULTS))
        self.assertEqual(next_level("12.51","normal",dict(DEFAULTS,warning=12.55))[0],"warning")
