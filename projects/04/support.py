"""Small UTF-8 helpers shared by the learner and the reference pipeline."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "input"
OUTPUT = ROOT / "output"


def read_rows(name, folder=INPUT):
    """Yield dictionaries of strings, closing the file at the end."""
    with (folder / name).open(encoding="utf-8", newline="") as source:
        yield from csv.DictReader(source, strict=True)


def write_rows(name, fields, rows, folder=OUTPUT):
    """Write a header and sequences of values, then publish the complete file."""
    folder.mkdir(exist_ok=True, parents=True)
    target = folder / name
    temp = target.with_suffix(".part")
    with temp.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(fields)
        for row in rows:
            if len(row) != len(fields):
                raise ValueError(f"Wrong field count in {row!r}")
            writer.writerow(row)
    temp.replace(target)


def index(name, key):
    """Build a lookup without silently overwriting a duplicate dimension key."""
    result = {}
    for row in read_rows(name):
        value = row[key]
        if not value or value in result:
            raise ValueError(f"Missing or duplicate {key} in {name}")
        result[value] = row
    return result
