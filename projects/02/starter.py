"""Profile this project's source files before implementing your pipeline."""
import csv
from support import INPUT, OUTPUT, read_rows, write_rows

TARGET_FIELDS = {
    'audit.csv': ['file', 'header', 'read', 'accepted', 'rejected'],
    'errors.csv': ['file', 'row', 'reason', 'raw_json'],
    'invoices.csv': ['file', 'invoice_id', 'customer_id', 'amount', 'posted'],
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
