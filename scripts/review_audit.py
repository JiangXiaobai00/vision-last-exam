#!/usr/bin/env python3
"""Draw a reproducible, blinded review sample and account for missing second reads."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import random

TIERS = {"Strong Accept", "Borderline", "Needs Fix", "Reject"}
VOTES = {"accept", "revise", "reject", "uncertain"}


def draw(rows, per_group, seed):
    """Keep one frozen revision per PR. Oversample rare dispositions by design."""
    if per_group < 1 or not rows:
        raise ValueError("Specify a nonempty roster and a positive sample size")
    groups = defaultdict(list)
    seen = set()
    for row in rows:
        number, commit, tier, closed = (row[k] for k in ("pr", "commit", "tier", "auto_closed"))
        if type(number) is not int or number < 1 or number in seen:
            raise ValueError("Provide exactly one preselected revision per PR")
        if (tier not in TIERS or type(closed) is not bool or not isinstance(commit, str)
                or len(commit) != 40 or any(c not in "0123456789abcdef" for c in commit)):
            raise ValueError(f"Invalid metadata for PR {number}")
        seen.add(number)
        groups[tier, closed].append((number, commit))

    rng = random.Random(seed)
    chosen = []
    for tier, closed in sorted(groups):
        population = sorted(groups[tier, closed])
        for number, commit in rng.sample(population, min(per_group, len(population))):
            chosen.append({"pr": number, "commit": commit, "tier": tier, "auto_closed": closed,
                           "population": len(population)})
    rng.shuffle(chosen)
    return {f"case-{i:04d}": row for i, row in enumerate(chosen, 1)}


def summarize(key, reviews):
    by_case = defaultdict(dict)
    for row in reviews:
        case, reader, vote = (row[k] for k in ("case", "reader", "vote"))
        if (case not in key or vote not in VOTES or not isinstance(reader, str) or not reader.strip()
                or not isinstance(row.get("reason"), str) or not row["reason"].strip()):
            raise ValueError("Unknown case, missing reader or invalid decision or reason")
        slot = by_case[case]
        reader = reader.strip().casefold()
        if reader in slot or len(slot) >= 2:
            raise ValueError(f"Expected at most two distinct readers per case ({case})")
        slot[reader] = vote

    groups = {}
    for case, item in key.items():
        group = item["tier"] + (" / auto-closed" if item["auto_closed"] else " / other")
        counts = groups.setdefault(group, Counter(population=item["population"], sampled=0,
                                                  paired=0, missing=0, disagree=0, uncertain=0,
                                                  both_accept=0, both_reject=0, both_revise=0))
        counts["sampled"] += 1
        votes = list(by_case[case].values())
        if len(votes) < 2:
            counts["missing"] += 1
            continue
        counts["paired"] += 1
        if "uncertain" in votes:
            counts["uncertain"] += 1
        elif votes[0] != votes[1]:
            counts["disagree"] += 1
        else:
            counts["both_" + votes[0]] += 1
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    sample = commands.add_parser("draw")
    sample.add_argument("roster", type=Path)
    sample.add_argument("directory", type=Path)
    sample.add_argument("--per-group", type=int, required=True)
    sample.add_argument("--seed", type=int, required=True)
    summary = commands.add_parser("summarize")
    summary.add_argument("key", type=Path)
    summary.add_argument("reviews", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "draw":
            key = draw(json.loads(args.roster.read_text()), args.per_group, args.seed)
            args.directory.mkdir(mode=0o700)
            (args.directory / "private-key.json").write_text(json.dumps(key, indent=2))
            form = [{"case": case, "reader": "", "vote": "", "reason": ""} for case in key]
            (args.directory / "form.json").write_text(json.dumps(form, indent=2))
        else:
            counts = summarize(json.loads(args.key.read_text()), json.loads(args.reviews.read_text()))
            print(json.dumps(counts, indent=2, sort_keys=True))
    except (ValueError, TypeError, KeyError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
