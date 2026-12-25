"""Profile this project's source files before implementing your pipeline."""
import csv
from support import INPUT, OUTPUT, read_rows, write_rows

TARGET_FIELDS = {
    'balance.csv': ['side', 'input', 'rejected', 'exclusive', 'exclusive_count', 'keep', 'update', 'difference'],
    'delta.csv': ['ban', 'line_id', 'operation', 'old_plan', 'old_credit', 'new_plan', 'new_credit'],
    'rejects.csv': ['side', 'ban', 'line_id', 'plan', 'credit', 'reason'],
}


def profile():
    """Inspect widths without printing the original customer fields."""
    for path in sorted(INPUT.glob("*.csv")):
        with path.open("r", encoding="utf-8", newline="") as source:
            records = csv.reader(source)
            header = next(records, [])
            count = irregular = 0
            for row in records:
                count += 1
                if len(row) != len(header):
                    irregular += 1
            print(path.name, header, "rows", count, "unexpected widths", irregular)


if __name__ == "__main__":
    profile()
    # Add your pipeline here. The helpers accept filenames relative to input/ and output/.
    # read_rows(name) yields dictionaries. write_rows(name, TARGET_FIELDS[name], rows)
    # publishes a sequence of lists in target field order.
