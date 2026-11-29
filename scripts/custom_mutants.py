#!/usr/bin/env python3
"""Custom business-rule mutation operators.

Each mutant is applied to a COPY of the repo (never the real files), the test
suite is run on the copy, and the mutant is reported as KILLED (a test failed)
or SURVIVED (all tests passed).
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = "users/views.py"

# Each mutant: (name, business rule it targets, [edits])
# Each edit: (old text, new text, which occurrence to change, 1 = first)
MUTANTS = [
    ("guard_cancel_flip",
     "Only a Pending leave can be cancelled",
     [("leave_application.status != 'Pending'",
       "leave_application.status == 'Pending'", 1)]),

    ("guard_approve_flip",
     "Only a Pending leave can be approved",
     [("leave_application.status != 'Pending'",
       "leave_application.status == 'Pending'", 2)]),

    ("guard_reject_flip",
     "Only a Pending leave can be rejected",
     [("leave_application.status != 'Pending'",
       "leave_application.status == 'Pending'", 3)]),

    ("clamp_annual_removed",
     "Annual balance never goes below zero",
     [("max(0, leave_balance.annual_leave - duration)",
       "leave_balance.annual_leave - duration", 1)]),

    ("clamp_sick_removed",
     "Sick balance never goes below zero",
     [("max(0, leave_balance.sick_leave - duration)",
       "leave_balance.sick_leave - duration", 1)]),

    ("clamp_other_removed",
     "Other balance never goes below zero",
     [("max(0, leave_balance.other_leave - duration)",
       "leave_balance.other_leave - duration", 1)]),

    ("leave_type_swap",
     "Annual leave deducts annual balance, sick leave deducts sick balance",
     [("'annual' in leave_type_name", "'__X__' in leave_type_name", 1),
      ("'sick' in leave_type_name", "'annual' in leave_type_name", 1),
      ("'__X__' in leave_type_name", "'sick' in leave_type_name", 1)]),

    ("overlap_start_lte_to_lt",
     "A new leave that starts on the last day of an existing one overlaps",
     [("start_date__lte=start_date", "start_date__lt=start_date", 1)]),

    ("overlap_end_gte_to_gt",
     "A new leave that starts on the last day of an existing one overlaps",
     [("end_date__gte=start_date", "end_date__gt=start_date", 1)]),
]


def replace_nth(text, old, new, n):
    """Replace only the n-th occurrence of old. Returns (new text, line) or None."""
    pos = -1
    for _ in range(n):
        pos = text.find(old, pos + 1)
        if pos == -1:
            return None
    line = text.count("\n", 0, pos) + 1
    return text[:pos] + new + text[pos + len(old):], line


def run_one(name, rule, edits):
    tmp = Path(tempfile.mkdtemp())
    try:
        work = tmp / "repo"
        shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns(
            "venv", ".venv", ".git", "mutants", "node_modules",
            "__pycache__", ".pytest_cache", "test-results"))
        f = work / TARGET
        src = f.read_text(encoding="utf-8")
        lines = []
        for old, new, n in edits:
            res = replace_nth(src, old, new, n)
            if res is None:
                return "NOT-APPLIED", "text not found"
            src, line = res
            lines.append(line)
        f.write_text(src, encoding="utf-8")
        r = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/team", "-q", "-x", "-W", "ignore"],
            cwd=work, capture_output=True, text=True, timeout=900)
        status = "SURVIVED" if r.returncode == 0 else "KILLED"
        return status, "line " + ",".join(str(x) for x in lines)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    results = []
    for name, rule, edits in MUTANTS:
        print(f"running {name} ...", flush=True)
        status, where = run_one(name, rule, edits)
        results.append((name, rule, status, where))

    print("\n" + "=" * 100)
    print(f"{'RESULT':12} {'OPERATOR':26} {'WHERE':12} BUSINESS RULE")
    print("=" * 100)
    for name, rule, status, where in results:
        print(f"{status:12} {name:26} {where:12} {rule}")
    killed = sum(1 for r in results if r[2] == "KILLED")
    applied = sum(1 for r in results if r[2] != "NOT-APPLIED")
    print("=" * 100)
    print(f"Killed {killed} / {applied} applied custom mutants")
    sys.exit(0 if killed == len(results) else 1)
