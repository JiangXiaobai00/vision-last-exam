# Optional release audit

Freeze the task and run rosters before measuring. Publish an anonymous cell for each task and run, including failed attempts. Each run denotes one predeclared trial. Keep development runs and early stopping separate. This report leaves the official binary scoring policy unchanged.

Run `python3 scripts/release_report.py current.json --previous previous.json`. Omit the second argument for a single release. A minimal illustrative file follows.

```json
{
  "revision": "example-release",
  "tasks": {
    "task-a": {"input_id": "i1", "grader_id": "g1", "domain": "example"}
  },
  "runs": {
    "trial-01": {"model": "example-build/high", "agent": "agent-build", "tools": "offline Python",
                 "timeout_sec": 5400, "timer_start": "agent start"}
  },
  "results": [
    {"task": "task-a", "run": "trial-01", "exit": "submitted", "answer_id": "saved-01", "reward": 1}
  ]
}
```

- Record the **effective** time limit after runner overrides. Separate runs if settings change. Give each saved answer an opaque stable identifier. Never publish answer contents, secrets or private logs.
- Use immutable IDs for all effective inputs (prompt, assets, environment) and all grading artifacts (GT, tests, dependencies). Change the ID whenever any component changes. The reporter checks agreement of supplied IDs. It cannot verify their provenance.
- Use `submitted` for graded submissions, `timeout`, `invalid` or `error` for other outcomes. Non-submissions score zero. Counts include every cell. Inspect exit reasons before interpreting difficulty. The no-pass list is computed across runs and includes tasks affected by timeouts. Domain means are descriptive only.
- Keep old results. For a grading-only change, regrade saved predictions offline in the normal isolated verifier before comparison. Only matching answer IDs, input IDs, run IDs and settings can be paired. Publish both directions of score changes. Changed inputs require fresh runs. Use the unchanged subset alongside overall results and disclose its selection bias.

Run `python3 scripts/test_release_report.py` for synthetic checks. This command does not execute any submitted code.
