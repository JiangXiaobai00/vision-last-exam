#!/usr/bin/env python3
"""Summarize a complete binary leaderboard and audit changes to saved answers."""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

SETTINGS = ("model", "agent", "tools", "timeout_sec", "timer_start")
EXIT = {"submitted", "timeout", "invalid", "error"}


def required(obj, key):
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Missing or blank {key}")
    return value


def index(report):
    """A release fixes both rosters in advance. Never infer them from observed successes."""
    required(report, "revision")
    tasks, runs = report["tasks"], report["runs"]
    if not isinstance(tasks, dict) or not isinstance(runs, dict) or not tasks or not runs:
        raise ValueError("Empty or malformed task or run roster")
    for task in tasks.values():
        for field in ("input_id", "grader_id", "domain"):
            required(task, field)
    for run in runs.values():
        for field in SETTINGS:
            if field != "timeout_sec":
                required(run, field)
        if type(run["timeout_sec"]) is not int or run["timeout_sec"] <= 0:
            raise ValueError("Expected a positive integer timeout_sec")
    rows = {}
    for row in report["results"]:
        key = (row["task"], row["run"])
        if key in rows or key[0] not in tasks or key[1] not in runs:
            raise ValueError(f"Duplicate or unknown result {key}")
        score = row["reward"]
        if type(score) not in (float, int) or score not in (0, 1) or row["exit"] not in EXIT:
            raise ValueError(f"Invalid outcome {key}")
        if row["exit"] != "submitted" and score:
            raise ValueError(f"Non-submission scored as a pass {key}")
        if row["exit"] == "submitted":
            required(row, "answer_id")
        rows[key] = row
    if len(rows) != len(tasks) * len(runs):
        raise ValueError("Incomplete matrix. Record timeouts and execution errors explicitly")
    return rows


def summary(report):
    rows = index(report)
    tasks = report["tasks"]
    solved = set()
    scores = {}
    for name, run in report["runs"].items():
        by_domain = defaultdict(lambda: [0, 0])
        exits = Counter()
        for task, meta in tasks.items():
            result = rows[task, name]
            hits = int(result["reward"])
            if hits:
                solved.add(task)
            exits[result["exit"]] += 1
            cell = by_domain[meta["domain"]]
            cell[0] += hits
            cell[1] += 1
        scores[name] = {
            "settings": {k: run[k] for k in SETTINGS},
            "passed": sum(cell[0] for cell in by_domain.values()),
            "total": len(tasks), "exits": dict(exits), "domain_passed_total": dict(by_domain),
            "domain_macro": sum(h / n for h, n in by_domain.values()) / len(by_domain),
        }
    return {"revision": report["revision"], "tasks": len(tasks), "runs": scores,
            "no_recorded_pass": sorted(tasks.keys() - solved)}


def compare(old, new):
    before, after = index(old), index(new)
    a, b = old["tasks"], new["tasks"]
    out = {"previous": old["revision"], "current": new["revision"],
           "added": sorted(b.keys() - a.keys()), "removed": sorted(a.keys() - b.keys()),
           "input_changed": [], "grader_changed": [], "unchanged": [],
           "regraded": [], "unpaired": []}
    same_runs = old["runs"].keys() & new["runs"].keys()
    for task in sorted(a.keys() & b.keys()):
        if a[task]["input_id"] != b[task]["input_id"]:
            out["input_changed"].append(task)
            continue
        if a[task]["grader_id"] == b[task]["grader_id"]:
            out["unchanged"].append(task)
            continue
        out["grader_changed"].append(task)
        for run in sorted(old["runs"].keys() | new["runs"].keys()):
            if run in same_runs and all(old["runs"][run][k] == new["runs"][run][k] for k in SETTINGS):
                x, y = before[task, run], after[task, run]
                if x["exit"] == y["exit"] == "submitted" and x["answer_id"] == y["answer_id"]:
                    out["regraded"].append({"task": task, "run": run, "old": x["reward"], "new": y["reward"]})
                    continue
            out["unpaired"].append({"task": task, "run": run})
    out["zero_to_one"] = sum(r["old"] < r["new"] for r in out["regraded"])
    out["one_to_zero"] = sum(r["old"] > r["new"] for r in out["regraded"])
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("current", type=Path)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    try:
        report = json.loads(args.current.read_text(encoding="utf-8"))
        output = summary(report)
        if args.previous:
            output["comparison"] = compare(json.loads(args.previous.read_text(encoding="utf-8")), report)
    except (ValueError, TypeError, KeyError, OSError, AttributeError) as exc:
        parser.error(str(exc))
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
