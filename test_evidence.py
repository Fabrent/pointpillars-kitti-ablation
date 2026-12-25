"""Verify the comparison shown in the viewer without running a detector."""

import csv
import unittest
from audit import ROOT, results


class Evidence(unittest.TestCase):
    def setUp(self):
        with (ROOT / "data/appendix.csv").open() as source:
            self.logged = {
                r["category"]: float(r["moderate"])
                for r in csv.DictReader(source)
                if r["metric"] == "3d"
            }
        self.table = {
            r["category"]: r
            for r in results()
            if (r["table"], r["metric"], r["difficulty"]) == ("11", "3d", "Moderate")
        }

    def test_time_change(self):
        r = self.table["Overall"]
        change = 100 * (float(r["experiment_ms"]) / float(r["baseline_ms"]) - 1)
        self.assertEqual(round(change, 2), -13.74)

    def test_two_sources_remain_distinct(self):
        self.assertEqual(self.logged["Cyclist"], 60.5718)
        self.assertEqual(float(self.table["Cyclist"]["experiment"]), 69.45)

    def test_class_effects(self):
        changes = {
            name: round(value - float(self.table[name]["baseline"]), 2)
            for name, value in self.logged.items()
        }
        self.assertEqual(
            changes,
            {"Pedestrian": 1.36, "Cyclist": 0.88, "Car": -0.46, "Overall": 0.60},
        )
