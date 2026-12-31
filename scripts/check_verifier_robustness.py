#!/usr/bin/env python3
"""Deterministic $0 robustness smoke checks for Harbor task verifiers (tests/test.sh).

Runs inside the task's built Docker image (or locally with --workspace/--log-dir)
after `harbor --agent oracle` passes to catch the most common mechanical verifier
bugs before human review:
  1. Empty, malformed / truncated JSON -> must exit 0 and write reward=0 (never crash).
  2. Wrong JSON root type (`null` / opposite container) -> must exit 0 and reward=0.
  3. Non-standard JSON numeric constants (`NaN`, `Infinity`, `-Infinity`) -> must exit 0
     and write reward=0.
  4. Duplicate JSON object keys (top-level and, when present, nested object keys:
     `"k": null, "k": <valid>`) -> must exit 0 and write reward=0
     (enforced for new tasks via --strict-duplicate-keys).
  5. Valid JSON values that often crash graders: a string holding an unpaired surrogate
     (`"\\ud800"`, cannot be encoded as UTF-8 in report.json) and an integer too large for
     `float()` -> must exit 0 and write a 0/1 reward (enforced for new tasks via
     --strict-extreme-values).
  6. Missing and mistyped top-level fields. A tests/required_fields.json contract
     requires rejection. Otherwise sample fields and flag acceptance for review.

Exit codes:
  0: all applicable probes passed
  1: one or more probes failed (or oracle baseline failed / timed out)
  3: skipped (oracle did not produce a JSON /workspace/answer.json)
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

EXIT_OK = 0
EXIT_FAIL = 1
EXIT_SKIPPED = 3
KNOWN_LOG_OUTPUTS = ("reward.txt", "report.json", "judge.log")


def _read_reward(log_dir: Path) -> float | None:
    rf = log_dir / "reward.txt"
    if not rf.is_file():
        return None
    raw = rf.read_text(encoding="utf-8", errors="replace").strip()
    if not raw:
        return None
    try:
        return float(raw)
    except ValueError:
        return None


def _clear_known_verifier_outputs(log_dir: Path) -> None:
    """Remove only known verifier output files without deleting unrelated caller files."""
    log_dir.mkdir(parents=True, exist_ok=True)
    for name in KNOWN_LOG_OUTPUTS:
        p = log_dir / name
        if p.is_file() or p.is_symlink():
            p.unlink()


def _load_task_timeouts(
    task_root: Path,
    default_verifier: int = 45,
    default_oracle: int = 120,
) -> tuple[int, int]:
    """Derive verifier and oracle timeouts from task.toml when available."""
    verifier_t = default_verifier
    oracle_t = default_oracle
    toml_path = task_root / "task.toml"
    if toml_path.is_file():
        try:
            cfg = tomllib.loads(toml_path.read_text(encoding="utf-8"))
            v_raw = (cfg.get("verifier") or {}).get("timeout_sec")
            if isinstance(v_raw, (int, float)) and not isinstance(v_raw, bool) and v_raw > 0:
                verifier_t = max(default_verifier, min(int(v_raw), 600))
            a_raw = (cfg.get("agent") or {}).get("timeout_sec")
            if isinstance(a_raw, (int, float)) and not isinstance(a_raw, bool) and a_raw > 0:
                oracle_t = max(default_oracle, min(int(a_raw), 600))
        except Exception:
            pass
    return verifier_t, oracle_t


def _run_verifier(
    test_sh: Path,
    workspace: Path,
    log_dir: Path,
    timeout_sec: int = 45,
) -> tuple[int, float | None, str]:
    _clear_known_verifier_outputs(log_dir)
    env = dict(os.environ)
    env["VLE_WORKSPACE_DIR"] = str(workspace)
    env["VLE_LOG_DIR"] = str(log_dir)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    try:
        proc = subprocess.run(
            ["bash", str(test_sh)],
            cwd=str(workspace),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout_sec,
        )
    except subprocess.TimeoutExpired:
        return -1, None, f"timed out after {timeout_sec}s"
    rew = _read_reward(log_dir)
    out = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
    return proc.returncode, rew, out[-400:]


def _encode_dict_with_dup_first_key(obj: dict) -> str:
    items = list(obj.items())
    first_k, first_v = items[0]
    encoded_parts = [
        f"{json.dumps(first_k, ensure_ascii=False)}: null",
        f"{json.dumps(first_k, ensure_ascii=False)}: {json.dumps(first_v, ensure_ascii=False)}",
    ]
    for k, v in items[1:]:
        encoded_parts.append(f"{json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}")
    return "{" + ", ".join(encoded_parts) + "}"


def build_duplicate_key_payload(oracle_obj: dict) -> str | None:
    """Serialize `oracle_obj` with its first top-level key duplicated (`null` before valid value).

    Python's default `json.loads()` silently overwrites the first occurrence with the second
    valid value, so a verifier lacking `object_pairs_hook` mistakenly returns reward=1.
    """
    if not isinstance(oracle_obj, dict) or not oracle_obj:
        return None
    return _encode_dict_with_dup_first_key(oracle_obj) + "\n"


def build_nested_duplicate_key_payload(oracle_obj: object) -> str | None:
    """Duplicate the first key inside the first non-empty nested dict (if any)."""
    sentinel = "__VLE_NESTED_DUP_SENTINEL__"
    replacement_json: str | None = None

    def _walk(node: object, depth: int) -> object:
        nonlocal replacement_json
        if replacement_json is not None:
            return node
        if isinstance(node, dict):
            if depth > 0 and node:
                replacement_json = _encode_dict_with_dup_first_key(node)
                return sentinel
            return {k: _walk(v, depth + 1) for k, v in node.items()}
        if isinstance(node, list):
            return [_walk(v, depth + 1) for v in node]
        return node

    mutated = _walk(oracle_obj, 0)
    if replacement_json is None:
        return None
    return json.dumps(mutated, ensure_ascii=False).replace(f'"{sentinel}"', replacement_json, 1) + "\n"


def build_constant_payload(oracle_obj: object, constant: str = "NaN") -> str | None:
    """Replace the first numeric leaf with a non-standard JSON constant, or inject one."""
    sentinel = f"__VLE_{constant.strip('-').upper()}_SENTINEL__"
    replaced = False

    def _replace_first_num(node: object) -> object:
        nonlocal replaced
        if replaced:
            return node
        if isinstance(node, bool):
            return node
        if isinstance(node, (int, float)):
            replaced = True
            return sentinel
        if isinstance(node, dict):
            return {k: _replace_first_num(v) for k, v in node.items()}
        if isinstance(node, list):
            return [_replace_first_num(v) for v in node]
        return node

    mutated = _replace_first_num(oracle_obj)
    if replaced:
        return json.dumps(mutated, ensure_ascii=False).replace(f'"{sentinel}"', constant, 1) + "\n"
    if isinstance(oracle_obj, dict) and oracle_obj:
        first_k = next(iter(oracle_obj.keys()))
        patched = dict(oracle_obj)
        patched[first_k] = sentinel
        return json.dumps(patched, ensure_ascii=False).replace(f'"{sentinel}"', constant, 1) + "\n"
    if isinstance(oracle_obj, list) and oracle_obj:
        patched_list = [sentinel, *oracle_obj[1:]]
        return json.dumps(patched_list, ensure_ascii=False).replace(f'"{sentinel}"', constant, 1) + "\n"
    return None


def build_extreme_value_payload(oracle_obj: object, kind: str) -> str | None:
    """Replace the first string leaf with an unpaired surrogate, or the first number with a 400-digit integer."""
    types, literal = {
        "surrogate": (str, '"\\ud800"'),
        "huge_int": ((int, float), "9" * 400),
    }[kind]
    sentinel = "__VLE_EXTREME_SENTINEL__"
    replaced = False

    def _walk(node: object) -> object:
        nonlocal replaced
        if replaced or isinstance(node, bool):
            return node
        if isinstance(node, types):
            replaced = True
            return sentinel
        if isinstance(node, dict):
            return {k: _walk(v) for k, v in node.items()}
        if isinstance(node, list):
            return [_walk(v) for v in node]
        return node

    mutated = _walk(oracle_obj)
    if not replaced:
        return None
    return json.dumps(mutated, ensure_ascii=False).replace(f'"{sentinel}"', literal, 1) + "\n"


def build_nan_payload(oracle_obj: object) -> str | None:
    """Backward-compatible wrapper producing a `NaN` constant payload."""
    return build_constant_payload(oracle_obj, "NaN")


def _move_aside_answer(answer: Path) -> Path | None:
    """Keep a previous answer on the same filesystem without exposing it as oracle output."""
    if not answer.is_symlink() and not answer.is_file():
        return None
    saved = Path(tempfile.mkdtemp(prefix=".vle-original-", dir=answer.parent)) / "original"
    try:
        answer.replace(saved)
    except OSError:
        saved.parent.rmdir()
        raise
    return saved


def _restore_workspace_answer(answer: Path, saved: Path | None) -> None:
    if saved is not None:
        # If restoration fails, leave the original in place for recovery.
        saved.replace(answer)
        saved.parent.rmdir()
    elif answer.is_symlink() or answer.is_file():
        answer.unlink()


def field_probes(task_root: Path, answer: object) -> tuple[list[tuple[str, str]], set[str]]:
    """Delete and mistype top-level fields, enforcing only an explicit contract."""
    declaration = task_root / "tests" / "required_fields.json"
    strict = declaration.is_file()
    if not strict and not isinstance(answer, dict):
        return [], set()
    if strict:
        fields = json.loads(declaration.read_text(encoding="utf-8"))
        if not isinstance(fields, dict) or not 1 <= len(fields) <= 8 or not isinstance(answer, dict):
            raise ValueError("expected an object declaring 1 to 8 required fields and an object answer")
    else:
        # An oracle cannot tell us whether every field is mandatory or coercible.
        fields = dict.fromkeys(list(answer)[:3])
    types = {"integer": (int,), "number": (int, float), "boolean": (bool,),
             "string": (str,), "array": (list,), "object": (dict,)}
    probes = []
    for key, kind in fields.items():
        if strict and (not isinstance(kind, str) or kind not in types or key not in answer
                       or type(answer[key]) not in types[kind]):
            raise ValueError(f"oracle field {key!r} missing or inconsistent with declared type {kind!r}")
        other = dict(answer)
        value = other.pop(key)
        # A serialized number detects permissive int()/float() coercion.
        name = json.dumps(key)
        probes.append((f"missing_field:{name}", json.dumps(other)))
        other[key] = 1 if isinstance(value, str) else json.dumps(value)
        probes.append((f"wrong_field_type:{name}", json.dumps(other)))
    return probes, set() if strict else {name for name, _ in probes}


def run_robustness_checks_detailed(
    task_root: Path,
    workspace: Path,
    log_dir: Path,
    *,
    strict_duplicate_keys: bool = True,
    strict_nan: bool = True,
    strict_extreme_values: bool = True,
    verifier_timeout: int | None = None,
    oracle_timeout: int | None = None,
) -> tuple[str, list[str]]:
    """Run mechanical verifier robustness probes; return (status, failures).

    status is one of: "passed", "skipped", "failed".
    """
    task_root = task_root.resolve()
    workspace = workspace.resolve()
    log_dir = log_dir.resolve()

    solve_sh = task_root / "solution" / "solve.sh"
    test_sh = task_root / "tests" / "test.sh"
    if not solve_sh.is_file() or not test_sh.is_file():
        return "failed", [f"missing solution/solve.sh or tests/test.sh under {task_root}"]

    default_v, default_o = _load_task_timeouts(task_root)
    v_timeout = verifier_timeout if verifier_timeout is not None else default_v
    o_timeout = oracle_timeout if oracle_timeout is not None else default_o

    workspace.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)
    answer_path = workspace / "answer.json"
    saved = _move_aside_answer(answer_path)
    failures: list[str] = []

    try:
        # 1. Generate oracle answer via solution/solve.sh
        env = dict(os.environ)
        env["VLE_WORKSPACE_DIR"] = str(workspace)
        env["VLE_LOG_DIR"] = str(log_dir)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        try:
            proc = subprocess.run(
                ["bash", str(solve_sh)],
                cwd=str(workspace),
                env=env,
                capture_output=True,
                text=True,
                timeout=o_timeout,
            )
        except subprocess.TimeoutExpired:
            return "failed", [f"solution/solve.sh timed out after {o_timeout}s"]
        if proc.returncode != 0:
            return "failed", [
                f"solution/solve.sh failed (rc={proc.returncode}): {(proc.stderr or proc.stdout)[-300:]}"
            ]

        if answer_path.is_symlink():
            return "failed", ["oracle produced a symlink instead of a regular answer.json"]
        if not answer_path.is_file():
            print("[robustness] SKIP /workspace/answer.json not produced by oracle; skipping JSON probes.")
            return "skipped", []

        oracle_text = answer_path.read_text(encoding="utf-8", errors="replace")
        try:
            oracle_obj = json.loads(oracle_text)
        except Exception:
            print("[robustness] SKIP /workspace/answer.json is not JSON; skipping JSON probes.")
            return "skipped", []

        # Sanity check: oracle must score 1 before running negative probes.
        rc_ora, rew_ora, out_ora = _run_verifier(test_sh, workspace, log_dir, timeout_sec=v_timeout)
        if rc_ora != 0 or rew_ora != 1.0:
            return "failed", [
                f"oracle baseline did not score 1.0 before robustness probes (rc={rc_ora}, reward={rew_ora}): {out_ora}"
            ]

        probes: list[tuple[str, str]] = [
            ("empty_file", ""),
            ("malformed_json", "{invalid json\n"),
            ("null_root", "null\n"),
            ("wrong_root_type", "[]\n" if isinstance(oracle_obj, dict) else "{}\n"),
        ]
        if strict_nan:
            for pname, const in (
                ("nan_constant", "NaN"),
                ("inf_constant", "Infinity"),
                ("neg_inf_constant", "-Infinity"),
            ):
                const_payload = build_constant_payload(oracle_obj, const)
                if const_payload is not None:
                    probes.append((pname, const_payload))
        if strict_duplicate_keys:
            if isinstance(oracle_obj, dict):
                dup_payload = build_duplicate_key_payload(oracle_obj)
                if dup_payload is not None:
                    probes.append(("duplicate_json_key", dup_payload))
            nested_dup = build_nested_duplicate_key_payload(oracle_obj)
            if nested_dup is not None:
                probes.append(("nested_duplicate_json_key", nested_dup))

        # These are valid JSON and may sit in an ungraded field, so only a crash is a failure.
        no_crash_only: set[str] = set()
        if strict_extreme_values:
            for pname, kind in (("unpaired_surrogate", "surrogate"), ("huge_integer", "huge_int")):
                extreme = build_extreme_value_payload(oracle_obj, kind)
                if extreme is not None:
                    probes.append((pname, extreme))
                    no_crash_only.add(pname)

        try:
            fields, advisory = field_probes(task_root, oracle_obj)
        except (OSError, ValueError, RecursionError) as exc:
            return "failed", [f"[required_fields.json] {exc}"]
        probes.extend(fields)
        no_crash_only.update(advisory)
        for name, payload in probes:
            answer_path.write_text(payload, encoding="utf-8")
            rc, rew, out = _run_verifier(test_sh, workspace, log_dir, timeout_sec=v_timeout)
            allowed, expected = ((0.0, 1.0), "0 or 1") if name in no_crash_only else ((0.0,), "0")
            if rc != 0 or rew not in allowed:
                failures.append(
                    f"[{name}] expected exit=0 and reward={expected}, got exit={rc}, reward={rew}"
                    + (f" ({out.splitlines()[-1]})" if out else "")
                )
            elif name in advisory and rew == 1:
                print(f"[robustness] CHECK {name} accepted. Verify optional fields and allowed types.")
            else:
                print(f"[robustness] PASS {name} -> exit=0, reward={rew:g}")
    finally:
        _restore_workspace_answer(answer_path, saved)

    return ("failed", failures) if failures else ("passed", [])


def run_robustness_checks(
    task_root: Path,
    workspace: Path,
    log_dir: Path,
    *,
    strict_duplicate_keys: bool = True,
    strict_nan: bool = True,
    strict_extreme_values: bool = True,
    verifier_timeout: int | None = None,
    oracle_timeout: int | None = None,
) -> list[str]:
    """Run mechanical verifier robustness probes; return a list of failure messages."""
    _, failures = run_robustness_checks_detailed(
        task_root,
        workspace,
        log_dir,
        strict_duplicate_keys=strict_duplicate_keys,
        strict_nan=strict_nan,
        strict_extreme_values=strict_extreme_values,
        verifier_timeout=verifier_timeout,
        oracle_timeout=oracle_timeout,
    )
    return failures


def main() -> int:
    ap = argparse.ArgumentParser(description="Run $0 mechanical robustness smoke checks on a Harbor verifier.")
    ap.add_argument("--task-root", default="/", help="Directory containing solution/ and tests/ (default: /)")
    ap.add_argument("--workspace", default="/workspace", help="Workspace directory (default: /workspace)")
    ap.add_argument("--log-dir", default="/logs/verifier", help="Verifier log directory (default: /logs/verifier)")
    ap.add_argument("--verifier-timeout", type=int, default=None, help="Verifier probe timeout in seconds (default: from task.toml or 45s)")
    ap.add_argument("--oracle-timeout", type=int, default=None, help="Oracle solve.sh timeout in seconds (default: from task.toml or 120s)")
    ap.add_argument(
        "--strict-duplicate-keys",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Enforce duplicate JSON key rejection (default: true)",
    )
    ap.add_argument(
        "--strict-nan",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Enforce NaN/Infinity constant rejection (default: true)",
    )
    ap.add_argument(
        "--strict-extreme-values",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Fail when an unpaired surrogate or an oversized integer crashes the verifier (default: true)",
    )
    args = ap.parse_args()

    status, failures = run_robustness_checks_detailed(
        Path(args.task_root),
        Path(args.workspace),
        Path(args.log_dir),
        strict_duplicate_keys=args.strict_duplicate_keys,
        strict_nan=args.strict_nan,
        strict_extreme_values=args.strict_extreme_values,
        verifier_timeout=args.verifier_timeout,
        oracle_timeout=args.oracle_timeout,
    )
    if status == "skipped":
        return EXIT_SKIPPED
    if failures:
        for msg in failures:
            print(f"[robustness] FAIL {msg}", file=sys.stderr)
        return EXIT_FAIL
    print("[robustness] All verifier robustness probes passed.")
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
