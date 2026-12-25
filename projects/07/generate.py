"""Generate stable records without collecting the whole file in memory."""
import argparse
from support import ROOT, write_rows


def records(count):
    for n in range(count):
        yield n + 1, f"R{n % 4}", n * 17 % 997


def generate(count, folder):
    write_rows("usage.csv", ["event_id", "region", "units"], records(count), folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=2_000_000)
    options = parser.parse_args()
    if options.rows < 1:
        parser.error("Choose a positive row count")
    generate(options.rows, ROOT / "stress")
