import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from review_audit import draw, main, summarize


def roster():
    return [{"pr": n, "commit": f"{n:040x}", "tier": "Reject", "auto_closed": n < 9} for n in range(1, 11)]


class AuditTests(unittest.TestCase):
    def test_draw_is_order_independent_and_includes_closed_cases(self):
        sample = draw(roster(), 3, 8)
        self.assertEqual(sample, draw(roster()[::-1], 3, 8))
        self.assertEqual(sum(row["auto_closed"] for row in sample.values()), 3)
        self.assertEqual(len(sample), 5)
        with self.assertRaises(ValueError):
            draw(roster() * 2, 3, 8)

    def test_form_does_not_reveal_condition(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "draw"
            src = Path(root) / "roster.json"
            src.write_text(json.dumps(roster()))
            with patch.object(sys, "argv", ["audit", "draw", str(src), str(path), "--per-group", "1", "--seed", "3"]):
                main()
            form = json.loads((path / "form.json").read_text())
            self.assertEqual(len(form), 2)
            self.assertEqual(set(form[0]), {"case", "reader", "vote", "reason"})
            self.assertNotIn("Reject", str(form))

    def test_missing_reads_distinct_readers_and_disagreement(self):
        key = draw(roster()[:5], 5, 10)
        votes = [{"case": case, "reader": name, "vote": vote, "reason": "checked the supplied evidence"}
                 for case, pair in zip(key, [("accept", "accept"), ("revise", "reject"),
                                             ("uncertain", "reject"), ("reject",), ()])
                 for name, vote in zip("ab", pair)]
        result = summarize(key, votes)["Reject / auto-closed"]
        self.assertEqual([result[k] for k in ("population", "sampled", "paired", "missing",
                                               "disagree", "uncertain", "both_accept")], [5, 5, 3, 2, 1, 1, 1])
        for extra in [votes[0], dict(votes[0], case="unknown"), dict(votes[0], reason=""),
                      dict(votes[0], reader="third")]:
            with self.assertRaises(ValueError):
                summarize(key, votes + [extra])


if __name__ == "__main__":
    unittest.main()
