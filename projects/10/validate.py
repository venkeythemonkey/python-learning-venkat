"""Compare results without importing or executing the learner's code."""
import csv
from itertools import zip_longest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check():
    errors = []
    expected = ROOT / "expected"
    output = ROOT / "output"
    files = sorted(expected.glob("*.csv"))
    if not files:
        return ["The supplied expected CSV files are missing."]
    extra = {p.name for p in output.glob("*.csv")} - {p.name for p in files}
    if extra:
        errors.append(f"Unexpected CSV outputs {sorted(extra)}")
    for gold in files:
        try:
            with gold.open(encoding="utf-8", newline="") as ref, (output / gold.name).open(
                encoding="utf-8-sig", newline=""
            ) as actual:
                rows = zip_longest(csv.reader(ref), csv.reader(actual, strict=True))
                for n, (want, got) in enumerate(rows, 1):
                    if want != got:
                        errors.append(f"{gold.name}, row {n}\n  expected {want}\n  received {got}")
                        break
                else:
                    print("PASS", gold.name)
        except (OSError, UnicodeError, csv.Error) as exc:
            errors.append(f"{gold.name} could not be read. {exc}")
    return errors


if __name__ == "__main__":
    failures = check()
    if failures:
        print("\n".join(failures))
        raise SystemExit(1)
    print("All expected CSV headers, rows, field values and counts match.")
