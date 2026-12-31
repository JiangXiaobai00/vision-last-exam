import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from score_breakdown import summarize


class BreakdownTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.run1 = self.save("r1", {"reward": 0, "scores": {"a": False, "b": False, "c": True}})

    def save(self, name, data):
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_repeated_checks_and_recurring_failure(self):
        groups = self.save("units", {"a": "p1", "b": "p1", "c": "p2"})
        run2 = self.save("r2", {"reward": 0, "scores": {"c": False, "b": False, "a": True}})
        report = summarize([self.run1, run2], groups)
        self.assertEqual(report["checks_per_run"], 3)
        self.assertEqual(report["units_per_run"], 2)
        self.assertEqual(report["runs"][0], {
            "reward": 0, "passed": 1, "failed_ids": ["a", "b"], "affected_units": ["p1"],
            "affected_unit_count": 1,
        })
        self.assertEqual(report["runs"][1]["affected_units"], ["p1", "p2"])
        self.assertEqual(report["failed_in_every_run"], ["b"])

    def test_reward_preserved(self):
        path = self.save("r", {"reward": 1.0, "scores": {"a": False, "b": True}})
        self.assertEqual(summarize([path]), {"checks_per_run": 2, "runs": [
            {"passed": 1, "reward": 1.0, "failed_ids": ["a"]}
        ]})

    def test_incompatible_runs(self):
        path = self.save("r", {"reward": 0, "scores": {"a": True, "b": False, "d": False}})
        with self.assertRaisesRegex(ValueError, "IDs differ"):
            summarize([self.run1, path])

    def test_bad_units(self):
        for units in ({}, {"a": "x", "b": "y", "c": "z", "d": "x"},
                      {"a": "x", "b": "y", "c": " "}, {"a": "x", "b": 2, "c": "z"}):
            with self.subTest(units=units), self.assertRaises(ValueError):
                summarize([self.run1], self.save("units", units))

    def test_all_passed(self):
        path = self.save("r", {"reward": 1, "scores": {"x": True}})
        report = summarize([path, path], self.save("units", {"x": "line"}))
        self.assertEqual(report["failed_in_every_run"], [])
        self.assertEqual(report["runs"][0]["affected_unit_count"], 0)

    def test_bad_report(self):
        with self.assertRaises(ValueError):
            summarize([])
        for scores in (None, [], {}, {"": False}, {"x": 0}, {"x": "false"}, {"x": {"y": True}}):
            with self.subTest(scores=scores), self.assertRaises(ValueError):
                summarize([self.save("r", {"reward": 0, "scores": scores})])
        for reward in (False, 0.5, float("nan"), "1", None):
            with self.subTest(reward=reward), self.assertRaises(ValueError):
                summarize([self.save("r", {"reward": reward, "scores": {"x": True}})])

    def test_duplicate_id(self):
        self.run1.write_text('{"reward":0,"scores":{"a":false,"a":true}}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate key"):
            summarize([self.run1])

    def test_cli(self):
        command = [sys.executable, str(Path(__file__).with_name("score_breakdown.py")), str(self.run1)]
        proc = subprocess.run(command, capture_output=True, check=True)
        self.assertEqual(json.loads(proc.stdout), summarize([self.run1]))
        self.run1.write_bytes(b"\xff")
        proc = subprocess.run(command, capture_output=True)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, b"")
        self.assertNotIn(b"Traceback", proc.stderr)


if __name__ == "__main__":
    unittest.main()
