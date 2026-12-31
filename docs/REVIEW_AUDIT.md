# Optional independent review audit

**Goal.** Estimate where pre-screening and independent judgment diverge, including auto-closed submissions that never reach human review. This offline tool makes no requests to GitHub and never changes a disposition.

1. Freeze the eligible population, rubric version, date window, sample size, seed and rule for selecting a single revision per PR before reading audit outcomes. Retain incomplete records and duplicate or conflicting machine decisions in a separate exception log with counts. Never silently pick the most favorable tier.
2. Prepare a JSON array of records like `{"pr":42,"commit":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","tier":"Reject","auto_closed":true}`. Use a confirmed automation action for `auto_closed`. A closed state on its own does not establish who closed the PR. Sample all four machine tiers, including cases with no later formal review.
3. Run `python3 scripts/review_audit.py draw roster.json audit-run --per-group 10 --seed 17`. The destination must be new. Keep `private-key.json` and the source roster with the coordinator. Give two independent readers separate copies of `form.json` and manually redacted, offline case packets. Remove handles, review comments, prior decisions and links that reveal the outcome. Check the packets manually for residual clues. The tool blinds the form only.
4. Use readers who were not authors or prior reviewers. Record a pseudonymous reader ID, one of `accept`, `revise`, `reject`, `uncertain`, and a concrete reason. No discussion before both reads are locked. Combine the two arrays into reviews.json. Run `python3 scripts/review_audit.py summarize audit-run/private-key.json reviews.json`.
5. Report counts separately by tier and closure. Include missing reads and uncertainty. Equal sample sizes across unequal groups do not give a representative pooled rate. Investigate discordant observations and agreed reversals using the original evidence. Two votes alone do not establish ground truth. Record any adjudication separately.

## Reader worksheet

- **Truth and observability.** First list the supplied input, expected output, units and equivalences. Locate the decisive frames or regions before looking at the author's derivation. Then check the independent reference and its chain of custody. A failed model inference alone is insufficient to overturn an expert annotation.
- **Alternatives.** Name a concrete competing interpretation and the observation that rules it out. If the difference is below measurement uncertainty, check whether the verifier accepts both. Separate an ambiguous prompt from a wrong reference.
- **Difficulty.** Record experience, permitted tools, time and any observed human result. Use “unmeasured” for absent human trials. Record development attempts and any stopping rule separately from the fixed-budget evaluation of a frozen submission.
- **Scoring.** Record per-component errors and their dependence, including format errors, in the reason. Keep the binary score unchanged. Avoid treating many independent small error opportunities as evidence of a single difficult inference.

Use `python3 scripts/test_review_audit.py` to exercise the sampler and paired counts on invented cases.
