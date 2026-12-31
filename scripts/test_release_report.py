import copy
import unittest

from release_report import compare, summary


def fixture():
    return {
        "revision": "one",
        "tasks": {task: {"input_id": "assets", "grader_id": "g1", "domain": task} for task in "abc"},
        "runs": {name: {"model": name, "agent": "agent1", "tools": "offline",
                        "timeout_sec": 5400, "timer_start": "agent start"} for name in "xy"},
        "results": [{"task": t, "run": r, "exit": "timeout" if t == "c" else "submitted",
                     "answer_id": "a1", "reward": int(t + r in {"ax", "by"})}
                    for t in "abc" for r in "xy"],
    }


class ReleaseTests(unittest.TestCase):
    def test_union_is_not_the_best_single_run(self):
        result = summary(fixture())
        self.assertEqual(result["no_recorded_pass"], ["c"])
        self.assertEqual(result["runs"]["x"]["passed"], 1)
        self.assertEqual(result["runs"]["x"]["exits"]["timeout"], 1)
        self.assertAlmostEqual(result["runs"]["x"]["domain_macro"], 1 / 3)

    def test_refuse_missing_duplicate_or_invalid_cells(self):
        for mutate in [lambda x: x.pop(), lambda x: x.append(x[0]), lambda x: x[1].update(reward=True),
                       lambda x: x[-1].update(reward=1), lambda x: x[0].update(task="absent"),
                       lambda x: x[0].update(reward=.5), lambda x: x[0].pop("answer_id")]:
            data = fixture()
            mutate(data["results"])
            with self.assertRaises(ValueError):
                summary(data)

    def test_only_matching_answers_inputs_and_settings_can_flip(self):
        old = fixture()
        new = copy.deepcopy(old)
        new["revision"] = "two"
        new["tasks"]["a"]["grader_id"] = "g2"
        new["tasks"]["b"]["input_id"] = "different"
        new["results"][0]["reward"] = 0
        new["results"][1]["reward"] = 1
        result = compare(old, new)
        self.assertEqual((result["zero_to_one"], result["one_to_zero"]), (1, 1))
        self.assertEqual(result["input_changed"], ["b"])
        self.assertEqual(result["unchanged"], ["c"])
        new["runs"]["x"]["timeout_sec"] = 7200
        new["results"][1]["answer_id"] = "fresh"
        result = compare(old, new)
        self.assertEqual(result["regraded"], [])
        self.assertEqual(len(result["unpaired"]), 2)


if __name__ == "__main__":
    unittest.main()
