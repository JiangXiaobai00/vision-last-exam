#!/usr/bin/env python3
"""Unit tests for scripts/check_verifier_robustness.py."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_verifier_robustness as cvr  # noqa: E402


def _make_task(
    base: Path,
    *,
    reject_dup: bool = True,
    reject_nan: bool = True,
    crash_malformed: bool = False,
    oracle_json: str = '{"value": 42, "nested": {"k": 7}, "label": "ok"}\n',
    write_answer: bool = True,
    sleep_oracle: float = 0.0,
) -> Path:
    (base / "solution").mkdir(parents=True)
    (base / "tests").mkdir(parents=True)

    sleep_line = f"sleep {sleep_oracle}\n" if sleep_oracle > 0 else ""
    if write_answer:
        solve_body = (
            '#!/usr/bin/env bash\nset -euo pipefail\n'
            f'{sleep_line}'
            'cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json" <<\'EOF\'\n'
            f'{oracle_json}'
            'EOF\n'
        )
    else:
        solve_body = f'#!/usr/bin/env bash\nset -euo pipefail\n{sleep_line}echo "custom" > "${{VLE_WORKSPACE_DIR:-/workspace}}/result.txt"\n'
    (base / "solution" / "solve.sh").write_text(solve_body, encoding="utf-8")

    dup_hook = (
        'def _hook(pairs):\n'
        '    seen = set()\n'
        '    out = {}\n'
        '    for k, v in pairs:\n'
        '        if k.strip() in seen: raise ValueError("dup")\n'
        '        seen.add(k.strip())\n'
        '        out[k] = v\n'
        '    return out\n'
        if reject_dup else
        'def _hook(pairs): return dict(pairs)\n'
    )
    nan_arg = ', parse_constant=lambda c: (_ for _ in ()).throw(ValueError(c))' if reject_nan else ''
    eval_code = (
        'import json, math, os\n'
        'from pathlib import Path\n'
        f'{dup_hook}'
        'ws = Path(os.environ.get("VLE_WORKSPACE_DIR", "/workspace"))\n'
        'ld = Path(os.environ.get("VLE_LOG_DIR", "/logs/verifier"))\n'
        'ld.mkdir(parents=True, exist_ok=True)\n'
        'raw = (ws / "answer.json").read_text(encoding="utf-8")\n'
    )
    if crash_malformed:
        eval_code += f'data = json.loads(raw, object_pairs_hook=_hook{nan_arg})\n'
    else:
        eval_code += (
            'try:\n'
            f'    data = json.loads(raw, object_pairs_hook=_hook{nan_arg})\n'
            'except Exception:\n'
            '    (ld / "reward.txt").write_text("0\\n")\n'
            '    raise SystemExit(0)\n'
        )
    eval_code += (
        'ok = isinstance(data, dict) and data.get("value") == 42 and data.get("label") == "ok" '
        'and isinstance(data.get("nested"), dict) and data["nested"].get("k") == 7\n'
        '(ld / "reward.txt").write_text("1\\n" if ok else "0\\n")\n'
    )
    (base / "tests" / "evaluate.py").write_text(eval_code, encoding="utf-8")
    (base / "tests" / "test.sh").write_text(
        f'#!/usr/bin/env bash\nset -euo pipefail\n"{sys.executable}" "$(dirname "$0")/evaluate.py"\n',
        encoding="utf-8",
    )
    return base


class VerifierRobustnessTests(unittest.TestCase):
    def test_declared_fields_reject_defaults_and_numeric_strings(self):
        with tempfile.TemporaryDirectory() as d:
            root = _make_task(Path(d))
            contract = root / "tests" / "required_fields.json"
            contract.write_text('{"value":"integer","label":"string","nested":"object"}')
            grader = root / "tests" / "evaluate.py"
            source = grader.read_text()

            def run():
                return cvr.run_robustness_checks_detailed(root, root / "ws", root / "logs")

            self.assertEqual(run(), ("passed", []))
            for expr, case in [("data.get('value', 42)", "missing_field"),
                               ("str(data.get('value'))", "wrong_field_type")]:
                modified = source.replace('data.get("value")', expr)
                if expr.startswith("str"):
                    modified = modified.replace("== 42", "== '42'")
                grader.write_text(modified)
                status, failures = run()
                self.assertEqual(status, "failed")
                self.assertEqual(len(failures), 1)
                self.assertIn(case, failures[0])
            contract.unlink()
            self.assertEqual(run(), ("passed", []))  # No implicit type policy.

    def test_field_contract_matches_types_and_bounds_probe_count(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "tests").mkdir()
            field = root / "tests" / "required_fields.json"
            for bad in ({}, {"n": "integer"}, {"n": "number"}, {"n": []},
                        {"absent": "string"}, {str(i): "string" for i in range(9)}):
                field.write_text(json.dumps(bad))
                with self.assertRaises(ValueError):
                    cvr.field_probes(root, {"n": True})
            field.write_text('{"n":"integer"}')
            original = {"n": 2, "label": "optional"}
            probes, advisory = cvr.field_probes(root, original)
            self.assertFalse(advisory)
            self.assertEqual([json.loads(x) for _, x in probes],
                             [{"label": "optional"}, {"label": "optional", "n": "2"}])
            self.assertEqual(original["n"], 2)

    def test_payload_builders_cover_dup_nested_dup_and_constants(self):
        obj = {"a": 1.5, "nested": {"x": 2}, "b": "s"}
        dup = cvr.build_duplicate_key_payload(obj)
        self.assertIsNotNone(dup)
        assert dup is not None
        self.assertIn('"a": null, "a": 1.5', dup)
        self.assertEqual(json.loads(dup), obj)

        ndup = cvr.build_nested_duplicate_key_payload(obj)
        self.assertIsNotNone(ndup)
        assert ndup is not None
        self.assertIn('"x": null, "x": 2', ndup)
        self.assertEqual(json.loads(ndup), obj)

        for const in ("NaN", "Infinity", "-Infinity"):
            p = cvr.build_constant_payload(obj, const)
            self.assertIsNotNone(p)
            assert p is not None
            self.assertIn(f'"a": {const}', p)

    def test_hardened_verifier_passes_all_probes_and_preserves_caller_logs(self):
        with tempfile.TemporaryDirectory() as td:
            root = _make_task(Path(td) / "task", reject_dup=True, reject_nan=True)
            ws, ld = Path(td) / "ws", Path(td) / "logs"
            ws.mkdir()
            ld.mkdir()
            sentinel = ld / "unrelated_caller_file.txt"
            sentinel.write_text("do not delete\n", encoding="utf-8")

            # Also verify relative task_root works with cwd=workspace.
            old_cwd = Path.cwd()
            try:
                os.chdir(td)
                status, failures = cvr.run_robustness_checks_detailed(Path("task"), Path("ws"), Path("logs"))
            finally:
                os.chdir(old_cwd)
            self.assertEqual(status, "passed")
            self.assertEqual(failures, [])
            self.assertTrue(sentinel.is_file())
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "do not delete\n")

    def test_duplicate_and_nested_duplicate_key_probes(self):
        with tempfile.TemporaryDirectory() as td:
            root = _make_task(Path(td) / "task", reject_dup=False, reject_nan=True)
            ws, ld = Path(td) / "ws", Path(td) / "logs"
            ws.mkdir()
            failures = cvr.run_robustness_checks(root, ws, ld, strict_duplicate_keys=True)
            self.assertTrue(any("[duplicate_json_key]" in f for f in failures), failures)
            self.assertTrue(any("[nested_duplicate_json_key]" in f for f in failures), failures)
            # Legacy v0.1 non-strict mode skips duplicate-key probes cleanly.
            failures_legacy = cvr.run_robustness_checks(root, ws, ld, strict_duplicate_keys=False)
            self.assertEqual(failures_legacy, [])

    def test_malformed_json_crash_is_caught_and_workspace_restored(self):
        with tempfile.TemporaryDirectory() as td:
            root = _make_task(Path(td) / "task", crash_malformed=True)
            ws, ld = Path(td) / "ws", Path(td) / "logs"
            ws.mkdir()
            orig_ans = ws / "answer.json"
            orig_ans.write_text('{"original": true}\n', encoding="utf-8")

            failures = cvr.run_robustness_checks(root, ws, ld)
            self.assertTrue(any("[malformed_json]" in f for f in failures), failures)
            self.assertEqual(orig_ans.read_text(encoding="utf-8"), '{"original": true}\n')

    def test_nan_and_infinity_accepting_verifier_fails_probes(self):
        with tempfile.TemporaryDirectory() as td:
            root = _make_task(Path(td) / "task", reject_dup=True, reject_nan=False)
            ws, ld = Path(td) / "ws", Path(td) / "logs"
            ws.mkdir()
            ev = (root / "tests" / "evaluate.py").read_text(encoding="utf-8")
            ev = ev.replace('data.get("value") == 42', 'isinstance(data.get("value"), (int, float))')
            (root / "tests" / "evaluate.py").write_text(ev, encoding="utf-8")
            failures = cvr.run_robustness_checks(root, ws, ld, strict_nan=True)
            self.assertTrue(any("[nan_constant]" in f for f in failures), failures)
            self.assertTrue(any("[inf_constant]" in f for f in failures), failures)
            self.assertTrue(any("[neg_inf_constant]" in f for f in failures), failures)

    def test_extreme_value_payloads_are_valid_json(self):
        obj = {"a": 1.5, "ok": True, "b": "s"}
        surrogate = cvr.build_extreme_value_payload(obj, "surrogate")
        assert surrogate is not None
        surrogate.encode("utf-8")  # escaped in the file, unpaired only after parsing
        self.assertEqual(json.loads(surrogate)["b"], "\ud800")
        huge = cvr.build_extreme_value_payload(obj, "huge_int")
        assert huge is not None
        with self.assertRaises(OverflowError):
            float(json.loads(huge)["a"])
        self.assertIsNone(cvr.build_extreme_value_payload({"a": 1}, "surrogate"))
        self.assertIsNone(cvr.build_extreme_value_payload({"b": "s"}, "huge_int"))

    def test_extreme_value_crashes_are_caught_unless_disabled(self):
        cases = {
            "unpaired_surrogate": '(ld / "report.json").write_text(str(data.get("label")), encoding="utf-8")\n',
            "huge_integer": 'float(data.get("value", 0) if isinstance(data, dict) else 0)\n',
        }
        for probe, line in cases.items():
            with self.subTest(probe=probe), tempfile.TemporaryDirectory() as td:
                root = _make_task(Path(td) / "task")
                ws, ld = Path(td) / "ws", Path(td) / "logs"
                ev = root / "tests" / "evaluate.py"
                guard = "if isinstance(data, dict):\n    "
                ev.write_text(ev.read_text(encoding="utf-8").replace("ok = ", guard + line + "ok = ", 1), encoding="utf-8")
                failures = cvr.run_robustness_checks(root, ws, ld)
                self.assertEqual(len(failures), 1, failures)
                self.assertIn(f"[{probe}]", failures[0])
                self.assertEqual(cvr.run_robustness_checks(root, ws, ld, strict_extreme_values=False), [])

    def test_extreme_value_in_ungraded_field_may_score_one(self):
        with tempfile.TemporaryDirectory() as td:
            root = _make_task(
                Path(td) / "task",
                oracle_json='{"note": "free text", "value": 42, "nested": {"k": 7}, "label": "ok"}\n',
            )
            self.assertEqual(cvr.run_robustness_checks(root, Path(td) / "ws", Path(td) / "logs"), [])

    def test_empty_answer_file_crash_is_caught(self):
        with tempfile.TemporaryDirectory() as td:
            root = _make_task(Path(td) / "task")
            ev = root / "tests" / "evaluate.py"
            ev.write_text(
                ev.read_text(encoding="utf-8").replace("try:\n", "assert raw, 'empty'\ntry:\n", 1), encoding="utf-8"
            )
            failures = cvr.run_robustness_checks(root, Path(td) / "ws", Path(td) / "logs")
            self.assertEqual(len(failures), 1, failures)
            self.assertIn("[empty_file]", failures[0])

    def test_skipped_exit_code_for_non_json_or_missing_answer(self):
        with tempfile.TemporaryDirectory() as td:
            root = _make_task(Path(td) / "task", write_answer=False)
            ws, ld = Path(td) / "ws", Path(td) / "logs"
            ws.mkdir()
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "check_verifier_robustness.py"),
                    "--task-root",
                    str(root),
                    "--workspace",
                    str(ws),
                    "--log-dir",
                    str(ld),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, cvr.EXIT_SKIPPED)
            self.assertIn("SKIP", proc.stdout)

    def test_missing_oracle_output_ignores_a_previous_submission(self):
        with tempfile.TemporaryDirectory() as td:
            root = _make_task(Path(td) / "task", write_answer=False)
            ws = Path(td) / "ws"
            ws.mkdir()
            answer = ws / "answer.json"
            for data in (b'{"value":42,"nested":{"k":7},"label":"ok"}', b'{}', b''):
                with self.subTest(previous=data):
                    answer.write_bytes(data)
                    before = answer.stat()
                    result = cvr.run_robustness_checks_detailed(root, ws, Path(td) / "logs")
                    self.assertEqual(result, ("skipped", []))
                    self.assertEqual(answer.read_bytes(), data)
                    self.assertEqual(answer.stat().st_ino, before.st_ino)
                    self.assertEqual(list(ws.glob(".vle-original-*")), [])

    def test_original_answer_link_is_restored_without_modifying_its_target(self):
        with tempfile.TemporaryDirectory() as td:
            root = _make_task(Path(td) / "task")
            ws = Path(td) / "ws"
            ws.mkdir()
            original = Path(td) / "saved.json"
            original.write_bytes(b"original")
            answer = ws / "answer.json"
            answer.symlink_to(original)
            result = cvr.run_robustness_checks_detailed(root, ws, Path(td) / "logs")
            self.assertEqual(result, ("passed", []))
            self.assertTrue(answer.is_symlink())
            self.assertEqual(original.read_bytes(), b"original")

    def test_oracle_link_is_not_a_probe_target(self):
        with tempfile.TemporaryDirectory() as td:
            root = _make_task(Path(td) / "task")
            ws = Path(td) / "ws"
            ws.mkdir()
            (ws / "other.json").write_bytes(b'{}')
            (root / "solution" / "solve.sh").write_text(
                'ln -s other.json answer.json\n', encoding="utf-8"
            )
            status, failures = cvr.run_robustness_checks_detailed(root, ws, Path(td) / "logs")
            self.assertEqual(status, "failed")
            self.assertIn("symlink", failures[0])
            self.assertFalse((ws / "answer.json").is_symlink())
            self.assertEqual((ws / "other.json").read_bytes(), b'{}')

    def test_oracle_timeout_and_task_toml_timeout_parsing(self):
        with tempfile.TemporaryDirectory() as td:
            root = _make_task(Path(td) / "task", sleep_oracle=2.0)
            (root / "task.toml").write_text("[verifier]\ntimeout_sec = 300\n[agent]\ntimeout_sec = 400\n", encoding="utf-8")
            self.assertEqual(cvr._load_task_timeouts(root), (300, 400))

            ws, ld = Path(td) / "ws", Path(td) / "logs"
            ws.mkdir()
            answer = ws / "answer.json"
            answer.write_bytes(b"original")
            status, failures = cvr.run_robustness_checks_detailed(root, ws, ld, oracle_timeout=1)
            self.assertEqual(answer.read_bytes(), b"original")
            self.assertEqual(status, "failed")
            self.assertTrue(any("timed out" in f for f in failures), failures)


if __name__ == "__main__":
    unittest.main()
