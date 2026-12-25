"""Lesson l1008. Execute a known script with a bounded wait and validate its result."""
import json
from pathlib import Path
import subprocess
import sys
from batch import DATA


def launch(path, *, strict=False, timeout=10):
    command = [sys.executable, str(Path(__file__).with_name("batch.py")), str(path)]
    if strict:
        command.append("--strict")
    # A list keeps an argument containing spaces intact. No shell is involved.
    result = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
    if result.returncode not in (0, 2):
        raise RuntimeError(result.stderr.strip() or "worker stopped unexpectedly")
    report = json.loads(result.stdout)
    keys = {"seen", "accepted", "rejected", "units"}
    if set(report) != keys or not all(type(n) is int and n >= 0 for n in report.values()):
        raise ValueError("invalid worker report")
    if report["seen"] != report["accepted"] + report["rejected"]:
        raise ValueError("unbalanced worker report")
    expected_code = 2 if strict and report["rejected"] else 0
    if expected_code != result.returncode:
        raise RuntimeError("unexpected exit status")
    return ("HOLD" if result.returncode else "READY"), report


if __name__ == "__main__":
    for name in ("january.csv", "february.csv", "invalid.csv"):
        try:
            status, summary = launch(DATA / name, strict=True)
        except (RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
            print(name, "FAIL", error)
        else:
            print(name, status, summary["units"])
