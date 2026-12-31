#!/usr/bin/env python3
"""Keep VLE Issues in sync with v0.2 merges and open task-fix PRs.

Two idempotent rules:
1. Close linked non-`design-todo` Issues referenced with `Closes/Fixes/Resolves #N`
   in PRs merged into `v0.2` (GitHub only auto-closes on the default branch `main`).
2. Clear redundant assignees on open non-`design-todo` `task-fix` Issues that
   already have an open non-draft `task-fix` PR citing `Closes/Fixes/Resolves #N`,
   preventing duplicate reviewer assignment / double workload counting.

Usage:
  python3 .github/scripts/sync_v02_issues.py --dry-run
  python3 .github/scripts/sync_v02_issues.py
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.parse
import urllib.request

DEFAULT_REPO = "vision-last-exam/vision-last-exam"
CLOSING_REF_RE = re.compile(
    r"(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)[ \t]*:?[ \t]*#([1-9][0-9]*)", re.I
)


def _directives(text: str):
    """Yield explicit closing lines, not examples or quoted discussion."""
    fence = ""
    comment = False
    for line in text.splitlines():
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*", line):
                fence = ""
            continue
        if comment or "<!--" in line:
            comment = line.rfind("<!--") > line.rfind("-->") or (comment and "-->" not in line)
            continue
        marker = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if marker:
            fence = marker[1]
            continue
        # Deliberately require the whole line, optionally a Markdown list item.
        line = re.sub(r"^ {0,3}(?:[-*+]\s+)?", "", line).rstrip().removesuffix(".")
        parts = re.split(r"\s*(?:[,;]|\band\b)\s*", line, flags=re.I)
        matches = [CLOSING_REF_RE.fullmatch(part) for part in parts]
        if all(matches):
            yield from (int(m[1]) for m in matches)


def extract_closing_issue_numbers(title: str, body: str, *, pr_number: int | None = None) -> list[int]:
    """Allow standalone directives and an explicit parenthesized title suffix."""
    nums = set(_directives(body or "")) | set(_directives(title or ""))
    suffix = re.search(r"\(([^()\n]+)\)\s*$", title or "")
    if suffix and (title or "").lstrip().lower().startswith("[fix]"):
        nums.update(_directives(suffix[1]))
    if pr_number is not None:
        nums.discard(pr_number)
    return sorted(nums)


def label_names(item: dict) -> set[str]:
    return {
        (l["name"] if isinstance(l, dict) else str(l)).strip().lower()
        for l in (item.get("labels") or [])
    }


def is_task_fix_pr(pr: dict) -> bool:
    lbls = label_names(pr)
    title = (pr.get("title") or "").strip().lower()
    if "design-todo" in lbls or "infra" in lbls:
        return False
    return "task-fix" in lbls or title.startswith("[fix]") or title.startswith("fix(")


def plan_issue_actions(
    open_issues: list[dict],
    merged_v02_prs: list[dict],
    open_prs: list[dict],
) -> tuple[list[tuple[int, int]], list[tuple[int, list[str], int]]]:
    """Compute (to_close, to_unassign) plans purely from API snapshots.

    - to_close: list of (issue_number, merged_pr_number)
    - to_unassign: list of (issue_number, assignees_to_remove, open_pr_number)
    """
    issue_by_num: dict[int, dict] = {}
    for iss in open_issues:
        if "pull_request" in iss or iss.get("state", "open").lower() != "open":
            continue
        num = iss.get("number")
        if isinstance(num, int):
            issue_by_num[num] = iss

    # 1. Issues fixed by merged v0.2 PRs (never auto-close `design-todo`)
    close_map: dict[int, int] = {}
    for pr in sorted(merged_v02_prs, key=lambda p: p.get("number", 0)):
        if not pr.get("merged_at"):
            continue
        pr_num = pr.get("number")
        if not isinstance(pr_num, int):
            continue
        for iss_num in extract_closing_issue_numbers(
            pr.get("title") or "", pr.get("body") or "", pr_number=pr_num
        ):
            iss = issue_by_num.get(iss_num)
            if not iss or "design-todo" in label_names(iss):
                continue
            close_map.setdefault(iss_num, pr_num)

    # 2. Open non-design-todo task-fix Issues already tracked by an open task-fix PR
    unassign_map: dict[int, tuple[list[str], int]] = {}
    for pr in sorted(open_prs, key=lambda p: p.get("number", 0)):
        if pr.get("draft") or not is_task_fix_pr(pr):
            continue
        pr_num = pr.get("number")
        if not isinstance(pr_num, int):
            continue
        for iss_num in extract_closing_issue_numbers(
            pr.get("title") or "", pr.get("body") or "", pr_number=pr_num
        ):
            if iss_num in close_map:
                continue
            iss = issue_by_num.get(iss_num)
            if not iss:
                continue
            lbls = label_names(iss)
            if "design-todo" in lbls or "task-fix" not in lbls:
                continue
            assignees = [
                str(a.get("login") or "").strip()
                for a in (iss.get("assignees") or [])
                if a.get("login")
            ]
            if assignees and iss_num not in unassign_map:
                unassign_map[iss_num] = (assignees, pr_num)

    to_close = sorted(close_map.items())
    to_unassign = [(num, users, pr_num) for num, (users, pr_num) in sorted(unassign_map.items())]
    return to_close, to_unassign


def gh_request(
    url: str,
    token: str | None,
    *,
    method: str = "GET",
    payload: dict | None = None,
):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "vle-sync-v02-issues",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw) if raw.strip() else None


def fetch_paginated(url: str, token: str | None, *, max_pages: int = 10) -> list[dict]:
    out: list[dict] = []
    for page in range(1, max_pages + 1):
        sep = "&" if "?" in url else "?"
        batch = gh_request(f"{url}{sep}per_page=100&page={page}", token)
        if not isinstance(batch, list) or not batch:
            break
        out.extend(batch)
        if len(batch) < 100:
            break
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Sync open VLE issues with v0.2 merged PRs and open task-fix PRs.")
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", DEFAULT_REPO))
    ap.add_argument("--dry-run", action="store_true", help="Print planned actions without mutating GitHub")
    args = ap.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    base_api = f"https://api.github.com/repos/{args.repo}"

    open_issues = fetch_paginated(f"{base_api}/issues?state=open", token)
    merged_v02_prs = [
        pr
        for br in ("v0.2-candidates", "v0.2")
        for pr in fetch_paginated(f"{base_api}/pulls?state=closed&base={br}", token, max_pages=5)
        if pr.get("merged_at")
    ]
    open_prs = fetch_paginated(f"{base_api}/pulls?state=open", token)

    to_close, to_unassign = plan_issue_actions(open_issues, merged_v02_prs, open_prs)
    print(f"Planned actions: close={len(to_close)}, unassign={len(to_unassign)}")

    for iss_num, pr_num in to_close:
        print(f"[CLOSE] Issue #{iss_num} <- merged v0.2-candidates PR #{pr_num}")
        if not args.dry_run:
            gh_request(
                f"{base_api}/issues/{iss_num}/comments",
                token,
                method="POST",
                payload={
                    "body": (
                        f"Fixed on branch `v0.2-candidates` via #{pr_num}. Closing this issue automatically "
                        "(GitHub only auto-closes linked issues when merging into default branch `main`)."
                    )
                },
            )
            gh_request(
                f"{base_api}/issues/{iss_num}",
                token,
                method="PATCH",
                payload={"state": "closed", "state_reason": "completed"},
            )

    for iss_num, assignees, pr_num in to_unassign:
        print(f"[UNASSIGN] Issue #{iss_num} remove {assignees} (covered by open PR #{pr_num})")
        if not args.dry_run:
            gh_request(
                f"{base_api}/issues/{iss_num}/assignees",
                token,
                method="DELETE",
                payload={"assignees": assignees},
            )

    return 0


if __name__ == "__main__":
    sys.exit(main())
