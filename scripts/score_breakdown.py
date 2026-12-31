"""Summarize saved boolean checks for one task version without running a verifier.

Example: python3 scripts/score_breakdown.py run1.json run2.json --groups groups.json
Each run contains {"reward": 0, "scores": {"a": false, "b": true}}.
Optional groups map every check ID to a unit, e.g. {"a": "line1", "b": "line1"}.
Define units from the task before inspecting results. An affected unit has at
least one failed check. Group counts do not establish independent causes.
Only compare runs with identical inputs and grading rules, even if IDs match.
"""

import argparse
import json
from pathlib import Path


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"invalid JSON constant {value}")


def load_object(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys,
                          parse_constant=reject_constant)
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object")
        return data
    except (OSError, ValueError, RecursionError) as error:
        raise ValueError(f"{path.name}: {error}") from error


def summarize(paths, group_path=None):
    if not paths:
        raise ValueError("at least one report is required")
    units = load_object(group_path) if group_path is not None else None
    ids = None
    runs = []
    for path in paths:
        data = load_object(path)
        reward = data.get("reward")
        scores = data.get("scores")
        if type(reward) not in (int, float) or reward not in (0, 1):
            raise ValueError(f"{path.name}: expected a numeric binary reward")
        if not isinstance(scores, dict) or not scores or any(
            not key.strip() or type(value) is not bool for key, value in scores.items()
        ):
            raise ValueError(f"{path.name}: expected nonempty boolean scores by check ID")
        if ids is None:
            ids = set(scores)
            if units is not None and (set(units) != ids or any(
                not isinstance(unit, str) or not unit.strip() for unit in units.values()
            )):
                raise ValueError("groups must map exactly the check IDs to nonblank strings")
        elif ids != set(scores):
            raise ValueError(f"{path.name}: check IDs differ across reports")

        failed = sorted(key for key, ok in scores.items() if not ok)
        run = {"reward": reward, "passed": len(ids) - len(failed), "failed_ids": failed}
        if units is not None:
            affected = sorted({units[key] for key in failed})
            run.update(affected_units=affected, affected_unit_count=len(affected))
        runs.append(run)

    result = {"checks_per_run": len(ids), "runs": runs}
    if units is not None:
        result["units_per_run"] = len(set(units.values()))
    if len(runs) > 1:
        result["failed_in_every_run"] = sorted(set.intersection(
            *(set(run["failed_ids"]) for run in runs)
        ))
    return result


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("reports", nargs="+", type=Path, help="saved reports in display order")
    parser.add_argument("--groups", type=Path, help="optional check-to-unit JSON map")
    args = parser.parse_args()
    try:
        result = summarize(args.reports, args.groups)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
